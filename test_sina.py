"""
Test Sina Finance API for P/E data
"""
import requests

def check_sina(code):
    url = f"http://hq.sinajs.cn/list=sh{code}"
    headers = {"Referer": "http://finance.sina.com.cn/"}
    print(f"Fetching {url}...")
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            # Sina returns GBK encoded string
            text = response.content.decode('gbk')
            print(f"Response: {text}")
            
            # Parse CSV
            if '="' in text:
                data = text.split('="')[1].strip('";').split(',')
                print(f"\nFields ({len(data)}):")
                for i, val in enumerate(data):
                    print(f"Index {i}: {val}")
        else:
            print(f"Error: {response.status_code}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
    check_sina("600519")
