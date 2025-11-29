"""
Test script to probe East Money (东方财富) for financial data
Target: Revenue, Net Income, P/B, Market Cap for stock 600519
"""
import requests
from bs4 import BeautifulSoup
import re
import json

def test_eastmoney_f10(stock_code):
    """
    East Money F10 page structure:
    - Main page: http://f10.eastmoney.com/f10_v2/CompanySurvey.aspx?code=sh{code}
    - Financial Summary: http://f10.eastmoney.com/f10_v2/FinanceAnalysis.aspx?code=sh{code}
    """
    
    # For Shanghai stocks, prefix with 'sh'
    prefix = 'sh' if stock_code.startswith('6') or stock_code.startswith('5') else 'sz'
    code_with_prefix = f"{prefix}{stock_code}"
    
    print(f"Testing East Money for {stock_code}...")
    print("="*60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'http://quote.eastmoney.com/'
    }
    
    # Test 1: Financial Analysis Page
    print("\n[1] Testing Financial Analysis Page...")
    url1 = f"http://f10.eastmoney.com/f10_v2/FinanceAnalysis.aspx?code={code_with_prefix}"
    try:
        resp = requests.get(url1, headers=headers, timeout=10)
        print(f"Status: {resp.status_code}")
        print(f"Content length: {len(resp.text)}")
        
        # Check for key financial terms
        if '营业收入' in resp.text:
            print("[OK] Found Revenue text")
        if '净利润' in resp.text:
            print("[OK] Found Net Income text")
        if '市值' in resp.text:
            print("[OK] Found Market Cap text")
            
        # Save sample
        with open(f"eastmoney_financial_{stock_code}.html", "w", encoding='utf-8') as f:
            f.write(resp.text[:50000])  # First 50KB
        print(f"Saved sample to eastmoney_financial_{stock_code}.html")
        
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: API endpoint (if exists)
    print("\n[2] Testing Potential API Endpoint...")
    api_url = f"http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.{stock_code}&fields1=f1,f2,f3,f4,f5&fields2=f51,f52,f53,f54,f55,f56,f57&klt=101&fqt=0&beg=0&end=20500101"
    try:
        resp = requests.get(api_url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            print(f"API Response: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}")
    except Exception as e:
        print(f"API Error: {e}")
    
    # Test 3: Main indicators API (observed from network traffic)
    print("\n[3] Testing Main Indicators API...")
    api_url2 = f"http://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/MainTargetAjax?companyType=4&reportDateType=0&reportType=1&code={stock_code}"
    try:
        resp = requests.get(api_url2, headers=headers, timeout=10)
        if resp.status_code == 200:
            print(f"Status: {resp.status_code}")
            data = resp.json()
            print(f"Response keys: {list(data.keys())}")
            print(f"Sample data: {json.dumps(data, indent=2, ensure_ascii=False)[:1000]}")
            
            # Save full response
            with open(f"eastmoney_api_{stock_code}.json", "w", encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"Saved API response to eastmoney_api_{stock_code}.json")
    except Exception as e:
        print(f"API Error: {e}")

if __name__ == "__main__":
    # Test with Kweichow Moutai (贵州茅台) - 600519
    test_eastmoney_f10("600519")
