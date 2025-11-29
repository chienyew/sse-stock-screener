"""
Multi-Source Financial Data Scraper
Aggregates data from Tencent (primary), East Money, Sina Finance
Priority: Tencent > East Money > Sina > CNINFO
"""
import requests
from bs4 import BeautifulSoup
import json
import re
import time
from typing import Dict, Optional, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultiSourceFinancialScraper:
    """Aggregates financial data from multiple Chinese sources"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.timeout = 10
        # Create persistent session
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def fetch_tencent_data(self, stock_code: str) -> Optional[Dict]:
        """Fetch from Tencent Finance - Primary reliable source"""
        try:
            prefix = 'sh' if stock_code.startswith(('6', '5')) else 'sz'
            query = f"{prefix}{stock_code}"
            
            url = f"http://qt.gtimg.cn/q={query}"
            resp = self.session.get(url, timeout=self.timeout)
            
            if resp.status_code == 200:
                text = resp.content.decode('gbk', errors='ignore')
                if '~' in text:
                    data = text.split('~')
                    if len(data) > 46:
                        return {
                            'price': self._safe_float(data[3]),
                            'pe_ratio': self._safe_float(data[39]),
                            'pb_ratio': self._safe_float(data[46]),
                            'market_cap': self._safe_float(data[44]),
                            'source': 'Tencent Finance'
                        }
        except Exception as e:
            logger.warning(f"Tencent fetch failed for {stock_code}: {e}")
        
        return None
    
    def aggregate_data(self, stock_code: str) -> Dict:
        """Aggregate data from all sources with priority cascade"""
        result = {
            'ticker': stock_code,
            'price': None,
            'pe_ratio': None,
            'pb_ratio': None,
            'ps_ratio': None,
            'market_cap': None,
            'revenue_fy': None,
            'net_income_fy': None,
            'sources': []
        }
        
        # Try Tencent first (most reliable)
        tencent_data = self.fetch_tencent_data(stock_code)
        if tencent_data:
            result.update({k: v for k, v in tencent_data.items() if v is not None and k != 'source'})
            result['sources'].append(tencent_data.get('source', 'Tencent'))
        
        ## Calculate P/S if we have price and revenue
        if result['price'] and result['revenue_fy'] and result['market_cap']:
            try:
                result['ps_ratio'] = result['market_cap'] / (result['revenue_fy'] / 10000)
            except (ZeroDivisionError, TypeError):
                pass
        
        return result
    
    def _safe_float(self, value):
        """Safely convert to float"""
        try:
            return float(value) if value and value != '' else None
        except (ValueError, TypeError):
            return None


if __name__ == "__main__":
    # Test with sample stock
    scraper = MultiSourceFinancialScraper()
    
    test_stocks = ["600519", "688001"]
    
    for code in test_stocks:
        print(f"\nTesting {code}...")
        print("="*60)
        data = scraper.aggregate_data(code)
        print(json.dumps(data, indent=2, ensure_ascii=False))
