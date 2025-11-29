import requests
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_type_total(stock_type):
    url = "http://query.sse.com.cn/security/stock/getStockListData2.do"
    headers = {
        "Referer": "http://www.sse.com.cn/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Host": "query.sse.com.cn"
    }
    params = {
        "jsonCallBack": "jsonpCallback",
        "isPagination": "true",
        "stockCode": "",
        "stockType": str(stock_type),
        "pageHelp.pageSize": "1", # Just want stats
        "pageHelp.pageNo": "1"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            content = response.text
            if "(" in content:
                start = content.find('(') + 1
                end = content.rfind(')')
                data = json.loads(content[start:end])
                page_help = data.get('pageHelp', {})
                total = page_help.get('total', 0)
                logger.info(f"Stock Type {stock_type}: Total reported by API = {total}")
                return total
    except Exception as e:
        logger.error(f"Error checking type {stock_type}: {e}")
    return 0

if __name__ == "__main__":
    print("Checking reported totals from SSE API...")
    total_1 = check_type_total(1)
    total_8 = check_type_total(8)
    print(f"Sum of Type 1 + Type 8 = {total_1 + total_8}")
    
    # Check other types just in case
    print("\nScanning other types (2-20)...")
    for i in range(2, 21):
        if i == 8: continue
        t = check_type_total(i)
        if t > 0:
            print(f"Found stocks in Type {i}: {t}")
