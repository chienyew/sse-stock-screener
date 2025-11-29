"""
Batch Financial Data Scraper with Caching
Optimized for scraping multiple stocks efficiently using multi-source aggregation
"""
import sqlite3
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import requests
from pathlib import Path

from multi_source_scraper import MultiSourceFinancialScraper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FinancialDataCache:
    """SQLite-based cache for financial data"""
    
    def __init__(self, db_path: str = "sse_financial_cache.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize the database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS financial_data (
                stock_code TEXT PRIMARY KEY,
                price REAL,
                pe_ratio REAL,
                pb_ratio REAL,
                ps_ratio REAL,
                market_cap REAL,
                revenue REAL,
                net_income REAL,
                total_assets REAL,
                data_source TEXT,
                success INTEGER,
                updated_at TIMESTAMP,
                raw_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get(self, stock_code: str, max_age_hours: int = 24) -> Optional[Dict]:
        """Get cached data if it exists and is fresh"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        cursor.execute('''
            SELECT * FROM financial_data 
            WHERE stock_code = ? AND updated_at > ?
        ''', (stock_code, cutoff_time))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'stock_code': row[0],
                'ticker': row[0],  # Add alias
                'price': row[1],
                'pe_ratio': row[2],
                'pb_ratio': row[3],
                'ps_ratio': row[4],
                'market_cap': row[5],
                'revenue_fy': row[6],  # Use _fy suffix to match scraper output
                'net_income_fy': row[7],  # Use _fy suffix to match scraper output
                'total_assets': row[8],
                'sources': row[9].split(',') if row[9] else [],  # Parse sources list
                'success': bool(row[10]),
            }
        
        return None
    
    def set(self, stock_code: str, data: Dict):
        """Cache financial data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO financial_data VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            stock_code,
            data.get('price'),
            data.get('pe_ratio'),
            data.get('pb_ratio'),
            data.get('ps_ratio'),
            data.get('market_cap'),
            data.get('revenue_fy') or data.get('revenue'),  # Support both field names
            data.get('net_income_fy') or data.get('net_income'),  # Support both field names
            data.get('total_assets'),
            ','.join(data.get('sources', [])) if isinstance(data.get('sources'), list) else data.get('data_source', 'east_money'),
            int(data.get('success', True)),
            datetime.now(),
            json.dumps(data)
        ))
        
        conn.commit()
        conn.close()


class BatchFinancialScraper:
    """Efficiently scrape financial data for multiple stocks with caching"""
    
    def __init__(self, cache_hours: int = 24):
        self.scraper = MultiSourceFinancialScraper()
        self.cache = FinancialDataCache()
        self.cache_hours = cache_hours
    
    def get_financial_data(self, stock_code: str, use_cache: bool = True) -> Dict:
        """
        Get financial data for a single stock with caching
        
        Args:
            stock_code: Stock ticker
            use_cache: Whether to use cached data if available
            
        Returns:
            Dictionary with financial data
        """
        # Try cache first
        if use_cache:
            cached = self.cache.get(stock_code, max_age_hours=self.cache_hours)
            if cached:
                logger.debug(f"Cache hit for {stock_code}")
                return cached
        
        # Scrape fresh data using multi-source aggregator
        logger.info(f"Scraping financial data for {stock_code}")
        data = self.scraper.aggregate_data(stock_code)
        
        # Cache the result
        self.cache.set(stock_code, data)
        
        return data
    
    def get_batch_data_parallel(self, stock_codes: List[str]) -> Dict[str, Dict]:
        """
        Fetch data for multiple stocks using parallel multi-source scraping
        Uses ThreadPoolExecutor for parallel processing
        """
        import concurrent.futures
        
        results = {}
        
        def fetch_single(code):
            try:
                data = self.scraper.aggregate_data(code)
                return code, data
            except Exception as e:
                logger.error(f"Failed to fetch {code}: {e}")
                return code, None
        
        # Use 20 threads for parallel fetching (balance speed vs rate limits)
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            future_to_code = {executor.submit(fetch_single, code): code for code in stock_codes}
            
            for future in concurrent.futures.as_completed(future_to_code):
                code = future_to_code[future]
                try:
                    fetched_code, data = future.result()
                    if data:
                        results[fetched_code] = data
                except Exception as e:
                    logger.error(f"Thread failed for {code}: {e}")
                    
        return results

    def get_batch_data(self, stock_codes: List[str], max_stocks: Optional[int] = None, 
                      use_cache: bool = True, progress_callback=None) -> Dict[str, Dict]:
        """
        Get financial data for multiple stocks with progress tracking
        Uses multi-source aggregation with parallel processing
        """
        if max_stocks:
            stock_codes = stock_codes[:max_stocks]
        
        results = {}
        missing_codes = []
        
        # 1. Check cache first
        if use_cache:
            logger.info(f"Checking cache for {len(stock_codes)} stocks...")
            for code in stock_codes:
                cached = self.cache.get(code, max_age_hours=self.cache_hours)
                if cached:
                    results[code] = cached
                else:
                    missing_codes.append(code)
            logger.info(f"Cache hits: {len(results)}, misses: {len(missing_codes)}")
        else:
            missing_codes = list(stock_codes)
            
        # 2. Fetch missing using parallel multi-source scraping
        if missing_codes:
            logger.info(f"Fetching {len(missing_codes)} stocks from multi-source...")
            fresh_results = self.get_batch_data_parallel(missing_codes)
            
            # Update cache and results
            for code, data in fresh_results.items():
                self.cache.set(code, data)
                results[code] = data
                
            # Report progress
            if progress_callback:
                progress_callback(len(stock_codes), len(stock_codes), "Batch Complete")
        
        return results
