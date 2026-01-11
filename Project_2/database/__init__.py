"""Database package initialization"""
from database.db_manager import DatabaseManager, db
from database.models import Product, PriceHistory, UserSettings

__all__ = ['DatabaseManager', 'db', 'Product', 'PriceHistory', 'UserSettings']
