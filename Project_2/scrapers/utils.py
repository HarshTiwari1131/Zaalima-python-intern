"""
Utility functions for web scraping
"""
import re
import time
import random
import logging
from typing import Optional
from fake_useragent import UserAgent

import config

logger = logging.getLogger(__name__)


def clean_price(price_str: str) -> Optional[float]:
    """
    Clean and convert price string to float
    Examples:
        '₹1,299' -> 1299.0
        'Rs. 2,50,000' -> 250000.0
        '$99.99' -> 99.99
    """
    if not price_str:
        return None
    
    try:
        # Remove currency symbols and whitespace
        cleaned = re.sub(r'[₹$Rs.,\s]', '', price_str)
        # Extract first number found
        match = re.search(r'\d+', cleaned)
        if match:
            return float(cleaned)
        return None
    except (ValueError, AttributeError) as e:
        logger.warning(f"Failed to clean price '{price_str}': {e}")
        return None


def extract_rating(rating_str: str) -> Optional[float]:
    """
    Extract rating from string
    Examples:
        '4.5 out of 5' -> 4.5
        '4.2★' -> 4.2
    """
    if not rating_str:
        return None
    
    try:
        # Extract first decimal or integer number
        match = re.search(r'(\d+\.?\d*)', rating_str)
        if match:
            rating = float(match.group(1))
            # Ratings are typically 0-5
            return rating if 0 <= rating <= 5 else None
        return None
    except (ValueError, AttributeError) as e:
        logger.warning(f"Failed to extract rating '{rating_str}': {e}")
        return None


def get_random_user_agent() -> str:
    """Get a random user agent string"""
    try:
        ua = UserAgent()
        return ua.random
    except Exception:
        # Fallback to default
        return config.USER_AGENT


def random_delay(min_delay: int = None, max_delay: int = None):
    """Add random delay between requests to avoid rate limiting"""
    if min_delay is None:
        min_delay = config.MIN_DELAY
    if max_delay is None:
        max_delay = config.MAX_DELAY
    
    delay = random.uniform(min_delay, max_delay)
    logger.debug(f"Waiting {delay:.2f} seconds...")
    time.sleep(delay)


def normalize_product_name(name: str) -> str:
    """Normalize product name for searching"""
    if not name:
        return ""
    
    # Convert to lowercase
    normalized = name.lower()
    
    # Remove special characters but keep spaces
    normalized = re.sub(r'[^\w\s]', ' ', normalized)
    
    # Remove extra whitespace
    normalized = ' '.join(normalized.split())
    
    return normalized


def extract_product_id_from_url(url: str, platform: str) -> Optional[str]:
    """Extract product ID from URL based on platform"""
    try:
        if platform == 'amazon':
            # Amazon: /dp/PRODUCTID or /gp/product/PRODUCTID
            match = re.search(r'/(?:dp|gp/product)/([A-Z0-9]+)', url)
            return match.group(1) if match else None
        
        elif platform == 'flipkart':
            # Flipkart: Usually has pid=PRODUCTID
            match = re.search(r'pid=([A-Z0-9]+)', url)
            return match.group(1) if match else None
        
        elif platform == 'meesho':
            # Meesho: Usually has product ID in path
            match = re.search(r'/p/([a-z0-9\-]+)', url)
            return match.group(1) if match else None
        
        elif platform == 'snapdeal':
            # Snapdeal: Usually in path
            match = re.search(r'/product/[^/]+/(\d+)', url)
            return match.group(1) if match else None
        
        return None
    except Exception as e:
        logger.warning(f"Failed to extract product ID from {url}: {e}")
        return None


def is_valid_url(url: str) -> bool:
    """Check if URL is valid"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None


def format_price_inr(price: float) -> str:
    """Format price in Indian Rupee format"""
    if price is None:
        return "N/A"
    return f"₹{price:,.2f}"


def calculate_discount_percentage(original_price: float, current_price: float) -> float:
    """Calculate discount percentage"""
    if not original_price or original_price == 0:
        return 0.0
    
    discount = ((original_price - current_price) / original_price) * 100
    return round(discount, 2)
