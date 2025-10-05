import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
HUNTER_API_KEY = os.getenv('HUNTER_API_KEY', '')
APOLLO_API_KEY = os.getenv('APOLLO_API_KEY', '')

# Scraping Settings
TARGET_PROFILES_PER_ROLE = 50
ROLES = ['UGC', 'Video']

# Platform URLs
FIVERR_BASE_URL = 'https://www.fiverr.com'
FIVERR_UGC_URL = f'{FIVERR_BASE_URL}/categories/video-animation/ugc-videos'
FIVERR_VIDEO_URL = f'{FIVERR_BASE_URL}/categories/video-animation/video-editing'

UPWORK_BASE_URL = 'https://www.upwork.com'
UPWORK_UGC_URL = f'{UPWORK_BASE_URL}/hire/ugc-content-creators/'
UPWORK_VIDEO_URL = f'{UPWORK_BASE_URL}/hire/video-editors/'

# Rate Limiting
REQUEST_DELAY = 2  # seconds between requests
MAX_RETRIES = 3
TIMEOUT = 60  # seconds (increased for slow pages)

# Invalid Name Patterns (brands, companies)
INVALID_NAME_PATTERNS = [
    'studio', 'media', 'agency', 'productions', 'designs', 
    'labs', 'official', 'channel', 'team', 'llc', 'inc', 
    'ltd', 'pvt', 'gmbh', 'plc', 'co', 'company', 'group'
]

# Output
OUTPUT_DIR = 'data/output'
LOG_DIR = 'logs'

# Browser Settings
HEADLESS = False
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'