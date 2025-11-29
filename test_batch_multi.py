"""Test the updated batch scraper with multi-source integration"""
from batch_scraper import BatchFinancialScraper
import json

scraper = BatchFinancialScraper()

# Test with 5 stocks
test_codes = ["600519", "600000", "688001", "601318", "600036"]

print("Testing multi-source batch scraper...")
print("="*60)

results = scraper.get_batch_data(test_codes, use_cache=False)

print(f"\nFetched {len(results)} stocks")
print("\n" + "="*60)

for code, data in results.items():
    print(f"\n{code}:")
    print(f"  Price: {data.get('price')}")
    print(f"  P/E: {data.get('pe_ratio')}")
    print(f"  P/B: {data.get('pb_ratio')}")
    print(f"  P/S: {data.get('ps_ratio')}")
    print(f"  Market Cap: {data.get('market_cap')}")
    print(f"  Revenue: {data.get('revenue_fy')}")
    print(f"  Net Income: {data.get('net_income_fy')}")
    print(f"  Sources: {data.get('sources', 'unknown')}")
