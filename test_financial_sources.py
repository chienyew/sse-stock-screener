"""Test different approaches to get financial data from available sources"""
import requests
from bs4 import BeautifulSoup

stock_code = "600000"

print("Testing alternative sources for Revenue/Net Income...\n")

# 1. Test Sina Finance web scraping
print("=" * 60)
print("1. Sina Finance - Financial Summary")
print("=" * 60)
try:
    url = f"http://vip.stock.finance.sina.com.cn/corp/go.php/vFD_FinanceSummary/stockid/{stock_code}.phtml"
    resp = requests.get(url, timeout=10)
    if resp.status_code == 200:
        print(f"Status: {resp.status_code}")
        resp.encoding = 'gb2312'
        soup = BeautifulSoup(resp.text, 'html.parser')
        # Look for tables with financial data
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables")
        if tables:
            # Print first table headings to see structure
            first_table = tables[0]
            headers = [th.get_text().strip() for th in first_table.find_all('th')]
            print(f"First table headers: {headers[:5]}")
except Exception as e:
    print(f"Error: {e}")

# 2. Test NetEase (163) Finance
print("\n" + "=" * 60)
print("2. NetEase (163) Finance - CSV Data")
print("=" * 60)
try:
    url = f"http://quotes.money.163.com/service/zycwzb_{stock_code}.html"
    resp = requests.get(url, timeout=10)
    if resp.status_code == 200:
        print(f"Status: {resp.status_code}")
        lines = resp.text.strip().split('\n')
        if len(lines) >= 2:
            headers = lines[0].split(',')
            print(f"CSV Headers (first 10): {headers[:10]}")
            values = lines[1].split(',')
            print(f"First row values (first 10): {values[:10]}")
            
            # Look for revenue and net income columns
            for i, h in enumerate(headers):
                if '营业收入' in h or '净利润' in h:
                    print(f"Found: {h} = {values[i] if i < len(values) else 'N/A'}")
except Exception as e:
    print(f"Error: {e}")

# 3. Test East Money F10 page (as backup)
print("\n" + "=" * 60)
print("3. East Money F10 - Web Scraping")
print("=" * 60)
try:
    # Try the main financial highlights page
    url = f"http://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/Index?type=web&code=sh{stock_code}"
    resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
    if resp.status_code == 200:
        print(f"Status: {resp.status_code}")
        print(f"Content length: {len(resp.text)} chars")
        # Check if there's JSON data embedded
        if 'revenue' in resp.text.lower() or '营业收入' in resp.text:
            print("Found revenue-related content in page")
    else:
        print(f"Status: {resp.status_code}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("Analysis complete")
