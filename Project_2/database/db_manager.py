"""
Database Manager - handles all database operations
"""
import sqlite3
from sqlalchemy import create_engine, desc, func
from sqlalchemy.orm import sessionmaker, scoped_session
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import logging

from database.models import Base, Product, PriceHistory, UserSettings
import config

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE_PATH),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self, db_path: str = None):
        """Initialize database connection"""
        if db_path is None:
            db_path = config.DATABASE_FULL_PATH
        
        # Create database URL
        self.db_url = f'sqlite:///{db_path}'
        self.engine = create_engine(self.db_url, echo=False)
        
        # Create all tables
        Base.metadata.create_all(self.engine)
        
        # Create session factory
        session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(session_factory)
        
        logger.info(f"Database initialized at {db_path}")
    
    def get_session(self):
        """Get a new database session"""
        return self.Session()
    
    # ============ PRODUCT OPERATIONS ============
    
    def add_product(self, product_name: str, original_url: str, platform: str, 
                   threshold_price: float = None, image_url: str = None) -> dict:
        """Add a new product to track"""
        session = self.get_session()
        try:
            product = Product(
                product_name=product_name,
                original_url=original_url,
                original_platform=platform,
                user_threshold_price=threshold_price,
                image_url=image_url,
                status='active'
            )
            session.add(product)
            session.commit()
            session.refresh(product)  # Get the ID
            
            # Convert to dict before closing session
            product_dict = {
                'id': product.id,
                'product_name': product.product_name,
                'original_url': product.original_url,
                'original_platform': product.original_platform,
                'user_threshold_price': product.user_threshold_price,
                'image_url': product.image_url,
                'status': product.status,
                'last_checked': product.last_checked,
                'date_added': product.date_added
            }
            logger.info(f"Added product: {product_name} from {platform}")
            return product_dict
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding product: {e}")
            raise
        finally:
            session.close()
    
    def get_all_products(self, status: str = 'active') -> List[dict]:
        """Get all products with specific status"""
        session = self.get_session()
        try:
            products = session.query(Product).filter(Product.status == status).all()
            # Convert to dicts before closing session
            products_list = [{
                'id': p.id,
                'product_name': p.product_name,
                'original_url': p.original_url,
                'original_platform': p.original_platform,
                'user_threshold_price': p.user_threshold_price,
                'image_url': p.image_url,
                'status': p.status,
                'last_checked': p.last_checked,
                'date_added': p.date_added
            } for p in products]
            return products_list
        finally:
            session.close()
    
    def search_products_by_name(self, search_term: str, status: str = 'active') -> List[dict]:
        """Search products by name"""
        session = self.get_session()
        try:
            products = session.query(Product).filter(
                Product.product_name.ilike(f'%{search_term}%'),
                Product.status == status
            ).all()
            # Convert to dicts
            products_list = [{
                'id': p.id,
                'product_name': p.product_name,
                'original_url': p.original_url,
                'original_platform': p.original_platform,
                'user_threshold_price': p.user_threshold_price,
                'image_url': p.image_url,
                'status': p.status,
                'last_checked': p.last_checked,
                'date_added': p.date_added
            } for p in products]
            return products_list
        finally:
            session.close()
    
    def get_product_by_id(self, product_id: int) -> Optional[dict]:
        """Get product by ID"""
        session = self.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if not product:
                return None
            # Convert to dict
            product_dict = {
                'id': product.id,
                'product_name': product.product_name,
                'original_url': product.original_url,
                'original_platform': product.original_platform,
                'user_threshold_price': product.user_threshold_price,
                'image_url': product.image_url,
                'status': product.status,
                'last_checked': product.last_checked,
                'date_added': product.date_added
            }
            return product_dict
        finally:
            session.close()
        """Get product by ID"""
        session = self.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            return product
        finally:
            session.close()
    
    def update_product_status(self, product_id: int, status: str):
        """Update product status (active/inactive)"""
        session = self.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                product.status = status
                session.commit()
                logger.info(f"Updated product {product_id} status to {status}")
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating product status: {e}")
            raise
        finally:
            session.close()
    
    def update_product_threshold(self, product_id: int, threshold_price: float):
        """Update price threshold for a product"""
        session = self.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                product.user_threshold_price = threshold_price
                session.commit()
                logger.info(f"Updated product {product_id} threshold to {threshold_price}")
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating threshold: {e}")
            raise
        finally:
            session.close()
    
    def delete_product(self, product_id: int):
        """Delete a product and its price history"""
        session = self.get_session()
        try:
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                session.delete(product)
                session.commit()
                logger.info(f"Deleted product {product_id}")
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting product: {e}")
            raise
        finally:
            session.close()
    
    # ============ PRICE HISTORY OPERATIONS ============
    
    def add_price_entry(self, product_id: int, platform: str, price: float,
                       availability: bool = True, rating: float = None,
                       product_url: str = None) -> PriceHistory:
        """Add a price history entry"""
        session = self.get_session()
        try:
            price_entry = PriceHistory(
                product_id=product_id,
                platform=platform,
                price=price,
                availability=availability,
                rating=rating,
                product_url=product_url
            )
            session.add(price_entry)
            
            # Update product's last_checked time
            product = session.query(Product).filter(Product.id == product_id).first()
            if product:
                product.last_checked = datetime.now()
            
            session.commit()
            logger.debug(f"Added price entry: Product {product_id}, {platform}, ₹{price}")
            return price_entry
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding price entry: {e}")
            raise
        finally:
            session.close()
    
    def get_price_history(self, product_id: int, platform: str = None, 
                         days: int = None) -> List[PriceHistory]:
        """Get price history for a product"""
        session = self.get_session()
        try:
            query = session.query(PriceHistory).filter(PriceHistory.product_id == product_id)
            
            if platform:
                query = query.filter(PriceHistory.platform == platform)
            
            if days:
                start_date = datetime.now() - timedelta(days=days)
                query = query.filter(PriceHistory.timestamp >= start_date)
            
            history = query.order_by(PriceHistory.timestamp.desc()).all()
            return history
        finally:
            session.close()
    
    def get_latest_prices(self, product_id: int) -> Dict[str, Dict]:
        """Get latest price for each platform"""
        session = self.get_session()
        try:
            # Subquery to get the latest timestamp for each platform
            subquery = session.query(
                PriceHistory.platform,
                func.max(PriceHistory.timestamp).label('max_timestamp')
            ).filter(
                PriceHistory.product_id == product_id
            ).group_by(PriceHistory.platform).subquery()
            
            # Join to get the full records
            latest_prices = session.query(PriceHistory).join(
                subquery,
                (PriceHistory.platform == subquery.c.platform) &
                (PriceHistory.timestamp == subquery.c.max_timestamp)
            ).filter(PriceHistory.product_id == product_id).all()
            
            # Format as dictionary
            result = {}
            for entry in latest_prices:
                result[entry.platform] = {
                    'price': entry.price,
                    'availability': entry.availability,
                    'rating': entry.rating,
                    'url': entry.product_url,
                    'timestamp': entry.timestamp
                }
            
            return result
        finally:
            session.close()
    
    def get_price_statistics(self, product_id: int, platform: str, days: int = 30) -> Dict:
        """Get price statistics for a product on a platform"""
        session = self.get_session()
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            stats = session.query(
                func.avg(PriceHistory.price).label('avg_price'),
                func.min(PriceHistory.price).label('min_price'),
                func.max(PriceHistory.price).label('max_price')
            ).filter(
                PriceHistory.product_id == product_id,
                PriceHistory.platform == platform,
                PriceHistory.timestamp >= start_date
            ).first()
            
            return {
                'avg_price': float(stats.avg_price) if stats.avg_price else 0,
                'min_price': float(stats.min_price) if stats.min_price else 0,
                'max_price': float(stats.max_price) if stats.max_price else 0
            }
        finally:
            session.close()
    
    # ============ USER SETTINGS OPERATIONS ============
    
    def get_or_create_settings(self) -> dict:
        """Get user settings or create default"""
        session = self.get_session()
        try:
            settings = session.query(UserSettings).first()
            if not settings:
                settings = UserSettings()
                session.add(settings)
                session.commit()
                logger.info("Created default user settings")
            
            # Return as dictionary to avoid DetachedInstanceError
            return {
                'id': settings.id,
                'email': settings.email,
                'telegram_chat_id': settings.telegram_chat_id,
                'notification_preferences': settings.notification_preferences,
                'email_enabled': settings.email_enabled,
                'telegram_enabled': settings.telegram_enabled,
                'scrape_interval_hours': settings.scrape_interval_hours,
                'default_threshold_percentage': settings.default_threshold_percentage
            }
        finally:
            session.close()
    
    def update_settings(self, **kwargs):
        """Update user settings"""
        session = self.get_session()
        try:
            settings = session.query(UserSettings).first()
            if not settings:
                settings = UserSettings()
                session.add(settings)
            
            for key, value in kwargs.items():
                if hasattr(settings, key):
                    setattr(settings, key, value)
            
            settings.updated_at = datetime.now()
            session.commit()
            logger.info("Updated user settings")
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating settings: {e}")
            raise
        finally:
            session.close()
    
    def close(self):
        """Close database connection"""
        self.Session.remove()
        logger.info("Database connection closed")


# Create global database instance
db = DatabaseManager()
