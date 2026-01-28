import pytest
from app.utils.validators import normalize_url, extract_domain, is_valid_email, is_valid_phone, clean_phone


class TestValidators:
    def test_normalize_url(self):
        assert normalize_url("example.com") == "https://example.com"
        assert normalize_url("http://example.com") == "http://example.com"
        assert normalize_url("https://example.com/") == "https://example.com"
        assert normalize_url("") is None
        assert normalize_url(None) is None
    
    def test_extract_domain(self):
        assert extract_domain("https://www.example.com/path") == "www.example.com"
        assert extract_domain("http://example.com") == "example.com"
        assert extract_domain("") is None
        assert extract_domain(None) is None
    
    def test_is_valid_email(self):
        assert is_valid_email("test@example.com") is True
        assert is_valid_email("user.name@domain.co.uk") is True
        assert is_valid_email("invalid-email") is False
        assert is_valid_email("") is False
        assert is_valid_email(None) is False
    
    def test_is_valid_phone(self):
        assert is_valid_phone("+905551234567") is True
        assert is_valid_phone("05551234567") is True
        assert is_valid_phone("5551234567") is True
        assert is_valid_phone("123456") is False
        assert is_valid_phone("") is False
        assert is_valid_phone(None) is False
    
    def test_clean_phone(self):
        assert clean_phone("+90 555 123 45 67") == "+905551234567"
        assert clean_phone("0 555 123 45 67") == "+905551234567"
        assert clean_phone("0555-123-4567") == "+905551234567"
        assert clean_phone("") is None
        assert clean_phone(None) is None