# 🛍️ Multi-Platform E-Commerce Price Tracker

An intelligent web application that monitors and tracks product prices across multiple Indian e-commerce platforms in real-time. Get automated alerts, visualize price trends, and make informed purchase decisions with AI-powered insights.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**Supported Platforms:** Amazon India | Flipkart | Meesho | Snapdeal


---

## ✨ Key Features

### 🔍 Smart Price Tracking
- **Multi-Platform Support**: Monitor prices across Amazon, Flipkart, Meesho, and Snapdeal simultaneously
- **Historical Data**: Track and visualize price changes over time with interactive charts
- **Price Comparison**: Compare prices across all platforms at a glance
- **Automated Scraping**: Background scheduler updates prices automatically at configurable intervals

### 🤖 AI-Powered Insights
- **Deal Score**: AI algorithm rates deals from 0-100 based on historical price patterns
- **Price Prediction**: Machine learning model predicts future price trends
- **Best Time to Buy**: Smart recommendations on when to purchase based on historical data
- **Price Analytics**: Comprehensive statistics including average, min, max, and volatility metrics

### 🔔 Smart Alerts
- **Email Notifications**: Get instant alerts via Gmail when prices drop
- **Telegram Integration**: Receive notifications directly on Telegram
- **Custom Thresholds**: Set your desired price targets for each product
- **Price Drop Alerts**: Automatic notifications when products hit 30-day low prices

### 📊 Beautiful Dashboard
- **Modern UI**: Clean, responsive Streamlit interface
- **Interactive Charts**: Plotly-powered visualizations for price trends
- **Real-time Updates**: Live price tracking and instant updates
- **Data Export**: Download your tracking data in JSON/CSV format


---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Google Chrome browser (for Selenium web scraping)
- Gmail account (optional - for email alerts)
- Telegram bot (optional - for Telegram alerts)

### Installation

1. **Clone or download this repository**

2. **Create and activate virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Access the dashboard**
   
   Open your browser and navigate to: `http://localhost:8501`

### Configuration (Optional)

For email and Telegram notifications, create a `.env` file:

```env
# Email Configuration (Gmail)
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password

# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Scraping Settings
REQUEST_TIMEOUT=30
SCRAPE_INTERVAL=6
```


---

## 📖 How to Use

### 1. Add a Product to Track

- Navigate to **"➕ Add Product"** page
- Paste the product URL from any supported platform
- (Optional) Set a price alert threshold
- Click **"Track This Product"**

### 2. View Your Dashboard

- Go to **"📊 Dashboard"** to see all tracked products
- View current prices across all platforms
- See the best available price highlighted
- Check AI-generated deal scores

### 3. Analyze Price History

- Navigate to **"📈 Price History"**
- Select a product and time range
- View interactive price trend charts
- Get AI predictions and buy recommendations

### 4. Configure Alerts & Settings

- Go to **"⚙️ Settings"**
- Configure email/Telegram notifications
- Set automatic price check intervals
- Export your tracking data

---

## 🏗️ Project Structure

```
Project_2/
│
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration management
├── scheduler.py                # Background price checker
├── requirements.txt            # Python dependencies
├── test_installation.py        # Installation validator
│
├── scrapers/                   # Web scraping modules
│   ├── base_scraper.py        # Base scraper class with retry logic
│   ├── amazon_scraper.py      # Amazon India scraper
│   ├── flipkart_scraper.py    # Flipkart scraper
│   ├── meesho_scraper.py      # Meesho scraper
│   ├── snapdeal_scraper.py    # Snapdeal scraper
│   └── utils.py               # Scraping utilities
│
├── database/                   # Database layer
│   ├── models.py              # SQLAlchemy ORM models
│   └── db_manager.py          # Database operations
│
├── notifications/              # Alert system
│   ├── email_notifier.py      # Email alerts via Gmail
│   └── telegram_notifier.py   # Telegram bot integration
│
├── analytics/                  # AI & Analytics
│   ├── deal_scorer.py         # Deal scoring algorithm
│   ├── price_predictor.py     # ML price prediction
│   └── visualizations.py      # Chart generation
│
├── utils/                      # Utility modules
│   └── product_matcher.py     # Product matching algorithms
│
├── data/                       # Database storage (auto-created)
└── logs/                       # Application logs (auto-created)
```


