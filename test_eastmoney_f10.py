"""Test extracting financial data from East Money F10 page"""
import requests
import json
import re

stock_code = "600000"

print(f"Testing East Money F10 data extraction for {stock_code}...\n")

try:
    # East Money F10 financial analysis page
    url = f"http://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/Index?type=web&code=sh{stock_code}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    resp = requests.get(url, headers=headers, timeout=10)
    
    if resp.status_code == 200:
        print(f"Page loaded successfully ({len(resp.text)} chars)")
        
        # The page contains embedded JSON data in script tags
        # Look for patterns like: var apidata = {...}
        
        # Try to find JSON data blocks
        json_pattern = r'var\s+\w+\s*=\s*(\{[^}]+\}|\[[^\]]+\]);'
        matches = re.findall(json_pattern, resp.text)
        
        print(f"\nFound {len(matches)} potential JSON blocks")
        
        # Look for data that contains financial metrics
        for i, match in enumerate(matches[:10]):  # Check first 10
            if 'revenue' in match.lower() or '营业收入' in match or 'income' in match.lower():
                print(f"\n--- JSON Block {i} (contains financial data) ---")
                print(match[:200])
        
        # Alternative: look for specific API endpoint embedded in page
        api_pattern = r'(http[s]?://[^\s"\']+api[^\s"\']+)'
        api_urls = re.findall(api_pattern, resp.text)
        if api_urls:
            print(f"\n\nFound {len(api_urls)} API endpoints in page:")
            for url in list(set(api_urls))[:5]:
                print(f"  - {url}")
        
        # Try to find table data
        if '<table' in resp.text:
            print("\n\nPage contains HTML tables - parsing...")
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(resp.text, 'html.parser')
            tables = soup.find_all('table')
            print(f"Found {len(tables)} tables")
            
            # Look in tables for revenue/income
            for idx, table in enumerate(tables[:3]):
                text = table.get_text()
                if '营业收入' in text or '净利润' in text:
                    print(f"\nTable {idx} contains财务数据:")
                    rows = table.find_all('tr')[:5]
                    for row in rows:
                        cols = [td.get_text().strip() for td in row.find_all(['td', 'th'])]
                        if cols:
                            print(f"  {cols[:4]}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
