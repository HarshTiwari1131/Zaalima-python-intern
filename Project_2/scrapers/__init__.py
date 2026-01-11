"""Scrapers package initialization"""
from scrapers.base_scraper import BaseScraper
from scrapers.amazon_scraper import AmazonScraper
from scrapers.flipkart_scraper import FlipkartScraper
from scrapers.meesho_scraper import MeeshoScraper
from scrapers.snapdeal_scraper import SnapdealScraper
import config

def get_scraper(url: str):
    """Factory function to get appropriate scraper based on URL"""
    platform = config.detect_platform(url)
    
    scraper_map = {
        'amazon': AmazonScraper,
        'flipkart': FlipkartScraper,
        'meesho': MeeshoScraper,
        'snapdeal': SnapdealScraper
    }
    
    scraper_class = scraper_map.get(platform)
    if scraper_class:
        return scraper_class(url)
    else:
        raise ValueError(f"Unsupported platform: {platform}")


__all__ = [
    'BaseScraper',
    'AmazonScraper',
    'FlipkartScraper',
    'MeeshoScraper',
    'SnapdealScraper',
    'get_scraper'
]
