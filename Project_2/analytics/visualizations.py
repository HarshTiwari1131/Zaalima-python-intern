"""
Visualization functions for price history charts
"""
import logging
from typing import Dict
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd

from database.db_manager import db

logger = logging.getLogger(__name__)


class PriceVisualizer:
    """Create interactive price charts using Plotly"""
    
    @staticmethod
    def create_price_history_chart(product_id: int, days: int = 30):
        """
        Create multi-platform price comparison chart
        
        Returns:
            Plotly figure object
        """
        try:
            # Get price history for all platforms
            history = db.get_price_history(product_id, days=days)
            
            if not history:
                # Return empty figure
                fig = go.Figure()
                fig.add_annotation(
                    text="No price history data available",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=16)
                )
                return fig
            
            # Convert to DataFrame
            data = []
            for entry in history:
                data.append({
                    'timestamp': entry.timestamp,
                    'platform': entry.platform.upper(),
                    'price': entry.price
                })
            
            df = pd.DataFrame(data)
            
            # Create line chart with one line per platform
            fig = px.line(
                df, 
                x='timestamp', 
                y='price',
                color='platform',
                title=f'Price History - Last {days} Days',
                labels={'timestamp': 'Date', 'price': 'Price (₹)', 'platform': 'Platform'},
                markers=True
            )
            
            # Customize layout
            fig.update_layout(
                hovermode='x unified',
                xaxis_title='Date',
                yaxis_title='Price (₹)',
                legend_title='Platform',
                height=500,
                template='plotly_white'
            )
            
            # Format hover data
            fig.update_traces(
                hovertemplate='<b>%{fullData.name}</b><br>Price: ₹%{y:,.2f}<br>Date: %{x}<extra></extra>'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating price history chart: {e}")
            return go.Figure()
    
    @staticmethod
    def create_price_comparison_bar(price_data: Dict[str, Dict]):
        """
        Create bar chart comparing current prices across platforms
        
        Args:
            price_data: Dictionary with platform as key and price info as value
        """
        try:
            if not price_data:
                fig = go.Figure()
                fig.add_annotation(
                    text="No price data available",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=16)
                )
                return fig
            
            platforms = []
            prices = []
            colors = []
            availability = []
            
            min_price = min(data['price'] for data in price_data.values())
            
            for platform, data in price_data.items():
                platforms.append(platform.upper())
                prices.append(data['price'])
                availability.append(data.get('availability', True))
                
                # Highlight lowest price in green
                if data['price'] == min_price:
                    colors.append('#4CAF50')  # Green for best deal
                else:
                    colors.append('#2196F3')  # Blue for others
            
            fig = go.Figure(data=[
                go.Bar(
                    x=platforms,
                    y=prices,
                    marker_color=colors,
                    text=[f'₹{p:,.2f}' for p in prices],
                    textposition='outside',
                    hovertemplate='<b>%{x}</b><br>Price: ₹%{y:,.2f}<extra></extra>'
                )
            ])
            
            fig.update_layout(
                title='Current Price Comparison',
                xaxis_title='Platform',
                yaxis_title='Price (₹)',
                height=400,
                template='plotly_white',
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating price comparison bar: {e}")
            return go.Figure()
    
    @staticmethod
    def create_deal_score_gauge(score: float, rating: str):
        """Create a gauge chart for deal score"""
        try:
            # Determine color based on score
            if score >= 80:
                color = "green"
            elif score >= 60:
                color = "lightgreen"
            elif score >= 40:
                color = "orange"
            else:
                color = "red"
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                title={'text': f"Deal Score<br><sub>{rating}</sub>"},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': color},
                    'steps': [
                        {'range': [0, 40], 'color': "rgba(255,0,0,0.2)"},
                        {'range': [40, 60], 'color': "rgba(255,165,0,0.2)"},
                        {'range': [60, 80], 'color': "rgba(144,238,144,0.2)"},
                        {'range': [80, 100], 'color': "rgba(0,128,0,0.2)"}
                    ],
                    'threshold': {
                        'line': {'color': "black", 'width': 4},
                        'thickness': 0.75,
                        'value': score
                    }
                }
            ))
            
            fig.update_layout(
                height=300,
                margin=dict(l=20, r=20, t=60, b=20)
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating deal score gauge: {e}")
            return go.Figure()
