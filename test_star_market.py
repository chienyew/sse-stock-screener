from sse_api_client import SSEApiClient
import logging

logging.basicConfig(level=logging.INFO)

def test_star_market():
    client = SSEApiClient()
    print("Testing STAR Market (Type 8)...")
    stocks = client.get_stock_list(page_no=1, page_size=20, stock_type="8")
    
    if stocks:
        print(f"SUCCESS: Retrieved {len(stocks)} stocks")
        first = stocks[0]
        print(f"Sample: {first.get('SECURITY_CODE_A')} - {first.get('COMPANY_ABBR')}")
        
        # Check if it's a 688 stock
        code = first.get('SECURITY_CODE_A', '')
        if code.startswith('688'):
            print("CONFIRMED: These are STAR Market stocks!")
        else:
            print(f"WARNING: Stock code {code} does not look like STAR Market (expected 688xxx)")
    else:
        print("FAILED: No stocks returned for Type 8")

if __name__ == "__main__":
    test_star_market()
