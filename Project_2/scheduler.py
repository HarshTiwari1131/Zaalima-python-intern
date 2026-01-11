"""
Background scheduler for automatic price checking
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import pytz

from database.db_manager import db
from scrapers import get_scraper
from notifications.email_notifier import EmailNotifier
from notifications.telegram_notifier import TelegramNotifier
import config

logger = logging.getLogger(__name__)


class PriceCheckScheduler:
    """Manages scheduled price checking"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=pytz.UTC)
        self.email_notifier = EmailNotifier()
        self.telegram_notifier = TelegramNotifier()
    
    def start(self, interval_hours: int = None):
        """Start the scheduler"""
        if interval_hours is None:
            interval_hours = config.SCRAPE_INTERVAL_HOURS
        
        # Add job to check prices
        self.scheduler.add_job(
            func=self.check_all_prices,
            trigger=IntervalTrigger(hours=interval_hours),
            id='price_check_job',
            name='Check all product prices',
            replace_existing=True
        )
        
        self.scheduler.start()
        logger.info(f"Scheduler started. Will check prices every {interval_hours} hours")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    def check_all_prices(self):
        """Check prices for all active products"""
        logger.info("=== Starting scheduled price check ===")
        
        try:
            # Get all active products
            products = db.get_all_products(status='active')
            
            if not products:
                logger.info("No active products to check")
                return
            
            logger.info(f"Checking {len(products)} products...")
            
            alerts_sent = 0
            errors = 0
            
            for product in products:
                try:
                    # Check price on original platform
                    self._check_product_price(product)
                    
                    # Check if alert should be sent
                    if self._should_send_alert(product):
                        self._send_alerts(product)
                        alerts_sent += 1
                    
                except Exception as e:
                    logger.error(f"Error checking product {product['id']}: {e}")
                    errors += 1
            
            logger.info(f"=== Price check complete. Alerts sent: {alerts_sent}, Errors: {errors} ===")
            
        except Exception as e:
            logger.error(f"Error in scheduled price check: {e}")
    
    def _check_product_price(self, product):
        """Check price for a single product"""
        try:
            # Scrape current price
            scraper = get_scraper(product['original_url'])
            product_info = scraper.scrape()
            
            if not product_info or not product_info.get('price'):
                logger.warning(f"Failed to get price for product {product['id']}")
                return
            
            # Save to database
            db.add_price_entry(
                product_id=product['id'],
                platform=product['original_platform'],
                price=product_info['price'],
                availability=product_info.get('availability', True),
                rating=product_info.get('rating'),
                product_url=product.original_url
            )
            
            logger.info(f"Updated price for {product.product_name}: ₹{product_info['price']}")
            
        except Exception as e:
            logger.error(f"Error checking price for product {product.id}: {e}")
            raise
    
    def _should_send_alert(self, product) -> bool:
        """Check if alert should be sent for this product"""
        try:
            # Get latest prices
            latest_prices = db.get_latest_prices(product.id)
            
            if not latest_prices:
                return False
            
            # Check if any price dropped below threshold
            if product.user_threshold_price:
                for platform, data in latest_prices.items():
                    if data['price'] <= product.user_threshold_price:
                        return True
            
            # Check if price is at 30-day low
            for platform, data in latest_prices.items():
                stats = db.get_price_statistics(product.id, platform, days=30)
                if stats and abs(data['price'] - stats['min_price']) < 0.01:
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking alert condition: {e}")
            return False
    
    def _send_alerts(self, product):
        """Send price alerts via configured channels"""
        try:
            # Get user settings
            settings = db.get_or_create_settings()
            
            # Get latest prices
            latest_prices = db.get_latest_prices(product['id'])
            
            product_info = {
                'id': product['id'],
                'name': product['product_name'],
                'image_url': product.get('image_url'),
                'user_threshold_price': product.get('user_threshold_price')
            }
            
            # Send email alert
            if settings.get('email_enabled') and settings.get('email'):
                try:
                    self.email_notifier.send_price_alert(
                        recipient_email=settings['email'],
                        product_info=product_info,
                        price_data=latest_prices
                    )
                    logger.info(f"Email alert sent for product {product['id']}")
                except Exception as e:
                    logger.error(f"Failed to send email alert: {e}")
            
            # Send Telegram alert
            if settings.get('telegram_enabled'):
                try:
                    self.telegram_notifier.send_price_alert(
                        product_info=product_info,
                        price_data=latest_prices
                    )
                    logger.info(f"Telegram alert sent for product {product.id}")
                except Exception as e:
                    logger.error(f"Failed to send Telegram alert: {e}")
            
        except Exception as e:
            logger.error(f"Error sending alerts: {e}")
    
    def run_manual_check(self):
        """Manually trigger a price check"""
        logger.info("Manual price check triggered")
        self.check_all_prices()


# Global scheduler instance
scheduler = PriceCheckScheduler()
