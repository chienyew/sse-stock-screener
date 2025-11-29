"""Direct test of East Money financial API calls"""
import requests
import json

def test_direct_api(stock_code):
    """Test both APIs in sequence"""
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print(f"\nTesting {stock_code}")
    print("="*60)
    
    # Test 1: Quote API
    print("\n[1] Quote API")
    prefix = '1' if stock_code.startswith(('6', '5')) else '0'
    secid = f"{prefix}.{stock_code}"
    
    quote_url = "https://push2.eastmoney.com/api/qt/stock/get"
    params = {
        'secid': secid,
        'fields': 'f43,f57,f58,f162,f167,f169,f170,f116,f117',
        'ut': 'f057cbcbce2a86e2866ab8877db1d059'
    }
    
    resp = requests.get(quote_url, params=params, headers=headers, timeout=10)
    print(f"Status: {resp.status_code}")
    
    if resp.status_code == 200:
        data = resp.json()
        if data and 'data' in data:
            quote_data = data['data']
            print(f"Price: {quote_data.get('f43')}")
            print(f"P/E: {quote_data.get('f162')}")
            print(f"P/B: {quote_data.get('f167')}")
            print(f"Market Cap: {quote_data.get('f116')}")
    
    # Test 2: Financial Statement API
    print("\n[2] Financial Statement API")
    fin_url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        'reportName': 'RPT_DMSK_FN_INCOME',
        'columns': 'SECURITY_CODE,REPORT_DATE,TOTAL_OPERATE_INCOME,PARENT_NETPROFIT',
        'filter': f'(SECURITY_CODE="{stock_code}")',
        'pageNumber': '1',
        'pageSize': '1',
        'sortTypes': '-1',
        'sortColumns': 'REPORT_DATE'
    }
    
    resp = requests.get(fin_url, params=params, headers=headers, timeout=10)
    print(f"Status: {resp.status_code}")
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"Response keys: {list(data.keys())}")
        
        if 'result' in data:
            print(f"Result keys: {list(data['result'].keys())}")
            
            if 'data' in data['result']:
                records = data['result']['data']
                print(f"Records count: {len(records)}")
                
                if records:
                    latest = records[0]
                    print(f"Revenue: {latest.get('TOTAL_OPERATE_INCOME')}")
                    print(f"Net Income: {latest.get('PARENT_NETPROFIT')}")
                else:
                    print("No records found!")
            else:
                print("No 'data' in result!")
        else:
            print("No 'result' in response!")

if __name__ == "__main__":
    # Test with same stocks from batch
    for code in ["600519", "600000"]:
        test_direct_api(code)
