"""Test East Money API with different protocols"""
import requests

def test_api_variants(stock_code="600000"):
    """Test different API endpoints and protocols"""
    
    variants = [
        {
            'name': 'HTTPS Quote API',
            'url': f'https://push2.eastmoney.com/api/qt/stock/get',
            'params': {
                'secid': f'1.{stock_code}',
                'fields': 'f43,f162,f167,f116',
                'ut': 'f057cbcbce2a86e2866ab8877db1d059'
            }
        },
        {
            'name': 'HTTP Quote API',
            'url': f'http://push2.eastmoney.com/api/qt/stock/get',
            'params': {
                'secid': f'1.{stock_code}',
                'fields': 'f43,f162,f167,f116',
                'ut': 'f057cbcbce2a86e2866ab8877db1d059'
            }
        },
        {
            'name': 'Tencent Finance',
            'url': f'http://qt.gtimg.cn/q=sh{stock_code}',
            'params': {}
        }
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    for variant in variants:
        print(f"\nTesting: {variant['name']}")
        print("="*60)
        try:
            resp = requests.get(variant['url'], params=variant['params'], headers=headers, timeout=10)
            print(f"Status: {resp.status_code}")
            if resp.status_code == 200:
                content = resp.text[:200]
                print(f"Content preview: {content}")
            else:
                print(f"Error: {resp.status_code}")
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    test_api_variants()
