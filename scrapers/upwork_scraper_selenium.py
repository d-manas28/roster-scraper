import time
import re
import os
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from loguru import logger
from config.settings import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'

class UpworkScraperSelenium:
    def __init__(self):
        self.profiles = []
        
    def _get_driver(self):
        """Setup undetected Chrome driver"""
        options = uc.ChromeOptions()
        if HEADLESS:
            options.add_argument('--headless=new')
        driver = uc.Chrome(options=options, version_main=None)
        return driver
    
    def scrape_category(self, category_url, role_type, target_count=50):
        """Scrape profiles from Upwork"""
        logger.info(f"Starting Upwork scrape for {role_type}")
        logger.info(f"URL: {category_url}")
        
        driver = self._get_driver()
        
        try:
            logger.info("Navigating to Upwork...")
            driver.get(category_url)
            
            if not HEADLESS:
                logger.warning("⚠️  If CAPTCHA appears, solve it manually. Waiting 20 seconds...")
                time.sleep(20)
            else:
                time.sleep(5)
            
            logger.info("Page loaded successfully")
            
            profiles_collected = 0
            page_num = 1
            
            while profiles_collected < target_count:
                logger.info(f"Scraping page {page_num} for {role_type}")
                
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
                
                soup = BeautifulSoup(driver.page_source, 'lxml')
                
                freelancer_cards = soup.find_all('div', class_=re.compile(r'(freelancer-card|profile-card|talent-card)'))
                
                if not freelancer_cards:
                    logger.warning(f"No freelancer cards found on page {page_num}")
                    break
                
                logger.info(f"Found {len(freelancer_cards)} freelancer cards on page {page_num}")
                
                for card in freelancer_cards[:target_count - profiles_collected]:
                    try:
                        profile_url = None
                        name = None
                        
                        # Extract profile URL
                        link = card.find('a', href=True)
                        if link:
                            profile_url = link['href']
                        
                        # Extract name
                        name_elem = card.find('h4', attrs={'itemprop': 'name'})
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                        
                        if not profile_url or not name:
                            logger.warning("Could not extract profile URL or name from card")
                            continue
                        
                        profile_data = {
                            'name': name,
                            'profile_link': profile_url,
                            'role_type': role_type
                        }
                        
                        self.profiles.append(profile_data)
                        profiles_collected += 1
                        logger.info(f"Collected {profiles_collected}/{target_count} profiles")
                        
                    except Exception as e:
                        logger.error(f"Error processing card: {str(e)}")
                        continue
            
            if profiles_collected >= target_count:
                exit(0)
            
            try:
                next_button = driver.find_element(By.CSS_SELECTOR, 'a[data-page="next"]')
                next_button.click()
                time.sleep(3)
                page_num += 1
            except:
                logger.warning(f"No more pages, collected {profiles_collected} profiles")
                exit(0)
                
        except Exception as e:
            logger.error(f"Error scraping Upwork: {str(e)}")
        finally:
            driver.quit()
        
        return self.profiles
    
    def _scrape_profile(self, driver, profile_url, role_type):
        """Scrape individual profile"""
        try:
            driver.get(profile_url)
            time.sleep(3)
            
            soup = BeautifulSoup(driver.page_source, 'lxml')
            
            # Extract name
            name = self._extract_name(soup)
            if not name or self._is_invalid_name(name):
                return None
            
            # Extract social links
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
        """Extract freelancer name"""
        name_elem = soup.find('h4', attrs={'itemprop': 'name'})
        if name_elem:
            return name_elem.get_text(strip=True)
        
        name_elem = soup.find('h1', class_=re.compile('name'))
        if name_elem:
            return name_elem.get_text(strip=True)
        
        return None
    
    def _extract_social_links(self, soup):
        """Extract social media links"""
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
            elif any(domain in href for domain in ['.com', '.net', '.org', '.io']) and 'upwork.com' not in href:
                if not social['website']:
                    social['website'] = href
        
        return social
    
    def _is_invalid_name(self, name):
        """Check if name matches invalid patterns"""
        name_lower = name.lower()
        
        for pattern in INVALID_NAME_PATTERNS:
            if pattern in name_lower:
                return True
        
        if name_lower.startswith('the '):
            return True
        
        return False