"""
Diagnose P/E data with correct headers
"""
import requests
import json

def check_endpoint(name, url, params, referer):
    print(f"\n--- Checking {name} ---")
    headers = {
        "Referer": referer,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Host": "query.sse.com.cn",
        "Cookie": "yfx_c_g_u_id_10000042=_ck24012514263318866946666737364; yfx_f_l_v_t_10000042=f_t_1706163993183__r_t_1706163993183__v_t_1706163993183__r_c_0"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=5)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            text = response.text
            if "(" in text:
                text = text[text.find("(")+1 : text.rfind(")")]
            
            try:
                data = json.loads(text)
                if 'result' in data and data['result']:
                    print("Found 'result' data:")
                    item = data['result'][0] if isinstance(data['result'], list) else data['result']
                    for k, v in item.items():
                        if any(x in k.upper() for x in ['PE', 'PB', 'RATIO', 'PRICE', 'VAL']):
                            print(f"  {k}: {v}")
                else:
                    print("No 'result' in data")
                    print(str(data)[:200])
            except json.JSONDecodeError:
                print("Could not parse JSON")
    except Exception as e:
        print(f"Error: {e}")

stock = "600519"

# 1. Market Overview (Likely candidate for P/E)
check_endpoint(
    "Market Overview (CJGK_MRGK)",
    "http://query.sse.com.cn/commonQuery.do",
    {"sqlId": "COMMON_SSE_SJ_GPSJ_CJGK_MRGK_C", "productid": stock, "isPagination": "false"},
    "http://www.sse.com.cn/market/price/report/"
)

# 2. Company Info
check_endpoint(
    "Company Info (GPJCTPZ)",
    "http://query.sse.com.cn/commonQuery.do",
    {"sqlId": "COMMON_SSE_CP_GPJCTPZ_ZQZNBZB_L", "COMPANY_CODE": stock},
    f"http://www.sse.com.cn/assortment/stock/list/info/company/index.shtml?COMPANY_CODE={stock}"
)
