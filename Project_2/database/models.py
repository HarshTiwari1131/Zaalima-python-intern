"""
Database models for Price Tracker
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Product(Base):
    """Product table - stores tracked products"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(500), nullable=False)
    original_url = Column(Text, nullable=False)
    original_platform = Column(String(50), nullable=False)
    user_threshold_price = Column(Float, nullable=True)
    date_added = Column(DateTime, default=datetime.now)
    last_checked = Column(DateTime, default=datetime.now)
    status = Column(String(20), default='active')  # active/inactive
    image_url = Column(Text, nullable=True)
    
    # Relationship
    price_history = relationship('PriceHistory', back_populates='product', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.product_name[:30]}...')>"


class PriceHistory(Base):
    """Price history table - stores price changes over time"""
    __tablename__ = 'price_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    platform = Column(String(50), nullable=False)  # amazon, flipkart, etc.
    price = Column(Float, nullable=False)
    availability = Column(Boolean, default=True)
    rating = Column(Float, nullable=True)
    product_url = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.now)
    
    # Relationship
    product = relationship('Product', back_populates='price_history')
    
    def __repr__(self):
        return f"<PriceHistory(product_id={self.product_id}, platform='{self.platform}', price={self.price})>"


class UserSettings(Base):
    """User settings table - stores notification preferences"""
    __tablename__ = 'user_settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=True)
    telegram_chat_id = Column(String(100), nullable=True)
    notification_preferences = Column(String(100), default='email')  # email, telegram, both
    email_enabled = Column(Boolean, default=True)
    telegram_enabled = Column(Boolean, default=False)
    scrape_interval_hours = Column(Integer, default=6)
    default_threshold_percentage = Column(Float, default=10.0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f"<UserSettings(email='{self.email}')>"
