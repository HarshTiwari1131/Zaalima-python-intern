"""
Multi-Platform E-Commerce Price Tracker - Main Streamlit Application
"""
import streamlit as st
import logging
from datetime import datetime
import time
import json
from pathlib import Path

# Ensure directories exist before logging
Path('logs').mkdir(exist_ok=True)
Path('data').mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
    handlers=[
        logging.FileHandler('logs/price_tracker.log'),
        logging.StreamHandler()
    ]
)

# Import modules
from database.db_manager import db
from scrapers import get_scraper
from analytics.deal_scorer import DealScorer, PriceAnalytics
from analytics.price_predictor import PricePredictor
from analytics.visualizations import PriceVisualizer
from notifications.email_notifier import EmailNotifier
from notifications.telegram_notifier import TelegramNotifier
from scheduler import scheduler
import config

# Import product matcher
import sys
sys.path.insert(0, str(Path(__file__).parent))
from utils.product_matcher import find_matching_product, calculate_similarity

# Page configuration
st.set_page_config(
    page_title="Price Tracker Pro",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #4CAF50;
        text-align: center;
        margin-bottom: 2rem;
    }
    .product-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
        background-color: #f9f9f9;
    }
    .price-tag {
        font-size: 1.5rem;
        font-weight: bold;
        color: #4CAF50;
    }
    .best-deal {
        background-color: #e8f5e9;
        border: 2px solid #4CAF50;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point"""
    
    # Sidebar navigation
    st.sidebar.image("https://img.icons8.com/clouds/200/000000/shopping-cart.png", width=150)
    st.sidebar.title("🛍️ Price Tracker Pro")
    
    page = st.sidebar.radio(
        "Navigate",
        ["🏠 Home", "➕ Add Product", "📊 Dashboard", "📈 Price History", "⚙️ Settings"]
    )
    
    # Display selected page
    if page == "🏠 Home":
        show_home_page()
    elif page == "➕ Add Product":
        show_add_product_page()
    elif page == "📊 Dashboard":
        show_dashboard_page()
    elif page == "📈 Price History":
        show_price_history_page()
    elif page == "⚙️ Settings":
        show_settings_page()
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Made with ❤️ using Streamlit**")
    st.sidebar.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")


def show_home_page():
    """Home page with quick stats and overview"""
    st.markdown("<h1 class='main-header'>🛍️ Welcome to Price Tracker Pro</h1>", unsafe_allow_html=True)
    
    st.markdown("""
    ### Track prices across multiple e-commerce platforms and never miss a deal!
    
    **Supported Platforms:**
    - 🛒 Amazon India
    - 🛍️ Flipkart
    - 📦 Meesho
    - 🏪 Snapdeal
    """)
    
    # Quick stats
    st.subheader("📊 Quick Stats")
    
    products = db.get_all_products(status='active')
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Products Tracked", len(products))
    
    with col2:
        total_checks = sum(len(db.get_price_history(p['id'])) for p in products)
        st.metric("Total Price Checks", total_checks)
    
    with col3:
        # Count products with price below threshold
        deals = 0
        for product in products:
            if product.get('user_threshold_price'):
                latest = db.get_latest_prices(product['id'])
                if latest:
                    min_price = min(data['price'] for data in latest.values() if data.get('price'))
                    if min_price <= product['user_threshold_price']:
                        deals += 1
        st.metric("Active Deals", deals)
    
    with col4:
        settings = db.get_or_create_settings()
        st.metric("Check Interval", f"{settings['scrape_interval_hours']}h")
    
    # Recent activity
    st.subheader("📌 Recent Activity")
    
    if products:
        recent_products = products[:5]  # Show last 5
        
        for product in recent_products:
            latest_prices = db.get_latest_prices(product['id'])
            
            if latest_prices:
                min_price = min(data['price'] for data in latest_prices.values() if data.get('price'))
                best_platform = min(latest_prices.keys(), key=lambda k: latest_prices[k]['price'])
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**{product['product_name'][:80]}**")
                    st.caption(f"Added: {product['date_added'].strftime('%Y-%m-%d')}")
                
                with col2:
                    st.write(f"💰 ₹{min_price:,.2f}")
                    st.caption(f"on {best_platform.upper()}")
    else:
        st.info("No products tracked yet. Add your first product to get started!")
    
    # Call to action
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Add New Product", use_container_width=True):
            st.switch_page("pages/add_product.py")
    
    with col2:
        if st.button("📊 View Dashboard", use_container_width=True):
            st.switch_page("pages/dashboard.py")
    
    with col3:
        if st.button("⚙️ Configure Settings", use_container_width=True):
            st.switch_page("pages/settings.py")


def show_add_product_page():
    """Page to add new products"""
    st.title("➕ Add Product to Track")
    
    # Create tabs for different methods
    tab1, tab2 = st.tabs(["🔗 Add by URL", "🔍 Search by Name"])
    
    with tab1:
        st.markdown("""
        Enter the product URL from any supported platform, and we'll track its price across all platforms where it's available.
        """)
        
        # Input form
        with st.form("add_product_form"):
            url = st.text_input(
                "Product URL",
                placeholder="https://www.amazon.in/product/...",
                help="Paste the product URL from Amazon, Flipkart, Meesho, or Snapdeal"
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                threshold_price = st.number_input(
                    "Alert Threshold Price (₹)",
                    min_value=0.0,
                    step=100.0,
                    help="Get notified when price drops below this value"
                )
            
            with col2:
                # Auto-detect platform
                if url:
                    detected_platform = config.detect_platform(url)
                    st.info(f"Detected Platform: **{detected_platform.upper()}**")
            
            submit = st.form_submit_button("🔍 Track This Product", use_container_width=True)
        
        if submit:
            if not url:
                st.error("Please enter a product URL")
            else:
                with st.spinner("Fetching product details..."):
                    try:
                        # Scrape product
                        scraper = get_scraper(url)
                        product_info = scraper.scrape()
                        
                        if not product_info:
                            st.error("Failed to fetch product details. Please check the URL and try again.")
                        else:
                            # Display scraped info
                            st.success("✅ Product found!")
                            
                            col1, col2 = st.columns([1, 2])
                            
                            with col1:
                                if product_info.get('image_url'):
                                    st.image(product_info['image_url'], width=200)
                            
                            with col2:
                                st.subheader(product_info['name'])
                                price = product_info.get('price')
                                if price and price > 0:
                                    st.write(f"**Price:** ₹{price:,.2f}")
                                else:
                                    st.write(f"**Price:** Not available")
                                st.write(f"**Platform:** {product_info['platform'].upper()}")
                                st.write(f"**Available:** {'✅ Yes' if product_info.get('availability', False) else '❌ No'}")
                                if product_info.get('rating'):
                                    st.write(f"**Rating:** ⭐ {product_info['rating']}/5")
                            
                            # First, create the product in database
                            product = db.add_product(
                                product_name=product_info['name'],
                                original_url=url,
                                platform=product_info['platform'],
                                threshold_price=threshold_price if threshold_price > 0 else None,
                                image_url=product_info.get('image_url')
                            )
                            
                            # Check if similar product already exists (excluding the one just created)
                            existing_products = db.get_all_products(status='active')
                            existing_products = [p for p in existing_products if p['id'] != product['id']]
                            matching_product = find_matching_product(product_info['name'], existing_products, threshold=0.75)
                            
                            if matching_product:
                                # Found a similar existing product - merge them
                                matched_prod = matching_product['product']
                                similarity = matching_product['similarity']
                                
                                st.info(f"🔍 Found similar product already being tracked (Match: {similarity*100:.0f}%)")
                                st.write(f"**Existing**: {matched_prod['product_name'][:60]}...")
                                st.write(f"**New**: {product_info['name'][:60]}...")
                                
                                # Add price to the existing product
                                if product_info.get('price') and product_info['price'] > 0:
                                    db.add_price_entry(
                                        product_id=matched_prod['id'],
                                        platform=product_info['platform'],
                                        price=product_info['price'],
                                        availability=product_info.get('availability', True),
                                        rating=product_info.get('rating'),
                                        product_url=url
                                    )
                                    st.success(f"✅ Added {product_info['platform'].upper()} price to existing product!")
                                
                                # Delete the newly created duplicate
                                db.delete_product(product['id'])
                                
                                # Use the matched product for display
                                product = matched_prod
                            else:
                                # New unique product - save initial price
                                if product_info.get('price') and product_info['price'] > 0:
                                    db.add_price_entry(
                                        product_id=product['id'],
                                        platform=product_info['platform'],
                                        price=product_info['price'],
                                        availability=product_info.get('availability', True),
                                        rating=product_info.get('rating'),
                                        product_url=url
                                    )
                                    st.success(f"✅ Product added successfully! ID: {product['id']}")
                                else:
                                    st.warning("⚠️ Price not available on this platform. Product added but no price recorded.")
                                    st.success(f"✅ Product added successfully! ID: {product['id']}")
                            
                            # Cross-Platform Price Comparison
                            st.markdown("---")
                            st.subheader("💰 Cross-Platform Price Comparison")
                            
                            # Get all available prices for this product
                            all_prices = db.get_latest_prices(product['id'])
                            
                            col1, col2 = st.columns([1, 2])
                            
                            with col1:
                                if product_info.get('image_url'):
                                    st.image(product_info['image_url'], width=250)
                            
                            with col2:
                                st.write(f"**{product_info['name'][:80]}...**" if len(product_info['name']) > 80 else f"**{product_info['name']}**")
                                st.write("")
                                
                                # Show prices from all available platforms
                                if all_prices:
                                    # Sort by price
                                    sorted_prices = sorted(all_prices.items(), key=lambda x: x[1].get('price', float('inf')))
                                    best_platform = sorted_prices[0][0]
                                    
                                    for platform, data in sorted_prices:
                                        price = data.get('price')
                                        if price and price > 0:
                                            if platform == best_platform:
                                                st.success(f"🏆 **{platform.upper()}**: ₹{price:,.2f} (Best Price!)")
                                            else:
                                                diff = price - sorted_prices[0][1]['price']
                                                st.write(f"**{platform.upper()}**: ₹{price:,.2f} (+₹{diff:,.2f})")
                                        else:
                                            st.write(f"**{platform.upper()}**: Price not available")
                                else:
                                    # Only the added platform
                                    if product_info['price'] and product_info['price'] > 0:
                                        st.success(f"✅ **{product_info['platform'].upper()}**: ₹{product_info['price']:,.2f}")
                                    else:
                                        st.info(f"✅ **{product_info['platform'].upper()}**: Price not available")
                                
                                # Show search links for platforms not added
                                other_platforms = [p for p in ['amazon', 'flipkart', 'meesho', 'snapdeal'] 
                                                 if p not in (all_prices.keys() if all_prices else [])]
                                
                                if other_platforms:
                                    st.write("")
                                    st.write("**🔍 Find on other platforms:**")
                                    product_search_name = product_info['name'].replace(' ', '+')
                                    
                                    for platform in other_platforms:
                                        if platform == "amazon":
                                            search_url = f"https://www.amazon.in/s?k={product_search_name}"
                                            icon = "🛒"
                                        elif platform == "flipkart":
                                            search_url = f"https://www.flipkart.com/search?q={product_search_name}"
                                            icon = "🛍️"
                                        elif platform == "meesho":
                                            search_url = f"https://www.meesho.com/search?q={product_search_name.replace('+', '%20')}"
                                            icon = "🏪"
                                        elif platform == "snapdeal":
                                            search_url = f"https://www.snapdeal.com/search?keyword={product_search_name}"
                                            icon = "🏬"
                                        
                                        st.markdown(f"{icon} [{platform.title()}]({search_url})")
                            
                            st.info("💡 **Tip**: To track prices from other platforms, copy the product URL and add it using 'Add Product' again!")
                            st.balloons()
                            
                            if st.button("✅ Done - Go to Dashboard"):
                                st.rerun()
                            
                    except ValueError as e:
                        st.error(f"Error: {e}")
                    except Exception as e:
                        st.error(f"An error occurred: {e}")
                        logging.error(f"Error adding product: {e}")
    
    with tab2:
        st.markdown("""
        Search for products by name to find them across multiple platforms.
        """)
        
        search_term = st.text_input(
            "🔍 Product Name",
            placeholder="e.g., iPhone 15, Samsung TV, boAt headphones...",
            help="Enter the product name you want to search for"
        )
        
        platforms_to_search = st.multiselect(
            "Select platforms to search",
            ["amazon", "flipkart", "meesho", "snapdeal"],
            default=["amazon", "flipkart"],
            help="Choose which platforms to search on"
        )
        
        if st.button("🔍 Search Platforms", use_container_width=True):
            if not search_term:
                st.error("Please enter a product name")
            elif not platforms_to_search:
                st.error("Please select at least one platform")
            else:
                st.info("💡 **Quick Guide**: Click the search links below, find your product, copy its URL, and paste it in the 'Add by URL' tab above!")
                st.markdown("---")
                
                for platform in platforms_to_search:
                    # Create platform-specific search URLs
                    if platform == "amazon":
                        search_url = f"https://www.amazon.in/s?k={search_term.replace(' ', '+')}"
                        icon = "🛒"
                    elif platform == "flipkart":
                        search_url = f"https://www.flipkart.com/search?q={search_term.replace(' ', '+')}"
                        icon = "🛍️"
                    elif platform == "meesho":
                        search_url = f"https://www.meesho.com/search?q={search_term.replace(' ', '%20')}"
                        icon = "🏪"
                    elif platform == "snapdeal":
                        search_url = f"https://www.snapdeal.com/search?keyword={search_term.replace(' ', '+')}"
                        icon = "🏬"
                    
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"### {icon} {platform.title()}")
                    with col2:
                        st.link_button("Search →", search_url, use_container_width=True)
                
                st.markdown("---")
                st.info("🚀 **Coming Soon**: Direct product scraping from search results with automatic cross-platform price comparison!")


def show_dashboard_page():
    """Dashboard showing all tracked products"""
    st.title("📊 Price Comparison Dashboard")
    
    # Get all products
    products = db.get_all_products(status='active')
    
    if not products:
        st.info("No products tracked yet. Add your first product to get started!")
        if st.button("➕ Add Product"):
            show_add_product_page()
        return
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_platform = st.selectbox(
            "Filter by Platform",
            ["All"] + list(config.PLATFORM_PATTERNS.keys())
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Name", "Date Added", "Lowest Price", "Deal Score"]
        )
    
    with col3:
        if st.button("🔄 Refresh All Prices"):
            with st.spinner("Checking prices..."):
                scheduler.run_manual_check()
                st.success("Prices updated!")
                st.rerun()
    
    st.markdown("---")
    
    # Display products in grid
    cols_per_row = 2
    
    for idx, product in enumerate(products):
        if idx % cols_per_row == 0:
            cols = st.columns(cols_per_row)
        
        with cols[idx % cols_per_row]:
            display_product_card(product)


def display_product_card(product):
    """Display a single product card"""
    latest_prices = db.get_latest_prices(product['id'])
    
    if not latest_prices:
        st.warning(f"No price data for {product['product_name']}")
        return
    
    # Find best deal
    min_price = min(data['price'] for data in latest_prices.values() if data.get('price'))
    best_platform = min(latest_prices.keys(), key=lambda k: latest_prices[k]['price'])
    
    # Calculate deal score
    score, rating = DealScorer.calculate_deal_score(
        product['id'], best_platform, min_price
    )
    
    # Display card
    card_class = "product-card best-deal" if score >= 80 else "product-card"
    
    with st.container():
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if product.get('image_url'):
                st.image(product['image_url'], width=200)
        
        with col2:
            product_name = product['product_name']
            st.subheader(product_name[:60] + "..." if len(product_name) > 60 else product_name)
            
            # Deal score
            st.metric("Deal Score", f"{score}/100", rating)
            
            # Price comparison across platforms
            st.write("**💰 Cross-Platform Prices:**")
            for platform, data in sorted(latest_prices.items(), key=lambda x: x[1]['price']):
                price = data['price']
                if platform == best_platform:
                    st.success(f"🏆 {platform.upper()}: **₹{price:,.2f}** (Best Deal)")
                else:
                    st.write(f"{platform.upper()}: ₹{price:,.2f}")
            
            # Actions
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                if st.button("📈 History", key=f"hist_{product['id']}"):
                    st.session_state['selected_product_id'] = product['id']
                    show_price_history_page()
            
            with col_b:
                if st.button("✏️ Edit", key=f"edit_{product['id']}"):
                    st.session_state['edit_product_id'] = product['id']
            
            with col_c:
                if st.button("🗑️ Delete", key=f"del_{product['id']}"):
                    db.delete_product(product['id'])
                    st.success("Product deleted")
                    st.rerun()
        
        st.markdown("---")


def show_price_history_page():
    """Show price history with charts"""
    st.title("📈 Price History & Analytics")
    
    products = db.get_all_products(status='active')
    
    if not products:
        st.info("No products tracked yet.")
        return
    
    # Product selector
    product_names = {p['id']: p['product_name'] for p in products}
    selected_product_id = st.selectbox(
        "Select Product",
        options=list(product_names.keys()),
        format_func=lambda x: product_names[x]
    )
    
    if selected_product_id:
        product = db.get_product_by_id(selected_product_id)
        
        # Date range selector
        col1, col2 = st.columns([1, 3])
        
        with col1:
            days = st.select_slider(
                "Time Range",
                options=[7, 14, 30, 60, 90],
                value=30,
                format_func=lambda x: f"{x} days"
            )
        
        # Price history chart
        st.subheader("📊 Price Trends")
        fig = PriceVisualizer.create_price_history_chart(selected_product_id, days=days)
        st.plotly_chart(fig, use_container_width=True)
        
        # Current price comparison
        st.subheader("💰 Current Price Comparison")
        latest_prices = db.get_latest_prices(selected_product_id)
        
        if latest_prices:
            fig_bar = PriceVisualizer.create_price_comparison_bar(latest_prices)
            st.plotly_chart(fig_bar, use_container_width=True)
            
            # Best platform suggestion
            best_platform, best_price, savings = DealScorer.get_best_platform(latest_prices)
            
            if best_platform:
                st.success(f"🏆 **Best Deal:** Buy from **{best_platform.upper()}** at ₹{best_price:,.2f} (Save {savings:.1f}% vs average)")
        
        # Statistics
        st.subheader("📊 Statistics & Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Price Statistics (30 days):**")
            for platform in latest_prices.keys():
                stats = PriceAnalytics.get_price_statistics_summary(selected_product_id, platform)
                
                if stats:
                    st.write(f"**{platform.upper()}:**")
                    st.write(f"- Current: ₹{stats['current_price']:,.2f}")
                    st.write(f"- Average: ₹{stats['avg_price']:,.2f}")
                    st.write(f"- Lowest: ₹{stats['min_price']:,.2f}")
                    st.write(f"- Highest: ₹{stats['max_price']:,.2f}")
                    st.write(f"- Volatility: {stats['volatility']:.1f}%")
                    st.markdown("---")
        
        with col2:
            st.write("**AI Insights:**")
            
            # Price prediction
            prediction = PricePredictor.predict_price_trend(selected_product_id, product['original_platform'])
            
            if prediction:
                st.info(f"**Prediction:** {prediction['suggestion']}")
                st.write(f"Trend: {prediction.get('trend', 'Unknown').upper()}")
                if 'confidence' in prediction:
                    st.write(f"Confidence: {prediction['confidence'].upper()}")
            
            # Best time to buy
            best_time = PricePredictor.get_best_time_to_buy(selected_product_id, product['original_platform'])
            st.info(f"**Best Time:** {best_time}")
            
            # Deal score
            latest_price = latest_prices[product['original_platform']]['price']
            score, rating = DealScorer.calculate_deal_score(
                selected_product_id, product['original_platform'], latest_price
            )
            
            fig_gauge = PriceVisualizer.create_deal_score_gauge(score, rating)
            st.plotly_chart(fig_gauge, use_container_width=True)


def show_settings_page():
    """Settings and configuration page"""
    st.title("⚙️ Settings")
    
    settings = db.get_or_create_settings()
    
    tab1, tab2, tab3, tab4 = st.tabs(["📧 Email", "📱 Telegram", "⏰ Scheduling", "📥 Export"])
    
    with tab1:
        st.subheader("Email Notification Settings")
        
        with st.form("email_settings"):
            email = st.text_input("Your Email", value=settings.get('email') or "")
            email_enabled = st.checkbox("Enable Email Alerts", value=settings.get('email_enabled', False))
            
            st.caption("Configure SMTP settings in .env file")
            
            if st.form_submit_button("💾 Save Email Settings"):
                db.update_settings(email=email, email_enabled=email_enabled)
                st.success("Email settings saved!")
        
        # Test email
        if st.button("📧 Send Test Email"):
            if settings.get('email'):
                notifier = EmailNotifier()
                success = notifier.test_connection()
                if success:
                    st.success("Test email sent successfully!")
                else:
                    st.error("Failed to send test email. Check your SMTP settings.")
            else:
                st.warning("Please enter an email address first.")
    
    with tab2:
        st.subheader("Telegram Notification Settings")
        
        with st.form("telegram_settings"):
            telegram_enabled = st.checkbox("Enable Telegram Alerts", value=settings.get('telegram_enabled', False))
            
            st.caption("Configure Telegram bot token and chat ID in .env file")
            st.markdown("[How to create a Telegram bot](https://core.telegram.org/bots#6-botfather)")
            
            if st.form_submit_button("💾 Save Telegram Settings"):
                db.update_settings(telegram_enabled=telegram_enabled)
                st.success("Telegram settings saved!")
        
        # Test Telegram
        if st.button("📱 Send Test Message"):
            notifier = TelegramNotifier()
            success = notifier.test_connection()
            if success:
                st.success("Test message sent successfully!")
            else:
                st.error("Failed to send test message. Check your Telegram settings.")
    
    with tab3:
        st.subheader("Scraping Schedule Settings")
        
        with st.form("schedule_settings"):
            interval = st.slider(
                "Price Check Interval (hours)",
                min_value=1,
                max_value=24,
                value=settings.get('scrape_interval_hours', 6),
                step=1
            )
            
            threshold_pct = st.slider(
                "Default Threshold Percentage",
                min_value=5.0,
                max_value=50.0,
                value=settings.get('default_threshold_percentage', 10.0),
                step=5.0,
                help="Default discount percentage for alerts"
            )
            
            if st.form_submit_button("💾 Save Schedule Settings"):
                db.update_settings(
                    scrape_interval_hours=interval,
                    default_threshold_percentage=threshold_pct
                )
                # Restart scheduler with new interval
                scheduler.stop()
                scheduler.start(interval_hours=interval)
                st.success(f"Settings saved! Scheduler will check prices every {interval} hours.")
        
        # Manual check
        if st.button("🔄 Run Manual Price Check Now"):
            with st.spinner("Checking all prices..."):
                scheduler.run_manual_check()
                st.success("Price check completed!")
    
    with tab4:
        st.subheader("Export Data")
        
        st.write("Download your tracked products and price history")
        
        if st.button("📥 Export to JSON"):
            products = db.get_all_products(status='active')
            
            export_data = []
            for product in products:
                history = db.get_price_history(product.id, days=90)
                
                export_data.append({
                    'product_name': product.product_name,
                    'url': product.original_url,
                    'threshold': product.user_threshold_price,
                    'date_added': product.date_added.isoformat(),
                    'price_history': [
                        {
                            'platform': h.platform,
                            'price': h.price,
                            'timestamp': h.timestamp.isoformat()
                        } for h in history
                    ]
                })
            
            json_data = json.dumps(export_data, indent=2)
            
            st.download_button(
                label="💾 Download JSON",
                data=json_data,
                file_name=f"price_tracker_export_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )


if __name__ == "__main__":
    main()
