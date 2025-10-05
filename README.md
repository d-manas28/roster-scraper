# roster-scraper# Roster Supplier Scraper

Web scraper for extracting UGC creator and video editor profiles from Fiverr and Upwork.

## Features

- Scrapes 50+ profiles per role (UGC, Video)
- Extracts: name, email, profile link, social media handles
- Email discovery via:
  - Social media bios (Instagram, TikTok, LinkedIn)
  - Personal websites
  - Hunter.io API
  - Apollo.io API
- Data validation and deduplication
- CSV export

## Setup

### 1. Install Dependencies
Supported Python Version: Python 3.11.13
```bash
pip install -r requirements.txt or 
pip3 install -r requirements.txt
playwright install chromium
```

### 2. Configure API Keys

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
HUNTER_API_KEY=your_key_here
APOLLO_API_KEY=your_key_here
```

**Note:** Hunter.io and Apollo.io are optional but recommended for better email discovery.

### 3. Project Structure

```
roster-scraper/
├── config/
│   └── settings.py
├── scrapers/
│   ├── fiverr_scraper.py
│   ├── upwork_scraper.py
│   └── social_scraper.py
├── utils/
│   ├── email_finder.py
│   └── validators.py
├── data/output/
├── logs/
├── main.py
├── requirements.txt
└── .env
```

## Usage

Run the scraper:

```bash
python main.py
```

Output files saved to `data/output/`:
- `roster_suppliers_[timestamp].csv` - All profiles
- `roster_suppliers_ugc_[timestamp].csv` - UGC only
- `roster_suppliers_video_[timestamp].csv` - Video only

## Configuration

Edit `config/settings.py` to adjust:
- `TARGET_PROFILES_PER_ROLE` - Profiles per role (default: 50)
- `REQUEST_DELAY` - Delay between requests (default: 2s)
- `HEADLESS` - Run browser in headless mode (default: True)

## Data Quality

The scraper automatically:
- Filters brand/company names (Studio, Media, Agency, etc.)
- Validates email formats
- Removes duplicates
- Validates URLs

## Limitations

**Email Discovery:**
- Emails are not publicly visible on Fiverr/Upwork
- Hybrid approach used: social media → Hunter.io → Apollo.io
- Success rate depends on:
  - Creators linking social profiles
  - API availability and limits
  - Personal websites containing emails

**Note:** This limitation was documented as it's a platform privacy constraint, not a technical limitation.

## API Requirements

**Hunter.io** (Optional)
- Free tier: 25 searches/month
- Sign up: https://hunter.io

**Apollo.io** (Optional)
- Free tier: 50 email credits/month
- Sign up: https://apollo.io

## Scalability

The solution scales to 1,000+ profiles by:
- Modular design per platform
- Rate limiting and retry logic
- Pagination handling
- Efficient data structures
- Parallel processing capability (can be added)

## Troubleshooting

**Playwright errors:**
```bash
playwright install chromium
```

**Rate limiting:**
- Increase `REQUEST_DELAY` in settings.py
- Consider using proxy rotation

**No profiles found:**
- Check platform selectors (may change over time)
- Run with `HEADLESS=False` to debug

## Time Estimate

Approximate runtime for 100 profiles:
- Scraping: 15-25 minutes
- Email discovery: 10-20 minutes
- Total: ~30-45 minutes