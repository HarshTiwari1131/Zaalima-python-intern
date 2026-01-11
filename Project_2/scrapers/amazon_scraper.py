"""
Amazon Scraper - Extracts product information from Amazon.in
"""
import logging
from typing import Dict, Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from scrapers.base_scraper import BaseScraper
from scrapers.utils import clean_price, extract_rating

logger = logging.getLogger(__name__)


class AmazonScraper(BaseScraper):
    """Scraper for Amazon India"""
    
    def __init__(self, url: str):
        # Amazon requires Selenium for dynamic content
        super().__init__(url, use_selenium=True)
    
    def extract_product_info(self) -> Optional[Dict[str, any]]:
        """Extract product information from Amazon page"""
        try:
            product_info = {}
            
            # Product Name
            name_selectors = [
                '#productTitle',
                'span#productTitle',
                'h1#title'
            ]
            for selector in name_selectors:
                name = self._safe_find(selector)
                if name:
                    product_info['name'] = name
                    break
            
            # Price - Amazon has multiple price elements
            price_selectors = [
                'span.a-price-whole',
                '.a-price .a-offscreen',
                '#priceblock_ourprice',
                '#priceblock_dealprice',
                '.a-price-range .a-price .a-offscreen'
            ]
            
            price_str = None
            for selector in price_selectors:
                price_element = self._safe_find(selector)
                if price_element:
                    price_str = price_element
                    break
            
            if price_str:
                product_info['price'] = clean_price(price_str)
            else:
                product_info['price'] = None
                logger.warning("Could not find price on Amazon page")
            
            # Image URL
            image_selectors = [
                '#landingImage',
                '#imgBlkFront',
                '#ebooksImgBlkFront'
            ]
            for selector in image_selectors:
                image_url = self._safe_find(selector, attribute='src')
                if image_url:
                    product_info['image_url'] = image_url
                    break
            
            # Rating
            rating_selectors = [
                'span.a-icon-alt',
                'i.a-icon-star span.a-icon-alt',
                '#acrPopover'
            ]
            for selector in rating_selectors:
                rating_str = self._safe_find(selector)
                if rating_str:
                    product_info['rating'] = extract_rating(rating_str)
                    if product_info['rating']:
                        break
            
            # Availability
            availability_indicators = [
                '#availability span',
                '#outOfStock',
                '.a-declarative .a-color-success',
                '.a-declarative .a-color-state'
            ]
            
            availability = False
            for selector in availability_indicators:
                avail_text = self._safe_find(selector)
                if avail_text:
                    avail_lower = avail_text.lower()
                    if 'in stock' in avail_lower or 'available' in avail_lower:
                        availability = True
                        break
                    elif 'out of stock' in avail_lower or 'unavailable' in avail_lower:
                        availability = False
                        break
            
            product_info['availability'] = availability
            
            # Validate we got essential info
            if not product_info.get('name'):
                logger.error("Failed to extract product name from Amazon")
                return None
            
            return product_info
            
        except Exception as e:
            logger.error(f"Error extracting Amazon product info: {e}")
            return None
