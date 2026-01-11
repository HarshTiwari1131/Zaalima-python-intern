"""
Price prediction using simple machine learning
"""
import logging
from typing import Optional
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

try:
    from sklearn.linear_model import LinearRegression
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn not installed. Price prediction disabled.")

from database.db_manager import db

logger = logging.getLogger(__name__)


class PricePredictor:
    """Predict future price trends using linear regression"""
    
    @staticmethod
    def predict_price_trend(product_id: int, platform: str, days_ahead: int = 7) -> Optional[dict]:
        """
        Predict price trend for next N days
        
        Returns:
            dict with prediction, trend, and suggestion
        """
        if not SKLEARN_AVAILABLE:
            return None
        
        try:
            # Get historical data (last 30 days)
            history = db.get_price_history(product_id, platform, days=30)
            
            if len(history) < 5:
                return {
                    'prediction': None,
                    'trend': 'insufficient_data',
                    'suggestion': 'Need more historical data for prediction'
                }
            
            # Prepare data for ML
            prices = []
            timestamps = []
            
            for entry in reversed(history):  # Oldest first
                prices.append(entry.price)
                timestamps.append(entry.timestamp.timestamp())
            
            # Convert to numpy arrays
            X = np.array(timestamps).reshape(-1, 1)
            y = np.array(prices)
            
            # Train model
            model = LinearRegression()
            model.fit(X, y)
            
            # Predict future prices
            current_time = datetime.now().timestamp()
            future_times = [current_time + (i * 24 * 3600) for i in range(1, days_ahead + 1)]
            future_X = np.array(future_times).reshape(-1, 1)
            
            predictions = model.predict(future_X)
            
            # Calculate trend
            current_price = prices[-1]
            predicted_price = predictions[-1]
            
            price_change = predicted_price - current_price
            price_change_pct = (price_change / current_price) * 100 if current_price > 0 else 0
            
            # Determine trend and suggestion
            if price_change_pct < -5:
                trend = 'falling'
                suggestion = f"Expected to drop {abs(price_change_pct):.1f}% in next {days_ahead} days. Consider waiting!"
            elif price_change_pct > 5:
                trend = 'rising'
                suggestion = f"Expected to rise {price_change_pct:.1f}% in next {days_ahead} days. Buy now!"
            else:
                trend = 'stable'
                suggestion = f"Stable pricing expected. Good time to buy."
            
            return {
                'prediction': round(predicted_price, 2),
                'current_price': round(current_price, 2),
                'trend': trend,
                'change_percentage': round(price_change_pct, 1),
                'suggestion': suggestion,
                'confidence': PricePredictor._calculate_confidence(model, X, y)
            }
            
        except Exception as e:
            logger.error(f"Error predicting price: {e}")
            return None
    
    @staticmethod
    def _calculate_confidence(model, X, y) -> str:
        """Calculate prediction confidence based on R² score"""
        try:
            r2_score = model.score(X, y)
            
            if r2_score > 0.7:
                return "high"
            elif r2_score > 0.4:
                return "medium"
            else:
                return "low"
        except Exception:
            return "unknown"
    
    @staticmethod
    def get_best_time_to_buy(product_id: int, platform: str) -> str:
        """Suggest best time to buy based on historical patterns"""
        try:
            history = db.get_price_history(product_id, platform, days=60)
            
            if len(history) < 10:
                return "Not enough data to determine best time to buy"
            
            # Analyze day of week patterns
            day_prices = {i: [] for i in range(7)}  # 0 = Monday, 6 = Sunday
            
            for entry in history:
                day = entry.timestamp.weekday()
                day_prices[day].append(entry.price)
            
            # Calculate average price for each day
            day_averages = {}
            for day, prices in day_prices.items():
                if prices:
                    day_averages[day] = sum(prices) / len(prices)
            
            if not day_averages:
                return "Pattern analysis inconclusive"
            
            # Find day with lowest average price
            best_day = min(day_averages.keys(), key=lambda k: day_averages[k])
            worst_day = max(day_averages.keys(), key=lambda k: day_averages[k])
            
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            
            best_day_name = day_names[best_day]
            worst_day_name = day_names[worst_day]
            
            avg_diff = ((day_averages[worst_day] - day_averages[best_day]) / day_averages[worst_day]) * 100
            
            if avg_diff > 2:
                return f"Prices typically lower on {best_day_name}s (avg {avg_diff:.1f}% cheaper than {worst_day_name}s)"
            else:
                return "No significant day-of-week pattern detected"
            
        except Exception as e:
            logger.error(f"Error analyzing best time to buy: {e}")
            return "Unable to analyze buying patterns"
