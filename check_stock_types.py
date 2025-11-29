import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_stock_type(stock_type):
    url = "http://query.sse.com.cn/commonQuery.do"
    headers = {
        "Referer": "http://www.sse.com.cn/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    params = {
        "jsonCallBack": "jsonpCallback",
        "isPagination": "true",
        "stockCode": "",
        "stockType": str(stock_type),
        "pageHelp.pageSize": "20",
        "pageHelp.pageNo": "1",
        "sqlId": "COMMON_SSE_ZQPZ_GPLB_MC_L"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            content = response.text
            start = content.find('(') + 1
            end = content.rfind(')')
            if start > 0 and end > 0:
                import json
                data = json.loads(content[start:end])
                total = data.get('pageHelp', {}).get('total', 0)
                logger.info(f"Stock Type {stock_type}: Found {total} stocks")
                if total > 0:
                    first_stock = data.get('result', [])[0]
                    logger.info(f"Sample: {first_stock.get('SECURITY_CODE_A')} - {first_stock.get('COMPANY_ABBR')}")
    except Exception as e:
        logger.error(f"Error checking type {stock_type}: {e}")

if __name__ == "__main__":
    # Test types 1 (Main Board A), 8 (STAR?), others
    for i in [1, 2, 8, 12]:
        check_stock_type(i)
