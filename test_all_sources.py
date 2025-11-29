"""
Comprehensive test to verify multi-source financial data availability
Tests: East Money, Sina Finance, 163 Finance
Stock: 600519 (Kweichow Moutai)
"""
import requests
import json
import re

def test_eastmoney_api(stock_code):
    """Test East Money Financial Data API"""
    print("\n" + "="*60)
    print("EAST MONEY API TEST")
    print("="*60)
    
    # Discovered API endpoint from network traffic
    # This endpoint returns JSON with financial statements
    url = f"https://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/ZYZBAjaxNew"
    params = {
        "companyType": 4,
        "reportDateType": 0,
        "code": stock_code,
        "reportType": 1
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        print(f"Fetching data for {stock_code}...")
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        print(f"Status: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            
            # Check what keys are available
            print(f"Response keys: {list(data.keys())}")
            
            # Try to extract financials
            if 'data' in data:
                financial_data = data['data']
                print("Financial data structure:", list(financial_data.keys()) if isinstance(financial_data, dict) else "List data")
                
                # Save for inspection
                with open(f"eastmoney_financials_{stock_code}.json", "w", encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"Saved to eastmoney_financials_{stock_code}.json")
                
                return True
                
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_sina_finance(stock_code):
    """Test Sina Finance"""
    print("\n" + "="*60)
    print("SINA FINANCE TEST")
    print("="*60)
    
    # Sina financial summary page
    url = f"http://money.finance.sina.com.cn/corp/go.php/vFD_FinanceSummary/stockid/{stock_code}.phtml"
    
    try:
        resp = requests.get(url, timeout=10)
        print(f"Status: {resp.status_code}")
        
        if '营业收入' in resp.text and '净利润' in resp.text:
            print("[OK] Found Revenue and Net Income in HTML")
            return True
    except Exception as e:
        print(f"Error: {e}")
        
    return False

def test_163_finance(stock_code):
    """Test 163 Finance"""
    print("\n" + "="*60)
    print("163 FINANCE TEST")
    print("="*60)
    
    # 163 provides CSV-style financial data
    url = f"http://quotes.money.163.com/service/zycwzb_{stock_code}.html"
    
    try:
        resp = requests.get(url, timeout=10)
        print(f"Status: {resp.status_code}")
        
        if resp.status_code == 200:
            # Save sample
            with open(f"163_financials_{stock_code}.csv", "w", encoding='utf-8') as f:
                f.write(resp.text[:5000])
            print(f"Saved sample to 163_financials_{stock_code}.csv")
            return True
    except Exception as e:
        print(f"Error: {e}")
        
    return False

if __name__ == "__main__":
    stock_code = "600519"
    
    results = {
        "East Money": test_eastmoney_api(stock_code),
        "Sina Finance": test_sina_finance(stock_code),
        "163 Finance": test_163_finance(stock_code)
    }
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for source, success in results.items():
        status = "[OK]" if success else "[FAIL]"
        print(f"{status} {source}")
