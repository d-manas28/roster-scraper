import re
import validators as val
from config.settings import INVALID_NAME_PATTERNS

def is_valid_email(email):
    """Validate email format"""
    if not email:
        return False
    
    # Check format
    if not val.email(email):
        return False
    
    # Check for test/placeholder emails
    test_patterns = ['test@', 'example@', 'placeholder@', '@test.com', '@example.com']
    email_lower = email.lower()
    
    for pattern in test_patterns:
        if pattern in email_lower:
            return False
    
    return True

def is_valid_url(url):
    """Validate URL format"""
    if not url:
        return False
    
    return val.url(url) is True

def is_valid_name(name):
    """Validate name - check for brand/company patterns"""
    if not name or len(name.strip()) < 2:
        return False
    
    name_lower = name.lower().strip()
    
    # Check for invalid patterns
    for pattern in INVALID_NAME_PATTERNS:
        if pattern in name_lower:
            return False
    
    # Check if starts with "The "
    if name_lower.startswith('the '):
        return False
    
    return True

def clean_name(name):
    """Clean and normalize name"""
    if not name:
        return None
    
    # Remove extra whitespace
    name = ' '.join(name.split())
    
    # Remove special characters but keep letters, spaces, hyphens, apostrophes
    name = re.sub(r'[^\w\s\-\']', '', name)
    
    return name.strip()

def clean_url(url):
    """Clean and normalize URL"""
    if not url:
        return None
    
    url = url.strip()
    
    # Ensure protocol
    if not url.startswith('http'):
        url = 'https://' + url
    
    return url