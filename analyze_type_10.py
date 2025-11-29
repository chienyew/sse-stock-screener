from sse_api_client import SSEApiClient
import logging
from collections import defaultdict

logging.basicConfig(level=logging.INFO)

def analyze_type_10():
    client = SSEApiClient()
    print("Fetching Type 10 stocks (first 2000)...")
    # Fetch enough to get a good sample
    stocks = client.get_stock_list(page_no=1, page_size=2000, stock_type="10")
    
    prefixes = defaultdict(int)
    for s in stocks:
        code = s.get('SECURITY_CODE_A')
        if code:
            prefixes[code[:3]] += 1
            
    print("\nPrefix Distribution:")
    for p, count in sorted(prefixes.items()):
        print(f"{p}xxx: {count}")

if __name__ == "__main__":
    analyze_type_10()
