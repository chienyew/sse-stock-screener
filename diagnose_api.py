"""
Diagnostic script to find where SSE hides the P/E and P/B data
"""
import requests
import json
import time

HEADERS = {
    "Referer": "http://www.sse.com.cn/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Host": "query.sse.com.cn"
}

def check_endpoint(name, url, params):
    print(f"\n--- Checking {name} ---")
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=5)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            text = response.text
            # Clean JSONP
            if "(" in text:
                text = text[text.find("(")+1 : text.rfind(")")]
            
            try:
                data = json.loads(text)
                # Print first result to see structure
                if 'result' in data and data['result']:
                    print("Found 'result' data:")
                    item = data['result'][0] if isinstance(data['result'], list) else data['result']
                    # Print keys that look like P/E or ratios
                    for k, v in item.items():
                        if any(x in k.upper() for x in ['PE', 'PB', 'RATIO', 'EARNING', 'PRICE', 'VAL', 'SYL', 'SJL']):
                            print(f"  {k}: {v}")
                else:
                    print("No 'result' in data")
                    print(str(data)[:200])
            except json.JSONDecodeError:
                print("Could not parse JSON")
    except Exception as e:
        print(f"Error: {e}")

# Test stock: 600519 (Moutai)
stock = "600519"

# 1. Market Quote Endpoint
check_endpoint(
    "Market Quote (ZQJBM)",
    "http://query.sse.com.cn/commonQuery.do",
    {"sqlId": "COMMON_SSE_SJ_GPSJ_GPSJ_ZQJBM_L", "productid": stock, "isPagination": "false"}
)

# 2. Company Info Endpoint
check_endpoint(
    "Company Info (GPJCTPZ)",
    "http://query.sse.com.cn/commonQuery.do",
    {"sqlId": "COMMON_SSE_CP_GPJCTPZ_ZQZNBZB_L", "COMPANY_CODE": stock}
)

# 3. Valuation Endpoint (New Guess)
check_endpoint(
    "Valuation Data (CWYSZB)",
    "http://query.sse.com.cn/commonQuery.do",
    {"sqlId": "COMMON_SSE_ZQPZ_CWYSZB_L", "COMPANY_CODE": stock}
)

# 4. Another Quote Endpoint
check_endpoint(
    "Quote Endpoint 2",
    "http://query.sse.com.cn/security/stock/queryCompanyStockStruct.do",
    {"companyCode": stock}
)
