import re
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Any, Optional
from .base_enrichment import BaseEnrichment
from ...utils.rate_limiter import RateLimiter


class EmailExtractor(BaseEnrichment):
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.email_patterns = [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        ]
    
    async def enrich_business(self, website: str) -> Dict[str, Any]:
        """Extract contact information from a website"""
        if not website:
            return {}
        
        try:
            await self.rate_limiter.wait()
            
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                response = await client.get(
                    website,
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; IgnisferBot/1.0)"
                    }
                )
                
                if response.status_code != 200:
                    return {}
                
                return self.extract_contact_info(response.text, website)
                
        except Exception:
            return {}
    
    def extract_contact_info(self, html_content: str, base_url: str) -> Dict[str, Any]:
        """Extract emails, phones, addresses from HTML content"""
        soup = BeautifulSoup(html_content, 'lxml')
        
        contact_info = {
            "emails": [],
            "phones": [],
            "address": None,
            "contact_form_url": None,
            "social_links": {}
        }
        
        # Extract emails
        contact_info["emails"] = self._extract_emails(soup, base_url)
        
        # Extract phone numbers
        contact_info["phones"] = self._extract_phones(soup)
        
        # Extract address
        contact_info["address"] = self._extract_address(soup)
        
        # Find contact form
        contact_info["contact_form_url"] = self._find_contact_form(soup, base_url)
        
        # Extract social links
        contact_info["social_links"] = self._extract_social_links(soup, base_url)
        
        return contact_info
    
    def _extract_emails(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        emails = set()
        
        # From mailto links
        for mailto in soup.find_all('a', href=re.compile(r'^mailto:', re.I)):
            email = mailto['href'].replace('mailto:', '').split('?')[0]
            emails.add(email.strip())
        
        # From text content
        for pattern in self.email_patterns:
            matches = re.findall(pattern, soup.get_text())
            emails.update(matches)
        
        # From meta tags
        for meta in soup.find_all('meta', attrs={'name': re.compile(r'email', re.I)}):
            content = meta.get('content', '')
            for pattern in self.email_patterns:
                matches = re.findall(pattern, content)
                emails.update(matches)
        
        return list(emails)
    
    def _extract_phones(self, soup: BeautifulSoup) -> List[str]:
        phones = set()
        
        # Phone patterns for Turkey
        phone_patterns = [
            r'(\+90|0)?\s*?(\d{3})\s*?(\d{3})\s*?(\d{2})\s*?(\d{2})',
            r'(\+90|0)?\s*?(\d{3})\s*?(\d{4})\s*?(\d{4})',
            r'\b\d{10}\b',
            r'\b\d{11}\b'
        ]
        
        text = soup.get_text()
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    phone = ''.join(match)
                else:
                    phone = match
                phones.add(re.sub(r'[^\d+]', '', phone))
        
        return list(phones)
    
    def _extract_address(self, soup: BeautifulSoup) -> Optional[str]:
        # Look for address in common patterns
        address_selectors = [
            '[class*="address"]',
            '[class*="adres"]',
            '[itemprop="address"]',
            '.contact-info',
            '.footer-address'
        ]
        
        for selector in address_selectors:
            element = soup.select_one(selector)
            if element:
                address = element.get_text(strip=True)
                if len(address) > 20:  # Reasonable address length
                    return address
        
        return None
    
    def _find_contact_form(self, soup: BeautifulSoup, base_url: str) -> Optional[str]:
        # Look for contact forms
        forms = soup.find_all('form')
        for form in forms:
            action = form.get('action', '')
            if action:
                contact_url = urljoin(base_url, action)
                # Check if it's likely a contact form
                if any(keyword in contact_url.lower() for keyword in ['contact', 'iletisim', 'reach']):
                    return contact_url
        
        # Look for contact page links
        contact_links = soup.find_all('a', href=re.compile(r'(contact|iletisim)', re.I))
        if contact_links:
            return urljoin(base_url, contact_links[0]['href'])
        
        return None
    
    def _extract_social_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, str]:
        social_links = {}
        
        social_patterns = {
            'facebook': r'facebook\.com',
            'instagram': r'instagram\.com',
            'twitter': r'twitter\.com|x\.com',
            'linkedin': r'linkedin\.com'
        }
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            for platform, pattern in social_patterns.items():
                if re.search(pattern, href, re.I):
                    social_links[platform] = href
                    break
        
        return social_links