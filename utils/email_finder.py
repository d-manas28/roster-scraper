import requests # type: ignore
from loguru import logger # type: ignore
from config.settings import HUNTER_API_KEY, APOLLO_API_KEY
from urllib.parse import urlparse

class EmailFinder:
    """Find emails using Hunter.io and Apollo.io"""
    
    def __init__(self):
        self.hunter_api_key = HUNTER_API_KEY
        self.apollo_api_key = APOLLO_API_KEY
    
    def find_email(self, name, domain=None, company=None):
        """Find email using available services"""
        email = None
        
        # Try Hunter.io first
        if self.hunter_api_key and domain:
            email = self._hunter_find(name, domain)
        
        # Try Apollo.io if Hunter fails
        if not email and self.apollo_api_key:
            email = self._apollo_find(name, company or domain)
        
        return email
    
    def _hunter_find(self, name, domain):
        """Find email using Hunter.io Email Finder API"""
        try:
            url = 'https://api.hunter.io/v2/email-finder'
            
            # Split name
            name_parts = name.split()
            first_name = name_parts[0] if len(name_parts) > 0 else ''
            last_name = name_parts[-1] if len(name_parts) > 1 else ''
            
            params = {
                'domain': domain,
                'first_name': first_name,
                'last_name': last_name,
                'api_key': self.hunter_api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data') and data['data'].get('email'):
                    email = data['data']['email']
                    confidence = data['data'].get('score', 0)
                    
                    if confidence >= 50:  # Only use if confidence is high
                        logger.info(f"Found email via Hunter.io: {email} (confidence: {confidence})")
                        return email
            
        except Exception as e:
            logger.error(f"Hunter.io error: {str(e)}")
        
        return None
    
    def _apollo_find(self, name, company):
        """Find email using Apollo.io API"""
        try:
            # Apollo.io requires a different approach
            # This is a simplified version - actual implementation depends on Apollo API plan
            
            url = 'https://api.apollo.io/v1/people/match'
            
            headers = {
                'Content-Type': 'application/json',
                'Cache-Control': 'no-cache',
                'X-Api-Key': self.apollo_api_key
            }
            
            # Split name
            name_parts = name.split()
            first_name = name_parts[0] if len(name_parts) > 0 else ''
            last_name = name_parts[-1] if len(name_parts) > 1 else ''
            
            data = {
                'first_name': first_name,
                'last_name': last_name,
                'organization_name': company if company else None
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('person') and result['person'].get('email'):
                    email = result['person']['email']
                    logger.info(f"Found email via Apollo.io: {email}")
                    return email
        
        except Exception as e:
            logger.error(f"Apollo.io error: {str(e)}")
        
        return None
    
    def extract_domain_from_url(self, url):
        """Extract domain from a URL"""
        if not url:
            return None
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc or parsed.path
            domain = domain.replace('www.', '')
            return domain
        except:
            return None