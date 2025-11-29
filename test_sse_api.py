"""
SSE API endpoint tester (Windows-compatible)
"""
import requests
import json
import time
import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

HEADERS = {
    "Referer": "http://www.sse.com.cn/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Host": "query.sse.com.cn"
}

def clean_jsonp(text):
    """Remove JSONP wrapper if present"""
    if "(" in text and text.strip().endswith(")"):
        start = text.find("(") + 1
        end = text.rfind(")")
        return text[start:end]
    return text

print("="*80)
print("SSE API ENDPOINT TESTING")
print("="*80)

# Test 1: Get stock list
print("\n[1] Testing Stock List Endpoint...")
try:
    url = "http://query.sse.com.cn/security/stock/getStockListData2.do"
    params = {
        "jsonCallBack": "jsonpCallback",
        "isPagination": "true",
        "stockCode": "",
        "stockType": "1",
        "pageHelp.pageSize": "50",
        "pageHelp.pageNo": "1"
    }
    
    response = requests.get(url, headers=HEADERS, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        text = clean_jsonp(response.text)
        data = json.loads(text)
        
        if 'result' in data and data['result']:
            print(f"Total stocks: {len(data['result'])}")
            sample = data['result'][0]
            print(f"\nSample stock data:")
            print(json.dumps(sample, indent=2, ensure_ascii=False))
            
            # Save to file for inspection
            with open('stock_list_sample.json', 'w', encoding='utf-8') as f:
                json.dump(data['result'][:5], f, indent=2, ensure_ascii=False)
            print("\n[Saved 5 samples to stock_list_sample.json]")
        
except Exception as e:
    print(f"Error: {e}")

time.sleep(1)

# Test 2: Trading data endpoint
print("\n" + "="*80)
print("[2] Testing Market Trading Data...")
try:
    url = "http://query.sse.com.cn/marketdata/tradedata/queryTradingByProdTypeData.do"
    params = {
        "jsonCallBack": "jsonpCallback",
        "isPagination": "true",
        "prodType": "gp",
        "pageHelp.pageSize": "25",
        "pageHelp.pageNo": "1"
    }
    
    response = requests.get(url, headers=HEADERS, params=params, timeout=10)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        text = clean_jsonp(response.text)
        data = json.loads(text)
        
        if data.get('result') and data['result'] != 'null':
            if isinstance(data['result'], list):
                print(f"Stocks found: {len(data['result'])}")
                sample = data['result'][0]
                print(f"\nSample trading data keys:")
                for key in sample.keys():
                    print(f"  - {key}: {sample[key]}")
                
                # Save to file
                with open('trading_data_sample.json', 'w', encoding='utf-8') as f:
                    json.dump(data['result'][:5], f, indent=2, ensure_ascii=False)
                print("\n[Saved 5 samples to trading_data_sample.json]")
        
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*80)
print("Testing Complete - Check JSON files for detailed data structure")
print("="*80)
