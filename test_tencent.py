"""
Test Tencent Finance API for P/E data
"""
import requests

def check_tencent(code):
    url = f"http://qt.gtimg.cn/q=sh{code}"
    print(f"Fetching {url}...")
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            # Tencent returns GBK encoded string
            text = response.content.decode('gbk')
            print(f"Response: {text}")
            
            # Parse ~ separated values
            if '="' in text:
                data = text.split('="')[1].strip('";').split('~')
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
    check_tencent("600519")
