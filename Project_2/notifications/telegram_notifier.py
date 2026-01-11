"""
Telegram notification system for price alerts
"""
import logging
from typing import Dict
from datetime import datetime

try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logging.warning("python-telegram-bot not installed. Telegram notifications disabled.")

import config

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Handles Telegram notifications for price drops"""
    
    def __init__(self):
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.bot = None
        
        if TELEGRAM_AVAILABLE and self.bot_token and self.chat_id:
            try:
                self.bot = Bot(token=self.bot_token)
                logger.info("Telegram bot initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Telegram bot: {e}")
        else:
            logger.info("Telegram notifications not configured")
    
    def send_price_alert(self, product_info: Dict, price_data: Dict[str, Dict]) -> bool:
        """
        Send price drop alert via Telegram
        
        Args:
            product_info: Product information dictionary
            price_data: Dictionary of platform prices
            
        Returns:
            True if message sent successfully, False otherwise
        """
        if not self.bot:
            logger.warning("Telegram bot not initialized")
            return False
        
        try:
            # Find lowest price
            lowest_platform = min(price_data.keys(), key=lambda k: price_data[k]['price'])
            lowest_price = price_data[lowest_platform]['price']
            
            # Build message
            message = self._create_message(product_info, price_data, lowest_platform, lowest_price)
            
            # Send message
            self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            
            # Send product image if available
            if product_info.get('image_url'):
                try:
                    self.bot.send_photo(
                        chat_id=self.chat_id,
                        photo=product_info['image_url']
                    )
                except Exception as e:
                    logger.warning(f"Failed to send product image: {e}")
            
            logger.info("Price alert sent via Telegram")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False
    
    def _create_message(self, product_info: Dict, price_data: Dict[str, Dict],
                       lowest_platform: str, lowest_price: float) -> str:
        """Create Telegram message text"""
        
        # Calculate discount if threshold available
        threshold = product_info.get('user_threshold_price')
        discount_text = ""
        if threshold and lowest_price < threshold:
            discount_pct = ((threshold - lowest_price) / threshold) * 100
            discount_text = f"\n💰 *{discount_pct:.1f}% below your threshold!*\n"
        
        # Build price comparison
        price_lines = []
        for platform, data in sorted(price_data.items(), key=lambda x: x[1]['price']):
            price = data['price']
            availability = "✅" if data.get('availability', True) else "❌"
            url = data.get('url', '')
            
            best_deal = "🏆 " if platform == lowest_platform else ""
            price_lines.append(f"{best_deal}*{platform.upper()}*: ₹{price:,.2f} {availability}")
            if url:
                price_lines.append(f"  🔗 [Buy Now]({url})")
        
        message = f"""
🔔 *PRICE DROP ALERT!*

*{product_info['name'][:100]}*
{discount_text}
⏰ {datetime.now().strftime('%Y-%m-%d %I:%M %p')}

📊 *Price Comparison:*
{chr(10).join(price_lines)}

Don't miss this deal! Prices may change at any time.
        """.strip()
        
        return message
    
    def send_summary(self, summary: Dict) -> bool:
        """Send daily/weekly summary via Telegram"""
        if not self.bot:
            return False
        
        try:
            message = f"""
📊 *Price Tracker Summary*
📅 {datetime.now().strftime('%B %d, %Y')}

📦 Products Tracked: {summary.get('total_products', 0)}
📉 Price Drops: {summary.get('price_drops', 0)}
🏆 Best Deal: {summary.get('best_deal', 'None')}
💵 Avg Savings: ₹{summary.get('avg_savings', 0):,.2f}

Keep tracking for the best deals!
            """.strip()
            
            self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown'
            )
            
            logger.info("Summary sent via Telegram")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Telegram summary: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test Telegram bot connection"""
        if not self.bot:
            logger.error("Telegram bot not initialized")
            return False
        
        try:
            self.bot.send_message(
                chat_id=self.chat_id,
                text="✅ Test message: Telegram bot is working!"
            )
            logger.info("Telegram connection test successful")
            return True
        except Exception as e:
            logger.error(f"Telegram connection test failed: {e}")
            return False
