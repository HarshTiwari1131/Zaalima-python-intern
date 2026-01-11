"""
Configuration management for Price Tracker application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Database
DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/price_tracker.db')
DATABASE_FULL_PATH = BASE_DIR / DATABASE_PATH

# Email Configuration
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SENDER_EMAIL = os.getenv('SENDER_EMAIL', '')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', '')

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

# Scraping Configuration
SCRAPE_INTERVAL_HOURS = int(os.getenv('SCRAPE_INTERVAL_HOURS', 6))
REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 30))
USER_AGENT = os.getenv('USER_AGENT', 
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

# Delays
MIN_DELAY = int(os.getenv('MIN_DELAY_BETWEEN_REQUESTS', 2))
MAX_DELAY = int(os.getenv('MAX_DELAY_BETWEEN_REQUESTS', 5))

# Default Settings
DEFAULT_PRICE_DROP_PERCENTAGE = float(os.getenv('DEFAULT_PRICE_DROP_PERCENTAGE', 10))

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/price_tracker.log')
LOG_FILE_PATH = BASE_DIR / LOG_FILE

# Ensure directories exist
(BASE_DIR / 'data').mkdir(exist_ok=True)
(BASE_DIR / 'logs').mkdir(exist_ok=True)

# Platform detection patterns
PLATFORM_PATTERNS = {
    'amazon': ['amazon.in', 'amazon.com'],
    'flipkart': ['flipkart.com'],
    'meesho': ['meesho.com'],
    'snapdeal': ['snapdeal.com']
}

def detect_platform(url: str) -> str:
    """Detect e-commerce platform from URL"""
    url_lower = url.lower()
    for platform, patterns in PLATFORM_PATTERNS.items():
        if any(pattern in url_lower for pattern in patterns):
            return platform
    return 'unknown'
