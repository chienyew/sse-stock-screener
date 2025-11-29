"""
Dump full snapshot data to find P/E ratio
"""
import requests
import json

def dump_snapshot(code):
    url = f"http://yunhq.sse.com.cn:32041/v1/sh1/snap/{code}"
    print(f"Fetching {url}...")
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if 'snap' in data:
                snap = data['snap']
                print(f"\nSnapshot for {code} (Length: {len(snap)}):")
                for i, val in enumerate(snap):
                    print(f"Index {i}: {val}")
            else:
                print("No 'snap' in response")
        else:
            print(f"Error: {response.status_code}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        sys.stdout.reconfigure(encoding='utf-8')
        
    # Test with Moutai (600519) - High price, known P/E
    dump_snapshot("600519")
