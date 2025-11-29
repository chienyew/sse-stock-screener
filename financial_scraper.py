"""
Financial Data Scraper for SSE - Extracts real financial metrics
"""
import requests
import json
import time
import logging
from typing import Dict, Optional, List
from bs4 import BeautifulSoup
from config import HEADERS, REQUEST_TIMEOUT, REQUEST_DELAY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SSEFinancialScraper:
    """Scrapes financial data from SSE official sources"""
    
    def __init__(self):
        self.headers = HEADERS.copy()
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def _clean_jsonp(self, text: str) -> str:
        """Remove JSONP wrapper if present"""
        if "(" in text and text.strip().endswith(")"):
            start = text.find("(") + 1
            end = text.rfind(")")
            return text[start:end]
        return text
    
    def get_stock_snapshot(self, stock_code: str) -> Optional[Dict]:
        """
        Get current stock snapshot with price and basic metrics
        Uses SSE market data API
        
        Args:
            stock_code: Stock ticker code (e.g., "600519")
            
        Returns:
            Dictionary with current price, market cap, P/E, etc.
        """
        try:
            # Try the stock snapshot API
            url = "http://yunhq.sse.com.cn:32041/v1/sh1/snap/" + stock_code
            
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                
                if data and 'snap' in data:
                    snap = data['snap']
                    
                    # Extract data (field indices based on SSE API structure)
                    # This is a simplified version - actual SSE API has specific array positions
                    return {
                        'price': float(snap[0]) if snap and len(snap) > 0 else None,
                        'pe_ratio': float(snap[37]) if snap and len(snap) > 37 else None,
                        'pb_ratio': float(snap[38]) if snap and len(snap) > 38 else None,
                        'market_cap': float(snap[43]) if snap and len(snap) > 43 else None,
                    }
            
            time.sleep(REQUEST_DELAY)
            return None
            
        except Exception as e:
            logger.warning(f"Failed to get snapshot for {stock_code}: {e}")
            return None
    
    def get_financial_indicators(self, stock_code: str) -> Optional[Dict]:
        """
        Get financial indicators from SSE - trying multiple endpoints
        
        Args:
            stock_code: Stock ticker code
            
        Returns:
            Dictionary with financial metrics
        """
        # Try multiple SQL IDs for financial data
        sql_ids = [
            "COMMON_SSE_CP_GPJCTPZ_ZQZNBZB_L",  # Main indicators
            "COMMON_SSE_ZQPZ_CWYSZB_L",  # Financial summary
            "COMMON_SSE_GP_SJTJ_GPZBZB_L",  # Stock metrics
        ]
        
        for sql_id in sql_ids:
            try:
                url = "http://query.sse.com.cn/commonQuery.do"
                params = {
                    "sqlId": sql_id,
                    "COMPANY_CODE": stock_code,
                    "jsonCallBack": "jsonpCallback"
                }
                
                self.session.headers['Host'] = 'query.sse.com.cn'
                response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    text = self._clean_jsonp(response.text)
                    data = json.loads(text)
                    
                    if data.get('result') and isinstance(data['result'], list) and len(data['result']) > 0:
                        latest = data['result'][0]
                        
                        # Extract any available fields
                        result = {}
                        
                        # Try different field name variations
                        pe_fields = ['S_FA_PERATE', 'PE_RATIO', 'PE', 'PETTM']
                        pb_fields = ['S_FA_PBRATIO', 'PB_RATIO', 'PB']
                        ps_fields = ['S_FA_PSRATIO', 'PS_RATIO', 'PS']
                        
                        for field in pe_fields:
                            if field in latest and latest[field]:
                                result['pe_ratio'] = self._safe_float(latest[field])
                                break
                        
                        for field in pb_fields:
                            if field in latest and latest[field]:
                                result['pb_ratio'] = self._safe_float(latest[field])
                                break
                        
                        for field in ps_fields:
                            if field in latest and latest[field]:
                                result['ps_ratio'] = self._safe_float(latest[field])
                                break
                        
                        # Try to get revenue and income
                        if 'S_FA_TOTALREVENUE' in latest:
                            result['revenue'] = self._safe_float(latest['S_FA_TOTALREVENUE'])
                        if 'S_FA_NETINCOME' in latest:
                            result['net_income'] = self._safe_float(latest['S_FA_NETINCOME'])
                        if 'S_FA_TOTALASSETS' in latest:
                            result['total_assets'] = self._safe_float(latest['S_FA_TOTALASSETS'])
                        
                        if result:  # Return if we found anything
                            return result
                
                time.sleep(REQUEST_DELAY * 0.5)
                
            except Exception as e:
                logger.debug(f"SQL ID {sql_id} failed for {stock_code}: {e}")
                continue
        
        return None
    
    def get_market_overview(self, stock_code: str) -> Optional[Dict]:
        """
        Get market overview data including valuations
        
        Args:
            stock_code: Stock ticker code
            
        Returns:
            Dictionary with market data
        """
        try:
            # Market overview endpoint
            url = "http://query.sse.com.cn/commonQuery.do"
            params = {
                "sqlId": "COMMON_SSE_SJ_GPSJ_CJGK_MRGK_C",
                "PRODUCT_CODE": stock_code,
                "type": "inParams",
                "jsonCallBack": "jsonpCallback"
            }
            
            self.session.headers['Host'] = 'query.sse.com.cn'
            response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                text = self._clean_jsonp(response.text)
                data = json.loads(text)
                
                if data.get('result') and isinstance(data['result'], list) and len(data['result']) > 0:
                    market_data = data['result'][0]
                    
                    return {
                        'price': self._safe_float(market_data.get('CLOSE_PRICE')),
                        'market_cap': self._safe_float(market_data.get('MARKET_CAP')),
                        'pe_ratio': self._safe_float(market_data.get('PE_TTM')),
                        'pb_ratio': self._safe_float(market_data.get('PB_MRQ')),
                    }
            
            time.sleep(REQUEST_DELAY)
            return None
            
        except Exception as e:
            logger.warning(f"Failed to get market overview for {stock_code}: {e}")
            return None
    
    def get_latest_quote(self, stock_code: str) -> Optional[Dict]:
        """
        Get latest stock quote (price, change, volume)
        Uses a simpler endpoint for current price
        
        Args:
            stock_code: Stock ticker code
            
        Returns:
            Dictionary with price information
        """
        try:
            # Try level 1 market data
            url = f"http://yunhq.sse.com.cn:32041/v1/sh1/line/{stock_code}"
            
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                
                if data and 'line' in data and len(data['line']) > 0:
                    latest = data['line'][-1]  # Last entry
                    
                    return {
                        'price': float(latest[1]) / 1000 if len(latest) > 1 else None,  # Price in yuan
                        'volume': int(latest[2]) if len(latest) > 2 else None,
                    }
            
            time.sleep(REQUEST_DELAY * 0.5)  # Shorter delay for quote data
            return None
            
        except Exception as e:
            logger.debug(f"Quote fetch failed for {stock_code}: {e}")
            return None
    
    def _safe_float(self, value, default=None) -> Optional[float]:
        """Safely convert value to float"""
        try:
            if value is None or value == '' or value == '-':
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def get_tencent_data(self, stock_code: str) -> Optional[Dict]:
        """
        Get real-time financial data from Tencent Finance
        Provides accurate P/E, P/B, and Market Cap
        
        Args:
            stock_code: Stock ticker code
            
        Returns:
            Dictionary with financial metrics
        """
        try:
            url = f"http://qt.gtimg.cn/q=sh{stock_code}"
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            
            if response.status_code == 200:
                # Tencent returns GBK encoded string
                text = response.content.decode('gbk')
                
                if '="' in text:
                    data = text.split('="')[1].strip('";').split('~')
                    
                    if len(data) > 46:
                        # Parse fields (Indices based on analysis)
                        # 3: Current Price
                        # 39: P/E (TTM)
                        # 44: Market Cap (100M CNY)
                        # 46: P/B Ratio
                        
                        return {
                            'price': self._safe_float(data[3]),
                            'pe_ratio': self._safe_float(data[39]),
                            'pb_ratio': self._safe_float(data[46]),
                            'market_cap': self._safe_float(data[44]),
                            'data_source': 'tencent'
                        }
            return None
        except Exception as e:
            logger.warning(f"Tencent fetch failed for {stock_code}: {e}")
            return None

    def get_comprehensive_data(self, stock_code: str) -> Dict:
        """
        Get comprehensive financial data for a stock from multiple sources
        Tries all available endpoints and returns ONLY real data
        
        Args:
            stock_code: Stock ticker code
            
        Returns:
            Dictionary with all available REAL financial data
        """
        # logger.info(f"Fetching REAL financial data for {stock_code}")
        
        result = {
            'stock_code': stock_code,
            'price': None,
            'pe_ratio': None,
            'pb_ratio': None,
            'ps_ratio': None,
            'market_cap': None,
            'revenue': None,
            'net_income': None,
            'total_assets': None,
            'data_source': 'real',
            'success': False
        }
        
        # 1. Try Tencent Finance (Best for P/E, P/B, Price)
        tencent_data = self.get_tencent_data(stock_code)
        if tencent_data:
            result.update(tencent_data)
            result['success'] = True
            
        # 2. Try SSE Market Overview (Backup)
        if not result['pe_ratio']:
            market_data = self.get_market_overview(stock_code)
            if market_data:
                for key, value in market_data.items():
                    if value is not None and result.get(key) is None:
                        result[key] = value
                        result['success'] = True
        
        # 3. Try SSE Financial Indicators (For Revenue/Income if available)
        financial_data = self.get_financial_indicators(stock_code)
        if financial_data:
            for key, value in financial_data.items():
                if value is not None and result.get(key) is None:
                    result[key] = value
                    result['success'] = True
        
        # 4. Try SSE Snapshot (Backup for Price)
        if result['price'] is None:
            snapshot = self.get_stock_snapshot(stock_code)
            if snapshot:
                for key, value in snapshot.items():
                    if value is not None and result.get(key) is None:
                        result[key] = value
                        result['success'] = True
        
        # Calculate P/S ratio if we have price, market cap, and revenue
        # Note: Tencent doesn't provide Revenue directly in quote, so P/S might still be missing
        # unless we get it from SSE financial indicators
        if result['ps_ratio'] is None and result.get('revenue') and result.get('market_cap'):
            try:
                result['ps_ratio'] = result['market_cap'] / (result['revenue'] / 100)  # Adjust units
            except (ZeroDivisionError, TypeError):
                pass
        
        return result


if __name__ == "__main__":
    # Test the scraper
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
    
    scraper = SSEFinancialScraper()
    
    print("\n" + "="*60)
    print("Testing SSE Financial Scraper")
    print("="*60)
    
    # Test with a well-known stock
    test_codes = ["600519", "600000", "000001"]
    
    for code in test_codes:
        print(f"\n[Testing {code}]")
        data = scraper.get_comprehensive_data(code)
        
        print(f"Success: {data['success']}")
        if data['success']:
            print(f"  Price: ¥{data.get('price', 'N/A')}")
            print(f"  P/E: {data.get('pe_ratio', 'N/A')}")
            print(f"  P/B: {data.get('pb_ratio', 'N/A')}")
            print(f"  P/S: {data.get('ps_ratio', 'N/A')}")
            print(f"  Revenue: {data.get('revenue', 'N/A')}")
            print(f"  Net Income: {data.get('net_income', 'N/A')}")
        
        time.sleep(1)
    
    print("\n" + "="*60)
    print("Testing complete")
    print("="*60)
