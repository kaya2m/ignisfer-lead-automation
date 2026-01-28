from typing import Dict, Any
from .email_extractor import EmailExtractor


class ContactInfoService:
    def __init__(self):
        self.email_extractor = EmailExtractor()
    
    async def process_lead(self, website: str) -> Dict[str, Any]:
        """Process a lead and extract contact information"""
        if not website:
            return {}
        
        contact_info = await self.email_extractor.enrich_business(website)
        
        # Normalize and prioritize the results
        return self._normalize_contact_info(contact_info, website)
    
    def _normalize_contact_info(self, contact_info: Dict[str, Any], website: str) -> Dict[str, Any]:
        """Normalize and prioritize contact information"""
        normalized = {}
        
        # Prioritize emails
        emails = contact_info.get("emails", [])
        if emails:
            # Prefer emails with certain patterns
            prioritized_emails = []
            for email in emails:
                if any(pattern in email.lower() for pattern in ['info', 'contact', 'iletisim', 'reservation']):
                    prioritized_emails.insert(0, email)
                else:
                    prioritized_emails.append(email)
            normalized["email"] = prioritized_emails[0] if prioritized_emails else None
        else:
            normalized["email"] = None
        
        # Phones
        phones = contact_info.get("phones", [])
        normalized["phone"] = phones[0] if phones else None
        
        # Address
        normalized["address"] = contact_info.get("address")
        
        # Contact form
        normalized["contact_form_url"] = contact_info.get("contact_form_url")
        
        # Social links
        normalized["social_links"] = contact_info.get("social_links", {})
        
        return normalized