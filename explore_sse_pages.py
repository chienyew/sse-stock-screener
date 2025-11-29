"""
Explore SSE company page structure to understand financial data location
"""
import requests
from bs4 import BeautifulSoup
import json
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

HEADERS = {
    "Referer": "http://www.sse.com.cn/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

# Test with a known stock: 600519 (Kweichow Moutai)
stock_code = "600519"

print("="*80)
print(f"Exploring SSE Financial Data Structure for {stock_code}")
print("="*80)

# Try different possible URLs for financial data
test_urls = [
    f"http://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId={stock_code}",
    f"http://www.sse.com.cn/assortment/stock/list/info/financial/index.shtml?productId={stock_code}",
    f"http://query.sse.com.cn/infodisplay/showStockInfo.do?stockCode={stock_code}",
]

for i, url in enumerate(test_urls, 1):
    print(f"\n[{i}] Testing URL: {url}")
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            # Try to find financial-related content
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Look for tables
            tables = soup.find_all('table')
            print(f"Tables found: {len(tables)}")
            
            # Look for specific financial keywords
            keywords = ['营业收入', '净利润', '资产', '财务', '年报']
            content = response.text
            found_keywords = [kw for kw in keywords if kw in content]
            print(f"Financial keywords found: {found_keywords}")
            
            # Save page for manual inspection
            filename = f"test_page_{i}_{stock_code}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            print(f"[Saved to {filename}]")
            
    except Exception as e:
        print(f"Error: {e}")

print("\n" + "="*80)
print("Exploring commonQuery endpoints for financial data...")
print("="*80)

# Try common SQL IDs that might contain financial data
sql_ids = [
    "COMMON_SSE_ZQPZ_CWZB_L",  # Financial indicators
    "COMMON_SSE_ZQPZ_CWYSZB_L",  # Main financial indicators
    "COMMON_SSE_CP_CWBBGCX",  # Financial report query
    "GP_CWZB",  # Stock financial indicators
]

for sql_id in sql_ids:
    print(f"\nTesting sqlId: {sql_id}")
    try:
        url = "http://query.sse.com.cn/commonQuery.do"
        params = {
            "sqlId": sql_id,
            "stockCode": stock_code,
            "jsonCallBack": "jsonp",
        }
        
        HEADERS["Host"] = "query.sse.com.cn"
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        
        if response.status_code == 200:
            # Clean JSONP
            text = response.text
            if "jsonp(" in text:
                text = text[text.find("(")+1:text.rfind(")")]
            
            try:
                data = json.loads(text)
                if data.get('result') and data['result'] != 'null':
                    print(f"  SUCCESS! Found data")
                    print(f"  Keys: {list(data.keys())}")
                    
                    # Save sample
                    filename = f"financial_data_{sql_id}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"  [Saved to {filename}]")
                else:
                    print(f"  No data")
            except:
                print(f"  Could not parse JSON")
                
    except Exception as e:
        print(f"  Error: {e}")

print("\n" + "="*80)
print("Exploration complete - check saved files")
print("="*80)
