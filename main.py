import os
import pandas as pd
from loguru import logger
from datetime import datetime
from scrapers.fiverr_scraper_selenium import FiverrScraperSelenium as FiverrScraper
from scrapers.upwork_scraper_selenium import UpworkScraperSelenium as UpworkScraper
from scrapers.social_scraper import SocialScraper
from utils.email_finder import EmailFinder
from utils.validators import is_valid_email, is_valid_name, is_valid_url, clean_name, clean_url
from config.settings import *

# Setup logging
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
logger.add(f"{LOG_DIR}/scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

class RosterScraper:
    def __init__(self):
        self.fiverr_scraper = FiverrScraper()
        self.upwork_scraper = UpworkScraper()
        self.social_scraper = SocialScraper()
        self.email_finder = EmailFinder()
        self.all_profiles = []
    
    def run(self):
        """Main orchestrator"""
        logger.info("Starting Roster Scraper")
        
        # Scrape UGC creators
        logger.info("=== Scraping UGC Creators ===")
        self._scrape_role('UGC')
        
        # Scrape Video Editors
        logger.info("=== Scraping Video Editors ===")
        self._scrape_role('Video')
        
        # Find emails
        logger.info("=== Finding Emails ===")
        self._find_emails()
        
        # Validate and clean
        logger.info("=== Validating Data ===")
        self._validate_and_clean()
        
        # Export
        logger.info("=== Exporting Results ===")
        self._export_csv()
        
        logger.info(f"Scraping complete! Total profiles: {len(self.all_profiles)}")
    
    def _scrape_role(self, role_type):
        """Scrape profiles for a specific role"""
        target_per_platform = TARGET_PROFILES_PER_ROLE  # All profiles from Upwork
        
        # Upwork (only)
        try:
            if role_type == 'UGC':
                url = UPWORK_UGC_URL
            else:
                url = UPWORK_VIDEO_URL
            
            profiles = self.upwork_scraper.scrape_category(url, role_type, target_per_platform)
            self.all_profiles.extend(profiles)
            logger.info(f"Upwork {role_type}: {len(profiles)} profiles")
        except Exception as e:
            logger.error(f"Upwork scraping failed for {role_type}: {str(e)}")
    
    def _find_emails(self):
        """Find emails for all profiles"""
        for i, profile in enumerate(self.all_profiles):
            logger.info(f"Finding email for profile {i+1}/{len(self.all_profiles)}: {profile['name']}")
            
            # Try social media first
            email = self.social_scraper.find_email_from_socials(profile)
            
            # Try Hunter.io if no email found
            if not email and profile.get('website'):
                domain = self.email_finder.extract_domain_from_url(profile['website'])
                if domain:
                    email = self.email_finder.find_email(profile['name'], domain)
            
            # Update profile
            profile['email'] = email if email else 'Email not found'
    
    def _validate_and_clean(self):
        """Validate and clean all profiles"""
        valid_profiles = []
        
        for profile in self.all_profiles:
            # Clean data
            profile['name'] = clean_name(profile['name'])
            profile['profile_link'] = clean_url(profile['profile_link'])
            
            # Validate
            if not is_valid_name(profile['name']):
                logger.warning(f"Invalid name: {profile['name']}")
                continue
            
            if not is_valid_url(profile['profile_link']):
                logger.warning(f"Invalid URL: {profile['profile_link']}")
                continue
            
            # Email validation (if found)
            if profile.get('email') and profile['email'] != 'Email not found':
                if not is_valid_email(profile['email']):
                    logger.warning(f"Invalid email: {profile['email']}")
                    profile['email'] = 'Email not found'
            
            valid_profiles.append(profile)
        
        # Remove duplicates based on profile link
        df = pd.DataFrame(valid_profiles)
        df = df.drop_duplicates(subset=['profile_link'], keep='first')
        
        self.all_profiles = df.to_dict('records')
        logger.info(f"After validation: {len(self.all_profiles)} valid profiles")
    
    def _export_csv(self):
        """Export to CSV"""
        if not self.all_profiles:
            logger.warning("No profiles to export!")
            print("\n⚠️  No profiles were scraped. Check errors above.")
            return
        
        # Create output dataframe with required columns
        output_data = []
        
        for profile in self.all_profiles:
            output_data.append({
                'name': profile['name'],
                'email': profile.get('email', 'Email not found'),
                'profile_link': profile['profile_link'],
                'role_type': profile['role_type']
            })
        
        df = pd.DataFrame(output_data)
        
        # Export main CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f"{OUTPUT_DIR}/roster_suppliers_{timestamp}.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"Exported to {output_file}")
        
        # Export separate files by role
        for role in ROLES:
            role_df = df[df['role_type'] == role]
            if len(role_df) > 0:
                role_file = f"{OUTPUT_DIR}/roster_suppliers_{role.lower()}_{timestamp}.csv"
                role_df.to_csv(role_file, index=False)
                logger.info(f"Exported {role} to {role_file} ({len(role_df)} profiles)")
        
        # Print summary
        print("\n" + "="*50)
        print("SCRAPING SUMMARY")
        print("="*50)
        print(f"Total profiles scraped: {len(df)}")
        print(f"Emails found: {len(df[df['email'] != 'Email not found'])}")
        print(f"Emails not found: {len(df[df['email'] == 'Email not found'])}")
        print(f"\nBy Role:")
        for role in ROLES:
            count = len(df[df['role_type'] == role])
            print(f"  {role}: {count} profiles")
        print("="*50 + "\n")

if __name__ == "__main__":
    scraper = RosterScraper()
    scraper.run()