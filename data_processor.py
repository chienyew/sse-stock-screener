"""
Data processor - Transforms raw SSE API data and generates visualizations
"""
import random
from typing import List, Dict, Any
from config import SPARKLINE_CHARS


def generate_sparkline(values: List[float]) -> str:
    """
    Generate Unicode sparkline from list of values
    
    Args:
        values: List of numeric values (oldest to newest)
        
    Returns:
        Unicode sparkline string
    """
    if not values or len(values) == 0:
        return "—"
    
    # Handle all same values
    if min(values) == max(values):
        return SPARKLINE_CHARS[4] * len(values)
    
    # Normalize to 0-7 range
    min_val = min(values)
    max_val = max(values)
    range_val = max_val - min_val
    
    normalized = [(v - min_val) / range_val for v in values]
    indices = [int(n * (len(SPARKLINE_CHARS) - 1)) for n in normalized]
    
    return ''.join([SPARKLINE_CHARS[i] for i in indices])


def process_stock_data(stock: Dict[str, Any], use_real_data: bool = True) -> Dict[str, Any]:
    """
    Process raw stock data from SSE API
    
    Args:
        stock: Raw stock dictionary from API
        use_real_data: If True, attempt to scrape real financial data
        
    Returns:
        Processed stock dictionary with cleaned data
    """
    ticker = stock.get('SECURITY_CODE_A', '')
    company_name_cn = stock.get('COMPANY_ABBR', '')
    company_name_en = stock.get('ENGLISH_ABBR', '')
    listing_date = stock.get('LISTING_DATE', '')
    
    # Initialize with defaults
    price = None
    pe_ratio = None
    ps_ratio = None
    pb_ratio = None
    market_cap = None
    nta = None
    revenue_fy = None
    net_income_fy = None
    data_source = 'mock'
    
    # Try to get real financial data
    if use_real_data:
        try:
            from financial_scraper import SSEFinancialScraper
            scraper = SSEFinancialScraper()
            real_data = scraper.get_comprehensive_data(ticker)
            
            if real_data and real_data.get('success'):
                # Use real data where available
                price = real_data.get('price')
                pe_ratio = real_data.get('pe_ratio')
                ps_ratio = real_data.get('ps_ratio')
                pb_ratio = real_data.get('pb_ratio')
                market_cap = real_data.get('market_cap')
                revenue_fy = real_data.get('revenue')
                net_income_fy = real_data.get('net_income')
                nta = real_data.get('total_assets')
                data_source = 'real'
        except Exception as e:
            # Fall back to mock data if scraping fails
            pass
    
    # Fill in missing values with mock data (for demonstration)
    if not use_real_data:
        if price is None:
            price = round(random.uniform(5, 200), 2)
        if pe_ratio is None:
            pe_ratio = round(random.uniform(5, 50), 2)
        if ps_ratio is None:
            ps_ratio = round(random.uniform(0.5, 15), 2)
        if pb_ratio is None:
            pb_ratio = round(random.uniform(0.3, 10), 2)
        if market_cap is None:
            market_cap = round(random.uniform(10, 5000), 2)
        if nta is None:
            nta = round(random.uniform(5, 1000), 2)
        if revenue_fy is None:
            revenue_fy = round(random.uniform(10, 2000), 2)
        if net_income_fy is None:
            net_income_fy = round(random.uniform(-50, 500), 2)
    
    # Generate 5-year trend data (currently mock - would need historical data scraping)
    if not use_real_data:
        revenue_trend = [round(revenue_fy * random.uniform(0.7, 0.95), 2) for _ in range(4)]
        revenue_trend.append(revenue_fy)
        
        net_income_trend = [round(net_income_fy * random.uniform(0.6, 0.9), 2) for _ in range(4)]
        net_income_trend.append(net_income_fy)
        
        # Generate sparklines
        revenue_sparkline = generate_sparkline(revenue_trend)
        net_income_sparkline = generate_sparkline(net_income_trend)
    else:
        revenue_trend = []
        net_income_trend = []
        revenue_sparkline = "—"
        net_income_sparkline = "—"
    
    # SSE report link
    # Financial report link - SSE company page
    report_link = f"http://www.sse.com.cn/assortment/stock/list/info/company/index.shtml?COMPANY_CODE={ticker}"
    
    return {
        "ticker": ticker,
        "company_name_cn": company_name_cn,
        "company_name_en": company_name_en,
        "listing_date": listing_date,
        "price": price,
        "pe_ratio": pe_ratio,
        "ps_ratio": ps_ratio,
        "pb_ratio": pb_ratio,
        "market_cap": market_cap,
        "nta": nta,
        "revenue_fy": revenue_fy,
        "net_income_fy": net_income_fy,
        "revenue_trend": revenue_trend,
        "net_income_trend": net_income_trend,
        "revenue_sparkline": revenue_sparkline,
        "net_income_sparkline": net_income_sparkline,
        "report_link": report_link,
        "data_source": data_source,
        "is_mock_data": (data_source == 'mock')
    }


def filter_stocks(stocks: List[Dict], filters: Dict) -> List[Dict]:
    """
    Filter stocks based on criteria
    
    Args:
        stocks: List of processed stock dictionaries
        filters: Dictionary of filter criteria
        
    Returns:
        Filtered list of stocks
    """
    filtered = []
    
    for stock in stocks:
        # Filter by P/E Ratio
        pe_min, pe_max = filters.get('pe_range', (0, 100))
        pe = stock.get('pe_ratio')
        if pe is not None:
            if not (pe_min <= pe <= pe_max):
                continue
        
        # Filter by P/S Ratio
        ps_min, ps_max = filters.get('ps_range', (0, 20))
        ps = stock.get('ps_ratio')
        if ps is not None:
            if not (ps_min <= ps <= ps_max):
                continue

        # Filter by P/B Ratio
        pb_min, pb_max = filters.get('pb_range', (0, 20))
        pb = stock.get('pb_ratio')
        if pb is not None:
            if not (pb_min <= pb <= pb_max):
                continue
                
        # Filter by Net Income
        min_income = filters.get('min_income', 0)
        income = stock.get('net_income_fy')
        if income is not None:
            if income < min_income:
                continue
        
        filtered.append(stock)
    
    return filtered


if __name__ == "__main__":
    # Test data processing
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
    
    print("\n" + "="*60)
    print("Testing Data Processor")
    print("="*60)
    
    # Test sparkline generation
    print("\n[1] Testing sparkline generation...")
    test_values = [10, 15, 12, 20, 25, 22, 30]
    sparkline = generate_sparkline(test_values)
    print(f"Values: {test_values}")
    print(f"Sparkline: {sparkline}")
    
    # Test stock processing
    print("\n[2] Testing stock data processing...")
    sample_stock = {
        'SECURITY_CODE_A': '600519',
        'COMPANY_ABBR': '贵州茅台',
        'ENGLISH_ABBR': 'Kweichow Moutai',
        'LISTING_DATE': '2001-08-27'
    }
    
    processed = process_stock_data(sample_stock)
    print(f"Ticker: {processed['ticker']}")
    print(f"Company: {processed['company_name_cn']} ({processed['company_name_en']})")
    print(f"Price: ¥{processed['price']}")
    print(f"P/E: {processed['pe_ratio']}")
    print(f"P/S: {processed['ps_ratio']}")
    print(f"Revenue Trend (5Y): {processed['revenue_sparkline']}")
    print(f"Net Income Trend (5Y): {processed['net_income_sparkline']}")
    
    print("\n" + "="*60)
    print("Testing complete")
    print("="*60)
