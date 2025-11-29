from sse_api_client import SSEApiClient
import logging

logging.basicConfig(level=logging.INFO)

def inspect_type_10():
    client = SSEApiClient()
    print("Fetching Type 10 stocks...")
    stocks = client.get_stock_list(page_no=1, page_size=50, stock_type="10")
    
    if stocks:
        print(f"Retrieved {len(stocks)} stocks from Type 10")
        
        has_main = False
        has_star = False
        
        print("\nSample stocks:")
        for i, stock in enumerate(stocks[:20]):
            code = stock.get('SECURITY_CODE_A')
            name = stock.get('COMPANY_ABBR')
            print(f"{i+1}. {code}")
            
            if code:
                if code.startswith('60'): has_main = True
                if code.startswith('688'): has_star = True
        
        print("\nAnalysis:")
        if has_main: print("- Contains Main Board (60xxxx)")
        if has_star: print("- Contains STAR Market (688xxx)")
        
        if has_main and has_star:
            print("CONCLUSION: Type 10 appears to be the aggregate list!")
    else:
        print("Failed to fetch Type 10")

if __name__ == "__main__":
    inspect_type_10()
