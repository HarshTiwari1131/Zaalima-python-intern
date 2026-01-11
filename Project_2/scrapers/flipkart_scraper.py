"""
Flipkart Scraper - Extracts product information from Flipkart.com
"""
import logging
from typing import Dict, Optional

from scrapers.base_scraper import BaseScraper
from scrapers.utils import clean_price, extract_rating

logger = logging.getLogger(__name__)


class FlipkartScraper(BaseScraper):
    """Scraper for Flipkart"""
    
    def __init__(self, url: str):
        # Flipkart might work with requests, but Selenium is more reliable
        super().__init__(url, use_selenium=True)
    
    def extract_product_info(self) -> Optional[Dict[str, any]]:
        """Extract product information from Flipkart page"""
        try:
            product_info = {}
            
            # Product Name
            name_selectors = [
                'span.B_NuCI',
                'h1.yhB1nd',
                'h1 span',
                'span._35KyD6'
            ]
            for selector in name_selectors:
                name = self._safe_find(selector)
                if name:
                    product_info['name'] = name
                    break
            
            # Price - Enhanced with more selectors
            price_selectors = [
                'div._30jeq3._16Jk6d',
                'div._30jeq3',
                'div._3I9_wc._2p6lqe',
                'div._25b18c div._30jeq3',
                'div.Nx9bqj.CxhGGd',
                'div._16Jk6d',
                'span._30jeq3._16Jk6d',
                'div._30jeq3._1_WHN1',
                'div.Nx9bqj',
                'span.Nx9bqj',
                'div[class*="30jeq3"]',
                'span[class*="30jeq3"]'
            ]
            
            price_str = None
            
            # Try with BeautifulSoup selectors
            if self.soup:
                for selector in price_selectors:
                    try:
                        element = self.soup.select_one(selector)
                        if element:
                            price_str = element.get_text(strip=True)
                            logger.info(f"Found price with BS4 selector '{selector}': {price_str}")
                            break
                    except Exception as e:
                        continue
            
            # Fallback to Selenium if no price found
            if not price_str and self.driver:
                try:
                    # Try multiple Selenium strategies
                    for selector in price_selectors:
                        try:
                            elements = self.driver.find_elements('css selector', selector)
                            if elements and elements[0].text:
                                price_str = elements[0].text
                                logger.info(f"Found price with Selenium selector '{selector}': {price_str}")
                                break
                        except:
                            continue
                    
                    # Try XPath as last resort
                    if not price_str:
                        xpath_selectors = [
                            "//div[contains(@class, '30jeq3')]",
                            "//div[contains(@class, 'Nx9bqj')]",
                            "//span[contains(@class, '30jeq3')]"
                        ]
                        for xpath in xpath_selectors:
                            try:
                                elements = self.driver.find_elements('xpath', xpath)
                                if elements and elements[0].text:
                                    price_str = elements[0].text
                                    logger.info(f"Found price with XPath: {price_str}")
                                    break
                            except:
                                continue
                                
                except Exception as e:
                    logger.warning(f"Selenium price extraction error: {e}")
            
            if price_str:
                product_info['price'] = clean_price(price_str)
                logger.info(f"Final extracted price: {product_info['price']}")
            else:
                product_info['price'] = None
                logger.warning("Could not find price on Flipkart page with any method")
            
            # Image URL
            image_selectors = [
                'img._396cs4',
                'img._2r_T1I',
                'div._1AtVbE img',
                'img.CXW8mj'
            ]
            for selector in image_selectors:
                image_url = self._safe_find(selector, attribute='src')
                if image_url:
                    product_info['image_url'] = image_url
                    break
            
            # Rating
            rating_selectors = [
                'div._3LWZlK',
                'div._3LWZlK._1rdVr6',
                'div.gUuXy-'
            ]
            for selector in rating_selectors:
                rating_str = self._safe_find(selector)
                if rating_str:
                    product_info['rating'] = extract_rating(rating_str)
                    if product_info['rating']:
                        break
            
            # Availability - Check for "Out of Stock" or "Add to Cart" button
            availability = True  # Default to available
            
            out_of_stock_selectors = [
                'div._16FRp0',
                'button._2KpZ6l._1sbqGr',
                'div._3xgqrA'
            ]
            
            for selector in out_of_stock_selectors:
                element = self._safe_find(selector)
                if element and ('out of stock' in element.lower() or 'notify me' in element.lower()):
                    availability = False
                    break
            
            # Check for Add to Cart button (indicates in stock)
            cart_button = self._safe_find('button._2KpZ6l._2U9uOA._3v1-ww')
            if cart_button and 'add to cart' in cart_button.lower():
                availability = True
            
            product_info['availability'] = availability
            
            # Validate we got essential info
            if not product_info.get('name'):
                logger.error("Failed to extract product name from Flipkart")
                return None
            
            return product_info
            
        except Exception as e:
            logger.error(f"Error extracting Flipkart product info: {e}")
            return None
