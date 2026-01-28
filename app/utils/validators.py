import re
from urllib.parse import urlparse
from typing import Optional


def normalize_url(url: str) -> Optional[str]:
    """Normalize URL to consistent format"""
    if not url:
        return None
    
    # Add protocol if missing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Remove trailing slash
    url = url.rstrip('/')
    
    return url


def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL"""
    if not url:
        return None
    
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except Exception:
        return None


def is_valid_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    """Validate Turkish phone number format"""
    if not phone:
        return False
    
    # Remove non-digit characters
    clean_phone = re.sub(r'[^\d+]', '', phone)
    
    # Check Turkish phone patterns
    patterns = [
        r'^\+90\d{10}$',  # +90XXXXXXXXXX
        r'^0\d{10}$',     # 0XXXXXXXXXX
        r'^\d{10}$'       # XXXXXXXXXX
    ]
    
    return any(re.match(pattern, clean_phone) for pattern in patterns)


def clean_phone(phone: str) -> Optional[str]:
    """Clean and normalize phone number"""
    if not phone:
        return None
    
    # Remove non-digit characters except +
    clean_phone = re.sub(r'[^\d+]', '', phone)
    
    # Add +90 if starts with 0 and has 10 digits
    if clean_phone.startswith('0') and len(clean_phone) == 11:
        clean_phone = '+90' + clean_phone[1:]
    
    return clean_phone


def generate_unsubscribe_token() -> str:
    """Generate unique unsubscribe token"""
    import secrets
    return secrets.token_urlsafe(32)