import pytest
from unittest.mock import AsyncMock, patch
from app.services.enrichment.email_extractor import EmailExtractor


class TestEmailExtractor:
    def setup_method(self):
        self.extractor = EmailExtractor()
    
    @pytest.mark.asyncio
    async def test_extract_emails_from_html(self):
        html_content = """
        <html>
            <body>
                <a href="mailto:info@example.com">Contact</a>
                <p>Email: support@example.com</p>
                <meta name="email" content="admin@example.com">
            </body>
        </html>
        """
        
        result = self.extractor.extract_contact_info(html_content, "https://example.com")
        
        assert "info@example.com" in result["emails"]
        assert "support@example.com" in result["emails"]
        assert "admin@example.com" in result["emails"]
    
    def test_extract_phones_from_html(self):
        html_content = """
        <html>
            <body>
                <p>Phone: +90 555 123 45 67</p>
                <p>Mobile: 0555-987-65-43</p>
            </body>
        </html>
        """
        
        result = self.extractor.extract_contact_info(html_content, "https://example.com")
        
        phones = result["phones"]
        assert any("+905551234567" in phone for phone in phones)
        assert any("05559876543" in phone for phone in phones)
    
    def test_find_contact_form(self):
        html_content = """
        <html>
            <body>
                <a href="/iletisim">İletişim</a>
                <form action="/contact-form">
                    <input type="email" name="email">
                    <textarea name="message"></textarea>
                    <button type="submit">Gönder</button>
                </form>
            </body>
        </html>
        """
        
        result = self.extractor.extract_contact_info(html_content, "https://example.com")
        
        assert result["contact_form_url"] is not None
        assert "contact-form" in result["contact_form_url"]
    
    def test_extract_social_links(self):
        html_content = """
        <html>
            <body>
                <a href="https://facebook.com/example">Facebook</a>
                <a href="https://instagram.com/example">Instagram</a>
                <a href="https://twitter.com/example">Twitter</a>
            </body>
        </html>
        """
        
        result = self.extractor.extract_contact_info(html_content, "https://example.com")
        
        social_links = result["social_links"]
        assert social_links["facebook"] == "https://facebook.com/example"
        assert social_links["instagram"] == "https://instagram.com/example"
        assert social_links["twitter"] == "https://twitter.com/example"