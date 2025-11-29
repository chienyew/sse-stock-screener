"""
SSE API Client - Handles all communication with Shanghai Stock Exchange API
"""
import requests
import json
import time
import logging
from typing import Dict, List, Optional, Any
from config import (
    HEADERS, STOCK_LIST_URL, MARKET_DATA_URL,
    REQUEST_TIMEOUT, REQUEST_DELAY, MAX_RETRIES
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SSEApiClient:
    """Client for interacting with SSE API endpoints"""
    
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
    
    def _make_request(self, url: str, params: Dict[str, Any] = None, retries: int = MAX_RETRIES) -> Optional[Dict]:
        """Make HTTP request with retry logic"""
        for attempt in range(retries):
            try:
                response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()
                
                # Parse JSON response (handle JSONP)
                text = self._clean_jsonp(response.text)
                data = json.loads(text)
                
                # Rate limiting
                time.sleep(REQUEST_DELAY)
                
                return data
                
            except requests.RequestException as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Request failed after {retries} attempts")
                    return None
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                return None
        
        return None
    
    def get_stock_list(self, page_no: int = 1, page_size: int = 250, stock_type: str = "1") -> List[Dict]:
        """
        Fetch list of stocks from SSE
        
        Args:
            page_no: Page number (1-indexed)
            page_size: Number of stocks per page
            stock_type: Stock type ("1" for Main Board A-shares, "8" for STAR Market)
            
        Returns:
            List of stock dictionaries with company info
        """
        logger.info(f"Fetching stock list (type {stock_type}, page {page_no}, size {page_size})")
        
        params = {
            "jsonCallBack": "jsonpCallback",
            "isPagination": "true",
            "stockCode": "",
            "stockType": stock_type,
            "pageHelp.pageSize": str(page_size),
            "pageHelp.pageNo": str(page_no)
        }
        
        data = self._make_request(STOCK_LIST_URL, params)
        
        if data and 'result' in data:
            stocks = data['result']
            
            logger.info(f"Retrieved {len(stocks)} stocks")
            return stocks
        
        logger.warning("No stock data returned")
        return []
    
    def get_all_stocks(self, max_stocks: Optional[int] = None) -> List[Dict]:
        """
        Fetch all A-share stocks (Main Board + STAR Market)
        
        Args:
            max_stocks: Maximum number of stocks to fetch (None for all)
            
        Returns:
            List of all stock dictionaries
        """
        all_stocks = []
        seen_codes = set()
        
        # 10 = All A-Shares (Main Board + STAR Market)
        stock_types = ["10"]
        
        logger.info("Fetching all stocks (Type 10 - All A-Shares)...")
        
        for stock_type in stock_types:
            page_no = 1
            # Increase page size to reduce requests
            page_size = 2000 
            type_name = "Main Board" if stock_type == "1" else "STAR Market"
            logger.info(f"Fetching {type_name} stocks...")
            
            while True:
                stocks = self.get_stock_list(page_no, page_size, stock_type)
                
                if not stocks:
                    break
                
                # Filter duplicates
                new_stocks = []
                for stock in stocks:
                    code = stock.get('SECURITY_CODE_A') or stock.get('COMPANY_CODE')
                    if code and code not in seen_codes:
                        seen_codes.add(code)
                        new_stocks.append(stock)
                
                if not new_stocks:
                    logger.info(f"No new {type_name} stocks found, stopping pagination")
                    break
                    
                all_stocks.extend(new_stocks)
                logger.info(f"Added {len(new_stocks)} new stocks. Total: {len(all_stocks)}")
                
                # Check if we've reached max or end of data
                if max_stocks and len(all_stocks) >= max_stocks:
                    break
                
                if len(stocks) < page_size:
                    break
                
                # Safety break
                if page_no > 10:
                    logger.warning("Reached maximum page limit (10), stopping")
                    break
                
                page_no += 1
                
            if max_stocks and len(all_stocks) >= max_stocks:
                all_stocks = all_stocks[:max_stocks]
                break
        
        logger.info(f"Total unique stocks fetched: {len(all_stocks)}")
        return all_stocks
    
    def get_market_data(self) -> List[Dict]:
        """
        Fetch aggregated market trading data
        
        Returns:
            List of market data dictionaries
        """
        logger.info("Fetching market data")
        
        params = {
            "jsonCallBack": "jsonpCallback",
            "isPagination": "true",
            "prodType": "gp",  # 股票 (stocks)
            "pageHelp.pageSize": "50",
            "pageHelp.pageNo": "1"
        }
        
        data = self._make_request(MARKET_DATA_URL, params)
        
        if data and data.get('result'):
            return data['result']
        
        return []


if __name__ == "__main__":
    # Fix Windows console encoding
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
    
    # Test the API client
    client = SSEApiClient()
    
    print("\n" + "="*60)
    print("Testing SSE API Client")
    print("="*60)
    
    # Test stock list
    print("\n[1] Testing stock list (first page)...")
    stocks = client.get_stock_list(page_no=1, page_size=10)
    if stocks:
        print(f"SUCCESS: Retrieved {len(stocks)} stocks")
        print(f"\nSample stock:")
        print(f"  Ticker: {stocks[0].get('SECURITY_CODE_A')}")
        print(f"  Name: {stocks[0].get('COMPANY_ABBR')}")
        print(f"  English: {stocks[0].get('ENGLISH_ABBR')}")
    
    # Test market data
    print("\n[2] Testing market data...")
    market_data = client.get_market_data()
    if market_data:
        print(f"SUCCESS: Retrieved market data for {len(market_data)} product types")
    
    print("\n" + "="*60)
    print("Testing complete")
    print("="*60)
