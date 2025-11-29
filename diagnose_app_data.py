"""Quick diagnostic to see what data the app is getting"""
from batch_scraper import BatchFinancialScraper
from data_merger import process_stock_data_with_real
from sse_api_client import SSEApiClient
import json

# Get one stock from SSE
client = SSEApiClient()
raw_stocks = client.get_all_stocks(max_stocks=1)
code = raw_stocks[0]['SECURITY_CODE_A']
print(f"Testing with stock: {code}")

# Get financial data
scraper = BatchFinancialScraper()
print(f"\nFetching financial data...")

financial_data = scraper.get_financial_data(code, use_cache=False)
print(f"\nFinancial data keys: {list(financial_data.keys())}")
print(f"Revenue: {financial_data.get('revenue_fy')}")
print(f"Net Income: {financial_data.get('net_income_fy')}")
print(f"Price: {financial_data.get('price')}")
print(f"P/E: {financial_data.get('pe_ratio')}")

# Process with merger
processed = process_stock_data_with_real(raw_stocks[0], financial_data)
print(f"\nProcessed data keys: {list(processed.keys())}")
print(f"\nCritical fields:")
print(f"  revenue_fy: {processed.get('revenue_fy')}")
print(f"  net_income_fy: {processed.get('net_income_fy')}")
print(f"  price: {processed.get('price')}")
print(f"  pe_ratio: {processed.get('pe_ratio')}")
print(f"  pb_ratio: {processed.get('pb_ratio')}")
print(f"  ps_ratio: {processed.get('ps_ratio')}")
print(f"  market_cap: {processed.get('market_cap')}")
