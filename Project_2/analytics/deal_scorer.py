"""
Deal scoring and analytics for product prices
"""
import logging
from typing import Dict, Optional
from datetime import datetime, timedelta
import pandas as pd

from database.db_manager import db

logger = logging.getLogger(__name__)


class DealScorer:
    """Calculate deal scores for products"""
    
    @staticmethod
    def calculate_deal_score(product_id: int, platform: str, current_price: float) -> tuple:
        """
        Calculate deal score (0-100) for a product
        
        Returns:
            tuple: (score, rating_text)
        """
        try:
            # Get price statistics for last 30 days
            stats = db.get_price_statistics(product_id, platform, days=30)
            
            if not stats or stats['avg_price'] == 0:
                return 50.0, "New Product"
            
            avg_price = stats['avg_price']
            max_price = stats['max_price']
            min_price = stats['min_price']
            
            # Component 1: Discount from average (40 points)
            if avg_price > 0:
                discount_from_avg = ((avg_price - current_price) / avg_price) * 40
            else:
                discount_from_avg = 0
            
            # Component 2: Discount from highest (30 points)
            if max_price > 0:
                discount_from_max = ((max_price - current_price) / max_price) * 30
            else:
                discount_from_max = 0
            
            # Component 3: Proximity to lowest (20 points)
            if min_price > 0:
                proximity_to_min = (1 - abs(current_price - min_price) / min_price) * 20
            else:
                proximity_to_min = 0
            
            # Component 4: Price trend (10 points)
            # If price is consistently dropping, bonus points
            trend_score = DealScorer._calculate_trend_score(product_id, platform)
            
            # Calculate total score
            score = discount_from_avg + discount_from_max + proximity_to_min + trend_score
            score = max(0, min(100, score))  # Clamp between 0-100
            
            # Determine rating text
            if score >= 80:
                rating = "🔥 Great Deal"
            elif score >= 60:
                rating = "✅ Good Deal"
            elif score >= 40:
                rating = "⚠️ Fair Price"
            else:
                rating = "❌ Not a Good Deal"
            
            return round(score, 1), rating
            
        except Exception as e:
            logger.error(f"Error calculating deal score: {e}")
            return 50.0, "Unknown"
    
    @staticmethod
    def _calculate_trend_score(product_id: int, platform: str) -> float:
        """Calculate trend score based on recent price movements"""
        try:
            history = db.get_price_history(product_id, platform, days=7)
            
            if len(history) < 2:
                return 5.0  # Neutral
            
            # Check if prices are trending down
            prices = [h.price for h in history[:5]]  # Last 5 entries
            
            if len(prices) < 2:
                return 5.0
            
            # Simple trend: if most recent price is lower than average of previous
            recent_price = prices[0]
            previous_avg = sum(prices[1:]) / len(prices[1:])
            
            if recent_price < previous_avg:
                return 10.0  # Downward trend - good!
            elif recent_price > previous_avg:
                return 0.0   # Upward trend - bad
            else:
                return 5.0   # Stable
                
        except Exception as e:
            logger.debug(f"Error calculating trend: {e}")
            return 5.0
    
    @staticmethod
    def get_best_platform(price_data: Dict[str, Dict]) -> tuple:
        """
        Get the best platform to buy from
        
        Returns:
            tuple: (platform_name, price, savings_percentage)
        """
        if not price_data:
            return None, None, 0
        
        # Filter only available products
        available = {k: v for k, v in price_data.items() if v.get('availability', True)}
        
        if not available:
            return None, None, 0
        
        # Find lowest price
        best_platform = min(available.keys(), key=lambda k: available[k]['price'])
        best_price = available[best_platform]['price']
        
        # Calculate savings vs average
        all_prices = [v['price'] for v in available.values()]
        avg_price = sum(all_prices) / len(all_prices)
        
        savings_pct = ((avg_price - best_price) / avg_price) * 100 if avg_price > 0 else 0
        
        return best_platform, best_price, round(savings_pct, 1)


class PriceAnalytics:
    """Analytics for price trends and patterns"""
    
    @staticmethod
    def get_price_trend_data(product_id: int, days: int = 30) -> pd.DataFrame:
        """Get price trend data for visualization"""
        try:
            history = db.get_price_history(product_id, days=days)
            
            if not history:
                return pd.DataFrame()
            
            # Convert to DataFrame
            data = []
            for entry in history:
                data.append({
                    'timestamp': entry.timestamp,
                    'platform': entry.platform,
                    'price': entry.price,
                    'availability': entry.availability
                })
            
            df = pd.DataFrame(data)
            return df
            
        except Exception as e:
            logger.error(f"Error getting price trend data: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def calculate_volatility(product_id: int, platform: str, days: int = 30) -> float:
        """Calculate price volatility (standard deviation / mean)"""
        try:
            history = db.get_price_history(product_id, platform, days=days)
            
            if len(history) < 2:
                return 0.0
            
            prices = [h.price for h in history]
            
            import numpy as np
            mean_price = np.mean(prices)
            std_price = np.std(prices)
            
            if mean_price > 0:
                volatility = (std_price / mean_price) * 100
                return round(volatility, 2)
            
            return 0.0
            
        except Exception as e:
            logger.error(f"Error calculating volatility: {e}")
            return 0.0
    
    @staticmethod
    def get_price_statistics_summary(product_id: int, platform: str) -> Dict:
        """Get comprehensive price statistics"""
        try:
            stats = db.get_price_statistics(product_id, platform, days=30)
            
            # Get latest price
            latest_prices = db.get_latest_prices(product_id)
            current_price = latest_prices.get(platform, {}).get('price', 0)
            
            if not current_price:
                return {}
            
            summary = {
                'current_price': current_price,
                'avg_price': stats.get('avg_price', 0),
                'min_price': stats.get('min_price', 0),
                'max_price': stats.get('max_price', 0),
                'volatility': PriceAnalytics.calculate_volatility(product_id, platform),
                'discount_from_avg': 0,
                'discount_from_max': 0,
                'is_at_lowest': False
            }
            
            # Calculate discounts
            if stats['avg_price'] > 0:
                summary['discount_from_avg'] = round(
                    ((stats['avg_price'] - current_price) / stats['avg_price']) * 100, 1
                )
            
            if stats['max_price'] > 0:
                summary['discount_from_max'] = round(
                    ((stats['max_price'] - current_price) / stats['max_price']) * 100, 1
                )
            
            # Check if at lowest
            if abs(current_price - stats['min_price']) < 0.01:
                summary['is_at_lowest'] = True
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting price statistics: {e}")
            return {}
