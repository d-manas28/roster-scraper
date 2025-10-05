import time
import re
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from loguru import logger
from config.settings import *

class FiverrScraperSelenium:
    def __init__(self):
        self.profiles = []
        
    def _get_driver(self):
        options = uc.ChromeOptions()
        if HEADLESS:
            options.add_argument('--headless=new')
        driver = uc.Chrome(options=options, version_main=None)
        return driver
    
    def scrape_category(self, category_url, role_type, target_count=50):
        logger.info(f"Starting Fiverr scrape for {role_type}")
        logger.info(f"URL: {category_url}")
        
        driver = self._get_driver()
        
        try:
            logger.info("Navigating to Fiverr...")
            driver.get(category_url)
            
            if not HEADLESS:
                logger.warning("⚠️  If CAPTCHA appears, solve it manually. Waiting 15 seconds...")
                time.sleep(15)
            else:
                time.sleep(5)
            
            logger.info("Page loaded successfully")
            
            # Close any modals/popups/overlays
            try:
                driver.execute_script("""
                    // Remove overlays and modals
                    document.querySelectorAll('[class*="modal"], [class*="popup"], [class*="overlay"], [class*="block"], [class*="hidden"]').forEach(el => el.remove());
                    // Remove fixed elements that might block scrolling
                    document.querySelectorAll('[style*="position: fixed"]').forEach(el => el.remove());
                """)
                logger.info("Removed overlays and fixed elements blocking the content")
            except Exception as e:
                logger.warning(f"Failed to remove overlays: {str(e)}")
            
            # Scroll multiple times to trigger lazy loading
            for i in range(5):
                driver.execute_script(f"window.scrollTo(0, {(i+1) * 500});")
                time.sleep(1)
            
            time.sleep(3)  # Wait for content to render
            logger.info("Content should be loaded now")
            
            profiles_collected = 0
            page_num = 1
            
            while profiles_collected < target_count:
                logger.info(f"Scraping page {page_num} for {role_type}")
                
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                soup = BeautifulSoup(driver.page_source, 'lxml')
                
                if page_num == 1 and profiles_collected == 0:
                    with open(f'data/output/debug_fiverr_{role_type}_updated.html', 'w', encoding='utf-8') as f:
                        f.write(driver.page_source)
                    logger.info(f"Saved updated debug HTML to data/output/debug_fiverr_{role_type}_updated.html")
                
                gig_cards = soup.find_all('div', class_=re.compile(r'(gig-card|gig-wrapper|gig-item|card-container|card-content)'))
                
                if not gig_cards:
                    logger.warning(f"No gig cards found on page {page_num}")
                    pass  # Placeholder to avoid syntax errors
                
                logger.info(f"Found {len(gig_cards)} gigs on page {page_num}")
                
                for card in gig_cards[:target_count - profiles_collected]:
                    try:
                        profile_url = None
                        all_links = card.find_all('a', href=True)
                        
                        for link in all_links:
                            href = link.get('href', '')
                            
                            if re.match(r'^/[a-z0-9_-]{3,30}$', href, re.I):
                                username = href.strip('/')
                                if username not in ['categories', 'search', 'gigs', 'about', 'help']:
                                    profile_url = f"{FIVERR_BASE_URL}/{username}"
                                    logger.info(f"Found username pattern: {username}")
                                    break
                            
                            if '/users/' in href:
                                username = href.split('/users/')[-1].split('?')[0].split('/')[0]
                                profile_url = f"{FIVERR_BASE_URL}/{username}"
                                logger.info(f"Found /users/ pattern: {username}")
                                break
                            
                            # Fallback: Extract profile URL from data attributes or other elements
                            if 'data-profile-url' in link.attrs:
                                profile_url = link['data-profile-url']
                                logger.info(f"Found profile URL in data attributes: {profile_url}")
                                break
                        
                        if not profile_url:
                            logger.warning("Could not extract profile from card")
                            continue
                        
                        profile_data = self._scrape_profile(driver, profile_url, role_type)
                        if profile_data:
                            self.profiles.append(profile_data)
                            profiles_collected += 1
                            logger.info(f"Collected {profiles_collected}/{target_count} profiles")
                        
                        time.sleep(REQUEST_DELAY)
                    except Exception as e:
                        logger.error(f"Error processing card: {str(e)}")
                        continue
            
            if profiles_collected >= target_count:
                exit  # Correctly placed within the while loop
            
            try:
                next_button = driver.find_element(By.CSS_SELECTOR, 'a[data-page="next"]')
                next_button.click()
                time.sleep(3)
                page_num += 1
            except:
                logger.warning(f"No more pages, collected {profiles_collected} profiles")
                exit  # Correctly placed within the while loop
                
        except Exception as e:
            logger.error(f"Error scraping Fiverr: {str(e)}")
        finally:
            driver.quit()
        
        # Export profiles to CSV
        self._export_to_csv(role_type)
        
        return self.profiles
    
    def _scrape_profile(self, driver, profile_url, role_type):
        try:
            driver.get(profile_url)
            time.sleep(2)
            
            soup = BeautifulSoup(driver.page_source, 'lxml')
            
            name = self._extract_name(soup)
            if not name or self._is_invalid_name(name):
                return None
            
            social_links = self._extract_social_links(soup)
            
            return {
                'name': name,
                'email': None,
                'profile_link': profile_url,
                'role_type': role_type,
                'instagram': social_links.get('instagram'),
                'tiktok': social_links.get('tiktok'),
                'linkedin': social_links.get('linkedin'),
                'website': social_links.get('website')
            }
            
        except Exception as e:
            logger.error(f"Error scraping profile {profile_url}: {str(e)}")
            return None
    
    def _extract_name(self, soup):
        name_elem = soup.find('h1', class_=re.compile('username'))
        if name_elem:
            return name_elem.get_text(strip=True)
        
        name_elem = soup.find('h2', class_=re.compile('seller-name'))
        if name_elem:
            return name_elem.get_text(strip=True)
        
        return None
    
    def _extract_social_links(self, soup):
        social = {'instagram': None, 'tiktok': None, 'linkedin': None, 'website': None}
        
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href', '')
            
            if 'instagram.com' in href:
                social['instagram'] = href
            elif 'tiktok.com' in href:
                social['tiktok'] = href
            elif 'linkedin.com' in href:
                social['linkedin'] = href
            elif any(domain in href for domain in ['.com', '.net', '.org']) and 'fiverr.com' not in href:
                if not social['website']:
                    social['website'] = href
        
        return social
    
    def _is_invalid_name(self, name):
        name_lower = name.lower()
        
        for pattern in INVALID_NAME_PATTERNS:
            if pattern in name_lower:
                return True
        
        if name_lower.startswith('the '):
            return True
        
        return False