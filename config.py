"""
Configuration file for SSE Stock Screener
"""

# API Endpoints
SSE_BASE_URL = "http://query.sse.com.cn"
SSE_WEB_URL = "http://www.sse.com.cn"

# Stock list endpoint
STOCK_LIST_URL = f"{SSE_BASE_URL}/security/stock/getStockListData2.do"
MARKET_DATA_URL = f"{SSE_BASE_URL}/marketdata/tradedata/queryTradingByProdTypeData.do"

# Required headers to bypass anti-hotlinking
HEADERS = {
    "Referer": "http://www.sse.com.cn/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Host": "query.sse.com.cn"
}

# Request settings
REQUEST_TIMEOUT = 10
REQUEST_DELAY = 1.0  # Delay between requests (seconds) for rate limiting
MAX_RETRIES = 3

# Cache settings
CACHE_DB_PATH = "sse_data_cache.db"
CACHE_EXPIRY_DAYS = 7  # Cache expires after 7 days

# Pagination
DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100

# UI Settings
APP_TITLE = "上交所 A股筛选器"
APP_TITLE_EN = "SSE A-Share Stock Screener"
APP_ICON = "📊"

# Color scheme (Modern dark theme with teal/cyan accents)
COLORS = {
    "primary": "#00D9FF",      # Bright cyan
    "secondary": "#00A8CC",    # Teal
    "accent": "#FF6B9D",       # Pink accent
    "background": "#0A0E27",   # Dark navy
    "surface": "#1A1F3A",      # Lighter navy
    "text": "#E8E8E8",         # Light gray
    "text_secondary": "#9CA3AF", # Medium gray
    "positive": "#10B981",     # Green
    "negative": "#EF4444",     # Red
    "border": "#2D3748"        # Dark gray border
}

# Sparkline characters
SPARKLINE_CHARS = ['▁', '▂', '▃', '▄', '▅', '▆', '▇', '█']

# Financial metrics default ranges
DEFAULT_FILTERS = {
    "pe_min": -1000.0,    # Allow negative P/E for unprofitable companies
    "pe_max": 1000.0,     # Accommodate extreme valuations
    "ps_min": 0.0,
    "ps_max": 100.0,      # Increased from 20 to accommodate tech stocks
    "pb_min": 0.0,
    "pb_max": 50.0,       # Price-to-Book ratio range
    "min_net_income": 0.0  # in millions CNY
}
