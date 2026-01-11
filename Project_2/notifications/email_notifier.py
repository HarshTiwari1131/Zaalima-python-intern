"""
Email notification system for price alerts
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import logging
from typing import Dict, List
from datetime import datetime

import config

logger = logging.getLogger(__name__)


class EmailNotifier:
    """Handles email notifications for price drops"""
    
    def __init__(self):
        self.smtp_server = config.SMTP_SERVER
        self.smtp_port = config.SMTP_PORT
        self.sender_email = config.SENDER_EMAIL
        self.sender_password = config.SENDER_PASSWORD
    
    def send_price_alert(self, recipient_email: str, product_info: Dict, 
                        price_data: Dict[str, Dict]) -> bool:
        """
        Send price drop alert email
        
        Args:
            recipient_email: Recipient's email address
            product_info: Product information dictionary
            price_data: Dictionary of platform prices
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🔥 Price Drop Alert: {product_info['name'][:50]}"
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            
            # Find lowest price
            lowest_platform = min(price_data.keys(), key=lambda k: price_data[k]['price'])
            lowest_price = price_data[lowest_platform]['price']
            
            # Create HTML email body
            html_body = self._create_email_html(product_info, price_data, lowest_platform, lowest_price)
            
            # Attach HTML body
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Price alert email sent to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def _create_email_html(self, product_info: Dict, price_data: Dict[str, Dict],
                          lowest_platform: str, lowest_price: float) -> str:
        """Create HTML email body"""
        
        # Calculate discount if threshold is available
        threshold = product_info.get('user_threshold_price')
        discount_text = ""
        if threshold and lowest_price < threshold:
            discount_pct = ((threshold - lowest_price) / threshold) * 100
            discount_text = f"<p style='color: #00aa00; font-size: 18px;'><strong>💰 {discount_pct:.1f}% below your threshold!</strong></p>"
        
        # Build price comparison table
        price_rows = ""
        for platform, data in sorted(price_data.items(), key=lambda x: x[1]['price']):
            price = data['price']
            availability = "✅ In Stock" if data.get('availability', True) else "❌ Out of Stock"
            url = data.get('url', '')
            
            bg_color = "#e8f5e9" if platform == lowest_platform else "#ffffff"
            best_deal = "<strong>🏆 BEST DEAL</strong>" if platform == lowest_platform else ""
            
            price_rows += f"""
            <tr style='background-color: {bg_color};'>
                <td style='padding: 10px; border: 1px solid #ddd;'><strong>{platform.upper()}</strong> {best_deal}</td>
                <td style='padding: 10px; border: 1px solid #ddd; font-size: 18px;'><strong>₹{price:,.2f}</strong></td>
                <td style='padding: 10px; border: 1px solid #ddd;'>{availability}</td>
                <td style='padding: 10px; border: 1px solid #ddd;'>
                    <a href='{url}' style='background-color: #4CAF50; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px;'>View Deal</a>
                </td>
            </tr>
            """
        
        html = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                    .content {{ background-color: #f9f9f9; padding: 20px; border-radius: 0 0 8px 8px; }}
                    table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                    th {{ background-color: #4CAF50; color: white; padding: 12px; text-align: left; }}
                    .footer {{ text-align: center; margin-top: 20px; font-size: 12px; color: #666; }}
                </style>
            </head>
            <body>
                <div class='container'>
                    <div class='header'>
                        <h1>🔥 Price Drop Alert!</h1>
                    </div>
                    <div class='content'>
                        <h2>{product_info['name']}</h2>
                        {discount_text}
                        
                        <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %I:%M %p')}</p>
                        
                        <h3>📊 Price Comparison Across Platforms:</h3>
                        <table>
                            <tr>
                                <th>Platform</th>
                                <th>Price</th>
                                <th>Availability</th>
                                <th>Action</th>
                            </tr>
                            {price_rows}
                        </table>
                        
                        <p style='text-align: center; margin-top: 30px;'>
                            <strong>Don't miss this deal!</strong><br>
                            Prices may change at any time.
                        </p>
                    </div>
                    <div class='footer'>
                        <p>You are receiving this email because you set up a price alert.</p>
                        <p>Powered by Price Tracker Pro</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return html
    
    def send_summary_email(self, recipient_email: str, summary: Dict) -> bool:
        """Send daily/weekly summary email"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"📊 Price Tracker Summary - {datetime.now().strftime('%B %d, %Y')}"
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            
            html_body = f"""
            <html>
                <body style='font-family: Arial, sans-serif;'>
                    <h2>Your Price Tracker Summary</h2>
                    <p><strong>Total Products Tracked:</strong> {summary.get('total_products', 0)}</p>
                    <p><strong>Price Drops Detected:</strong> {summary.get('price_drops', 0)}</p>
                    <p><strong>Best Deal:</strong> {summary.get('best_deal', 'No significant deals')}</p>
                    <p><strong>Average Savings:</strong> ₹{summary.get('avg_savings', 0):,.2f}</p>
                    
                    <p>Keep tracking to get the best deals!</p>
                    <p><em>Powered by Price Tracker Pro</em></p>
                </body>
            </html>
            """
            
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"Summary email sent to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send summary email: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test SMTP connection"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
            logger.info("SMTP connection test successful")
            return True
        except Exception as e:
            logger.error(f"SMTP connection test failed: {e}")
            return False
