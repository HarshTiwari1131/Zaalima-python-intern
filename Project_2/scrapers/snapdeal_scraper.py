"""
Snapdeal Scraper - Extracts product information from Snapdeal.com
"""
import logging
from typing import Dict, Optional

from scrapers.base_scraper import BaseScraper
from scrapers.utils import clean_price, extract_rating

logger = logging.getLogger(__name__)


class SnapdealScraper(BaseScraper):
    """Scraper for Snapdeal"""
    
    def __init__(self, url: str):
        super().__init__(url, use_selenium=False)  # Snapdeal works well with requests
    
    def extract_product_info(self) -> Optional[Dict[str, any]]:
        """Extract product information from Snapdeal page"""
        try:
            product_info = {}
            
            # Product Name
            name_selectors = [
                'h1[itemprop="name"]',
                'h1.pdp-e-i-head',
                'h1'
            ]
            for selector in name_selectors:
                name = self._safe_find(selector)
                if name:
                    product_info['name'] = name
                    break
            
            # Price
            price_selectors = [
                'span[itemprop="price"]',
                'span.payBlkBig',
                'span.lfloat.prodPrice.pdp-final-price'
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
                logger.warning("Could not find price on Snapdeal page")
            
            # Image URL
            image_selectors = [
                'img[itemprop="image"]',
                'img.cloudzoom',
                'img#bx-main-img'
            ]
            for selector in image_selectors:
                image_url = self._safe_find(selector, attribute='src')
                if image_url:
                    product_info['image_url'] = image_url
                    break
            
            # Rating
            rating_selectors = [
                'span[itemprop="ratingValue"]',
                'span.avrg-rating',
                'span.filled-stars'
            ]
            for selector in rating_selectors:
                rating_str = self._safe_find(selector)
                if rating_str:
                    product_info['rating'] = extract_rating(rating_str)
                    if product_info['rating']:
                        break
            
            # Availability
            availability = True
            
            out_of_stock_selectors = [
                'div.sold-out-err',
                'span.out-of-stock',
                'div.notify-me'
            ]
            
            for selector in out_of_stock_selectors:
                element = self._safe_find(selector)
                if element:
                    availability = False
                    break
            
            # Check for "Add to Cart" button
            cart_button = self._safe_find('span.sd-button-text')
            if cart_button and 'add to cart' in cart_button.lower():
                availability = True
            
            product_info['availability'] = availability
            
            # Validate we got essential info
            if not product_info.get('name'):
                logger.error("Failed to extract product name from Snapdeal")
                return None
            
            return product_info
            
        except Exception as e:
            logger.error(f"Error extracting Snapdeal product info: {e}")
            return None