---

## ⚙️ Technology Stack

- **Frontend**: Streamlit (Web UI)
- **Backend**: Python 3.9+
- **Web Scraping**: Selenium, BeautifulSoup4, Requests
- **Database**: SQLite with SQLAlchemy ORM
- **Visualization**: Plotly
- **ML/Analytics**: Scikit-learn, Pandas, NumPy
- **Scheduling**: APScheduler
- **Notifications**: SMTP (Gmail), python-telegram-bot

---

## 🔧 Advanced Configuration

### Email Alerts (Gmail)

1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to: Google Account → Security → 2-Step Verification → App passwords
   - Select "Mail" and generate password
3. Add credentials to `.env` file

### Telegram Alerts

1. Create a bot:
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Send `/newbot` and follow instructions
   - Copy the bot token
2. Get your Chat ID:
   - Message [@userinfobot](https://t.me/userinfobot)
   - Copy your chat ID
3. Add credentials to `.env` file

---

## 🎯 AI Deal Scoring Algorithm

The application uses an intelligent algorithm to rate deals from 0-100:

**Score Breakdown:**
- **40%**: Discount from 30-day average price
- **30%**: Discount from 30-day highest price
- **20%**: Proximity to 30-day lowest price
- **10%**: Price trend direction (falling prices get bonus)

**Deal Ratings:**
- 🔥 **Great Deal** (80-100): Excellent price, buy now!
- ✅ **Good Deal** (60-79): Good price worth considering
- ⚠️ **Fair Price** (40-59): Average price, monitor for better deals
- ❌ **Poor Deal** (0-39): Not recommended, wait for price drop

---

## � Troubleshooting

### Common Issues & Solutions

**Chrome driver not found**
```bash
pip install webdriver-manager --upgrade
```

**Scraping fails / Timeout errors**
- Check your internet connection
- Some platforms may block automated access temporarily
- Try again after a few minutes

**Email alerts not working**
- Ensure you're using Gmail App Password (not regular password)
- Verify 2FA is enabled on your Gmail account
- Check `.env` file configuration

**Database errors**
- Delete `data/price_tracker.db` and restart the app
- Database will be recreated automatically

**Missing packages**
```bash
pip install -r requirements.txt --upgrade
```

---

## � Features Overview

| Feature | Description |
|---------|-------------|
| **Multi-Platform Tracking** | Track products across 4 major Indian e-commerce platforms |
| **Price History** | Complete historical price data with timestamps |
| **AI Deal Scoring** | Intelligent 0-100 scoring system for deals |
| **Price Prediction** | ML-based price trend forecasting |
| **Email Alerts** | Automated Gmail notifications for price drops |
| **Telegram Alerts** | Instant Telegram notifications |
| **Interactive Charts** | Beautiful Plotly visualizations |
| **Background Scheduler** | Automatic price updates at set intervals |
| **Data Export** | Export tracking data to JSON/CSV |
| **Product Comparison** | Side-by-side price comparison |

---

## 🛡️ Best Practices

- **Scraping Ethics**: The application includes delays between requests to respect website resources
- **Data Privacy**: All data is stored locally in SQLite database
- **Security**: Never share your `.env` file or commit it to version control
- **Rate Limiting**: Default 6-hour interval between automatic scrapes is recommended

---

## 📝 Version History

**Version 1.0.0** (Current)
- Multi-platform price tracking
- AI-powered deal scoring
- Email and Telegram notifications
- Interactive dashboard
- Price prediction with ML
- Background scheduler

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💻 Developer

**Zaalima Internship Project**  
January 2026

---

## 🙏 Acknowledgments

- **Streamlit** - For the amazing web framework
- **Selenium & BeautifulSoup** - For web scraping capabilities
- **Plotly** - For interactive visualizations
- **SQLAlchemy** - For database ORM
- **Scikit-learn** - For ML price predictions

---

## 📞 Support

For questions or issues:
- Check the troubleshooting section above
- Review application logs in `logs/price_tracker.log`
- Test installation with `python test_installation.py`

---

**Happy Price Tracking! 🎉**

*Made with ❤️ using Python & Streamlit*
