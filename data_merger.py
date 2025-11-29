"""
Helper function to merge stock data with scraped financial data
"""
from typing import Dict, Any
import random
from data_processor import generate_sparkline


def process_stock_data_with_real(stock: Dict[str, Any], financial_data: Dict) -> Dict[str, Any]:
    """
    Process stock data with REAL scraped financial information ONLY
    NO MOCK DATA - unavailable metrics show as None
    
    Args:
        stock: Raw stock dictionary from SSE API
        financial_data: Scraped financial data from batch scraper
        
    Returns:
        Processed stock dictionary with ONLY real data
    """
    ticker = stock.get('SECURITY_CODE_A', '')
    company_name_cn = stock.get('COMPANY_ABBR', '')
    company_name_en = stock.get('ENGLISH_ABBR', '')
    listing_date = stock.get('LISTING_DATE', '')
    
    # Use ONLY real data - NO FALLBACK to mock
    price = financial_data.get('price')
    pe_ratio = financial_data.get('pe_ratio')
    ps_ratio = financial_data.get('ps_ratio')
    pb_ratio = financial_data.get('pb_ratio')
    market_cap = financial_data.get('market_cap')
    revenue_fy = financial_data.get('revenue')
    net_income_fy = financial_data.get('net_income')
    nta = financial_data.get('total_assets')
    
    # Data source tracking
    has_real_data = financial_data.get('success', False)
    
    # Generate 5-year trend data (currently unavailable - would need historical scraping)
    # For now, set to empty lists
    revenue_trend = []
    net_income_trend = []
    revenue_sparkline = "—"  # Em dash for no data
    net_income_sparkline = "—"
    
    # If we have current year data, create a single-point trend
    if revenue_fy is not None:
        revenue_trend = [revenue_fy]
        revenue_sparkline = "▇"
    if net_income_fy is not None:
        net_income_trend = [net_income_fy]
        net_income_sparkline = "▇"
    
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
        "data_source": "real",
        "has_real_data": has_real_data,
        "is_mock_data": False  # NEVER mock data
    }
