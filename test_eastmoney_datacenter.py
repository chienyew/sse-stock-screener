"""
Test East Money datacenter API for financial statements
"""
import requests
import json

def test_datacenter_api(stock_code):
    """Test East Money's datacenter API for comprehensive financials"""
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    # Multiple API endpoints to try
    endpoints = [
        {
            'name': 'Main Financial Indicators',
            'url': 'https://datacenter-web.eastmoney.com/api/data/v1/get',
            'params': {
                'reportName': 'RPT_LICO_FN_CPD',  # Main financial indicators
                'columns': 'ALL',
                'filter': f'(SECURITY_CODE="{stock_code}")',
                'pageNumber': '1',
                'pageSize': '5',
                'sortTypes': '-1',
                'sortColumns': 'REPORT_DATE'
            }
        },
        {
            'name': 'Profit Statement',
            'url': 'https://datacenter-web.eastmoney.com/api/data/v1/get',
            'params': {
                'reportName': 'RPT_DMSK_FN_INCOME',  # Income statement
                'columns': 'ALL',
                'filter': f'(SECURITY_CODE="{stock_code}")',
                'pageNumber': '1',
                'pageSize': '5',
                'sortTypes': '-1',
                'sortColumns': 'REPORT_DATE'
            }
        },
        {
            'name': 'Balance Sheet',
            'url': 'https://datacenter-web.eastmoney.com/api/data/v1/get',
            'params': {
                'reportName': 'RPT_DMSK_FN_BALANCE',  # Balance sheet
                'columns': 'ALL',
                'filter': f'(SECURITY_CODE="{stock_code}")',
                'pageNumber': '1',
                'pageSize': '5',
                'sortTypes': '-1',
                'sortColumns': 'REPORT_DATE'
            }
        }
    ]
    
    results = {}
    
    for endpoint in endpoints:
        print(f"\nTesting: {endpoint['name']}")
        print("="*60)
        
        try:
            resp = requests.get(endpoint['url'], params=endpoint['params'], headers=headers, timeout=15)
            print(f"Status: {resp.status_code}")
            
            if resp.status_code == 200:
                data = resp.json()
                
                if data and 'result' in data:
                    print(f"Result keys: {list(data['result'].keys())}")
                    
                    if 'data' in data['result'] and data['result']['data']:
                        latest = data['result']['data'][0]
                        print(f"Data fields: {list(latest.keys())[:20]}")  # First 20 fields
                        
                        # Save to file
                        filename = f"eastmoney_{endpoint['name'].replace(' ', '_').lower()}_{stock_code}.json"
                        with open(filename, 'w', encoding='utf-8') as f:
                            json.dump(data, f, indent=2, ensure_ascii=False)
                        print(f"Saved to: {filename}")
                        
                        results[endpoint['name']] = latest
                    else:
                        print("No data in response")
                else:
                    print(f"Unexpected response structure: {list(data.keys())}")
                    
        except Exception as e:
            print(f"Error: {e}")
    
    return results

if __name__ == "__main__":
    stock_code = "600519"
    results = test_datacenter_api(stock_code)
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for name, data in results.items():
        print(f"\n{name}:")
        if data:
            # Print first few key-value pairs
            for i, (k, v) in enumerate(list(data.items())[:5]):
                print(f"  {k}: {v}")
