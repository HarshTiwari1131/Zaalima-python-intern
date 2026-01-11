"""
Base Scraper Class - Common functionality for all platform scrapers
"""
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import logging
from typing import Dict, Optional
import time

from scrapers.utils import (
    clean_price, extract_rating, get_random_user_agent,
    random_delay, is_valid_url
)
import config

logger = logging.getLogger(__name__)


class BaseScraper:
    """Base class for all platform scrapers"""
    
    def __init__(self, url: str, use_selenium: bool = False):
        """
        Initialize scraper
        
        Args:
            url: Product URL to scrape
            use_selenium: Whether to use Selenium for dynamic content
        """
        self.url = url
        self.use_selenium = use_selenium
        self.platform = self._detect_platform()
        self.soup = None
        self.driver = None
        
        # Default headers
        self.headers = {
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def _detect_platform(self) -> str:
        """Detect platform from URL"""
        return config.detect_platform(self.url)
    
    def fetch_page(self, max_retries: int = 3) -> bool:
        """
        Fetch page content with retry logic
        
        Args:
            max_retries: Maximum number of retry attempts
            
        Returns:
            True if successful, False otherwise
        """
        if not is_valid_url(self.url):
            logger.error(f"Invalid URL: {self.url}")
            return False
        
        for attempt in range(max_retries):
            try:
                if self.use_selenium:
                    return self._fetch_with_selenium()
                else:
                    return self._fetch_with_requests()
            
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout on attempt {attempt + 1}/{max_retries} for {self.url}")
                if attempt < max_retries - 1:
                    random_delay(2, 5)
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed on attempt {attempt + 1}/{max_retries}: {e}")
                if attempt < max_retries - 1:
                    random_delay(3, 7)
            
            except Exception as e:
                logger.error(f"Unexpected error fetching page: {e}")
                return False
        
        logger.error(f"Failed to fetch page after {max_retries} attempts")
        return False
    
    def _fetch_with_requests(self) -> bool:
        """Fetch page using requests library"""
        try:
            response = requests.get(
                self.url,
                headers=self.headers,
                timeout=config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            
            self.soup = BeautifulSoup(response.content, 'lxml')
            logger.info(f"Successfully fetched {self.platform} page with requests")
            return True
            
        except Exception as e:
            logger.error(f"Requests fetch failed: {e}")
            raise
    
    def _fetch_with_selenium(self) -> bool:
        """Fetch page using Selenium for dynamic content"""
        try:
            # Setup Chrome options
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in background
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument(f'user-agent={get_random_user_agent()}')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            # Initialize driver - fix for Windows architecture issue
            try:
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                logger.warning(f"ChromeDriverManager failed: {e}. Trying system chromedriver...")
                # Try without service (uses system PATH)
                self.driver = webdriver.Chrome(options=chrome_options)
            
            # Set page load timeout
            self.driver.set_page_load_timeout(config.REQUEST_TIMEOUT)
            
            # Load page
            self.driver.get(self.url)
            
            # Wait for page to load (adjust selector based on platform)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Small delay to ensure dynamic content loads
            time.sleep(2)
            
            # Get page source and parse
            self.soup = BeautifulSoup(self.driver.page_source, 'lxml')
            
            logger.info(f"Successfully fetched {self.platform} page with Selenium")
            return True
            
        except Exception as e:
            logger.error(f"Selenium fetch failed: {e}")
            raise
        finally:
            if self.driver:
                self.driver.quit()
    
    def extract_product_info(self) -> Dict[str, any]:
        """
        Extract product information (to be implemented by subclasses)
        
        Returns:
            Dictionary with product info: name, price, image_url, rating, availability, url
        """
        raise NotImplementedError("Subclasses must implement extract_product_info()")
    
    def scrape(self) -> Optional[Dict[str, any]]:
        """
        Main scraping method
        
        Returns:
            Product information dictionary or None if failed
        """
        try:
            logger.info(f"Starting to scrape {self.platform}: {self.url}")
            
            # Fetch page
            if not self.fetch_page():
                return None
            
            # Extract product info
            product_info = self.extract_product_info()
            
            if product_info:
                product_info['platform'] = self.platform
                product_info['url'] = self.url
                logger.info(f"Successfully scraped product: {product_info.get('name', 'Unknown')}")
                return product_info
            else:
                logger.warning(f"No product info extracted from {self.url}")
                return None
            
        except Exception as e:
            logger.error(f"Scraping failed for {self.url}: {e}")
            return None
        
        finally:
            # Cleanup
            if self.driver:
                self.driver.quit()
            # Random delay before next request
            random_delay()
    
    def _safe_find(self, selector: str, attribute: str = None, default: str = None):
        """
        Safely find element and extract text or attribute
        
        Args:
            selector: CSS selector
            attribute: Attribute to extract (None for text)
            default: Default value if not found
        """
        try:
            element = self.soup.select_one(selector)
            if element:
                if attribute:
                    return element.get(attribute, default)
                else:
                    return element.get_text(strip=True)
            return default
        except Exception as e:
            logger.debug(f"Error finding element '{selector}': {e}")
            return default
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(platform='{self.platform}', url='{self.url[:50]}...')>"
