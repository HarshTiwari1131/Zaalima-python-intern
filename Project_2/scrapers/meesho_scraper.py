"""
Meesho Scraper - Extracts product information from Meesho.com
"""
import logging
from typing import Dict, Optional

from scrapers.base_scraper import BaseScraper
from scrapers.utils import clean_price, extract_rating

logger = logging.getLogger(__name__)


class MeeshoScraper(BaseScraper):
    """Scraper for Meesho"""
    
    def __init__(self, url: str):
        super().__init__(url, use_selenium=True)
    
    def extract_product_info(self) -> Optional[Dict[str, any]]:
        """Extract product information from Meesho page"""
        try:
            product_info = {}
            
            # Product Name
            name_selectors = [
                'h1.sc-dkrFOg',
                'h1',
                'span.sc-eDvSVe',
                '[data-testid="product-title"]'
            ]
            for selector in name_selectors:
                name = self._safe_find(selector)
                if name:
                    product_info['name'] = name
                    break
            
            # Price
            price_selectors = [
                'h4.sc-eDvSVe',
                'span[class*="price"]',
                'h4',
                '[data-testid="product-price"]'
            ]
            
            price_str = None
            for selector in price_selectors:
                price_element = self._safe_find(selector)
                if price_element and '₹' in price_element:
                    price_str = price_element
                    break
            
            if price_str:
                product_info['price'] = clean_price(price_str)
            else:
                product_info['price'] = None
                logger.warning("Could not find price on Meesho page")
            
            # Image URL
            image_selectors = [
                'img[alt*="product"]',
                'img.sc-fujyAs',
                'div.sc-jRQBWg img',
                'img'
            ]
            for selector in image_selectors:
                image_url = self._safe_find(selector, attribute='src')
                if image_url and 'http' in image_url:
                    product_info['image_url'] = image_url
                    break
            
            # Rating
            rating_selectors = [
                'span.sc-furwcr',
                'span[class*="rating"]',
                'div.sc-iBYQkv span'
            ]
            for selector in rating_selectors:
                rating_str = self._safe_find(selector)
                if rating_str:
                    product_info['rating'] = extract_rating(rating_str)
                    if product_info['rating']:
                        break
            
            # Availability - Meesho usually shows "Add to Cart" if available
            availability = True
            
            out_of_stock_text = self._safe_find('button[disabled]')
            if out_of_stock_text and 'out of stock' in out_of_stock_text.lower():
                availability = False
            
            # Check for add to cart button
            cart_button = self._safe_find('button[class*="AddToCart"]')
            if not cart_button:
                availability = False
            
            product_info['availability'] = availability
            
            # Validate we got essential info
            if not product_info.get('name'):
                logger.error("Failed to extract product name from Meesho")
                return None
            
            return product_info
            
        except Exception as e:
            logger.error(f"Error extracting Meesho product info: {e}")
            return None
