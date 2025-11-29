"""
Dump stock list item to check for P/E
"""
import requests
import json
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "http://www.sse.com.cn/",
    "Host": "query.sse.com.cn",
    "Accept": "*/*",
    "Connection": "keep-alive"
}

def check_stock_list():
    url = "http://query.sse.com.cn/commonQuery.do"
    params = {
        "sqlId": "COMMON_SSE_ZQPZ_GPLB_MC_L",
        "isPagination": "true",
        "pageHelp.pageSize": "20",
        "pageHelp.pageNo": "1",
        "pageHelp.beginPage": "1",
        "pageHelp.cacheSize": "1",
        "pageHelp.endPage": "1",
        "jsonCallBack": "jsonpCallback"
    }
    
    print("Fetching stock list...")
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=5)
        if response.status_code == 200:
            text = response.text
            if "(" in text:
                text = text[text.find("(")+1 : text.rfind(")")]
            
            data = json.loads(text)
            if 'result' in data and len(data['result']) > 0:
                item = data['result'][0]
                print("\nStock List Item Keys:")
                for k, v in item.items():
                    print(f"  {k}: {v}")
            else:
                print("No result in stock list")
        else:
            print(f"Error: {response.status_code}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
    check_stock_list()
