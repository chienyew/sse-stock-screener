"""
SSE Stock Screener - Main Streamlit Application
上交所 A股筛选器
"""
import streamlit as st
import pandas as pd
import sys
from typing import List, Dict

# Import our modules
from config import APP_TITLE, APP_TITLE_EN, APP_ICON, DEFAULT_FILTERS, COLORS
from sse_api_client import SSEApiClient
from data_processor import process_stock_data, filter_stocks
from data_merger import process_stock_data_with_real
from styles import get_custom_css

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_stock_data(max_stocks=None, use_real_data=False) -> List[Dict]:
    """
    Load and process stock data (cached for 1 hour)
    
    Args:
        max_stocks: Maximum number of stocks to load (None for all)
        use_real_data: If True, scrape real financial data (slower but accurate)
    """
    client = SSEApiClient()
    raw_stocks = client.get_all_stocks(max_stocks=max_stocks)
    
    # Process stocks
    if use_real_data:
        # Use batch scraper with caching for real data
        from batch_scraper import BatchFinancialScraper
        scraper = BatchFinancialScraper(cache_hours=24)
        
        stock_codes = [s.get('SECURITY_CODE_A') for s in raw_stocks if s.get('SECURITY_CODE_A')]
        financial_data_map = scraper.get_batch_data(stock_codes, use_cache=True)
        
        processed_stocks = []
        for stock in raw_stocks:
            code = stock.get('SECURITY_CODE_A')
            financial_data = financial_data_map.get(code, {})
            processed = process_stock_data_with_real(stock, financial_data)
            processed_stocks.append(processed)
    else:
        # Use mock data (faster)
        processed_stocks = [process_stock_data(stock, use_real_data=False) for stock in raw_stocks]
    
    return processed_stocks


def main():
    """Main application function"""
    
    # Header
    st.markdown(f"""
    <div class="main-header">
        <h1>{APP_ICON} {APP_TITLE}</h1>
        <p>{APP_TITLE_EN} | Real-time A-Share Stock Analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Real data mode indicator
    st.markdown("""
    <div class="mock-data-warning">
        ✅ 真实数据模式 Real Data Mode: All financial metrics scraped from official SSE sources.
        Stocks without available data show "N/A".
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar filters
    with st.sidebar:
        st.markdown(f"## {APP_ICON} 筛选器 Filters")
        
        st.markdown("---")
        
        # Stock search
        st.markdown("### 🔍 搜索 Search")
        search_query = st.text_input(
            "股票代码或名称",
            placeholder="例如: 600519 或 茅台",
            help="Search by ticker code or company name"
        )
        
        # Real data toggle - DEFAULT TO ON (user wants only real data)
        use_real_data = st.checkbox(
            "使用真实财务数据 Use Real Financial Data",
            value=True,  # Enable by default - only real data
            help="Scrape real P/E, P/B, P/S from SSE (slower but 100% accurate). Unchecking will use fast mock data."
        )
        
        st.markdown("---")
        
        # P/E Ratio filter
        st.markdown("### 📊 市盈率 P/E Ratio")
        pe_range = st.slider(
            "P/E Range",
            min_value=-1000.0,  # Allow negative P/E
            max_value=1000.0,   # Accommodate extreme valuations
            value=(float(DEFAULT_FILTERS['pe_min']), float(DEFAULT_FILTERS['pe_max'])),
            step=5.0,
            help="Filter stocks by Price-to-Earnings ratio"
        )
        
        # P/S Ratio filter
        st.markdown("### 📈 市销率 P/S Ratio")
        ps_range = st.slider(
            "P/S Range",
            min_value=0.0,
            max_value=100.0,  # Increased to accommodate tech stocks
            value=(float(DEFAULT_FILTERS['ps_min']), float(DEFAULT_FILTERS['ps_max'])),
            step=1.0,
            help="Filter stocks by Price-to-Sales ratio"
        )
        
        # P/B Ratio filter
        st.markdown("### 📚 市净率 P/B Ratio")
        pb_range = st.slider(
            "P/B Range",
            min_value=0.0,
            max_value=50.0,
            value=(float(DEFAULT_FILTERS['pb_min']), float(DEFAULT_FILTERS['pb_max'])),
            step=1.0,
            help="Filter stocks by Price-to-Book ratio"
        )
        
        # Net Income filter
        st.markdown("### 💰 净利润 Net Income")
        min_net_income = st.number_input(
            "Minimum (亿元)",
            min_value=-100.0,
            max_value=1000.0,
            value=float(DEFAULT_FILTERS['min_net_income']),
            step=10.0,
            help="Minimum net income in 100M CNY"
        )
        
        st.markdown("---")
        
        # Refresh button
        if st.button("🔄 刷新数据 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        
        # About section
        st.markdown("---")
        st.markdown("""
        ### 关于 About
        **SSE A-Share Screener**
        
        数据来源 Data Source:
        - 上交所官方 API
        - Shanghai Stock Exchange
        
        Created with ❤️ using Streamlit
        """)
    
    # Load data
    with st.spinner("加载股票数据... Loading stock data..."):
        all_stocks = load_stock_data(use_real_data=use_real_data)  # Fetch all stocks with optional real data
    
    # Apply search filter
    if search_query:
        search_lower = search_query.lower()
        all_stocks = [
            s for s in all_stocks
            if search_lower in s['ticker'].lower() or
               search_lower in s['company_name_cn'].lower() or
               search_lower in s['company_name_en'].lower()
        ]
    
    # Apply filters
    filters = {
        'pe_range': pe_range,
        'ps_range': ps_range,
        'pb_range': pb_range,
        'min_income': min_net_income
    }
    
    filtered_stocks = filter_stocks(all_stocks, filters)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{len(filtered_stocks)}</h3>
            <p>符合条件股票 Stocks Found</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        pe_values = [s['pe_ratio'] for s in filtered_stocks if s['pe_ratio'] is not None]
        avg_pe = sum(pe_values) / len(pe_values) if pe_values else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>{avg_pe:.1f}</h3>
            <p>平均市盈率 Avg P/E</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        ps_values = [s['ps_ratio'] for s in filtered_stocks if s['ps_ratio'] is not None]
        avg_ps = sum(ps_values) / len(ps_values) if ps_values else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>{avg_ps:.1f}</h3>
            <p>平均市销率 Avg P/S</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        profitable = len([s for s in filtered_stocks if s['net_income_fy'] is not None and s['net_income_fy'] > 0])
        st.markdown(f"""
        <div class="metric-card">
            <h3>{profitable}</h3>
            <p>盈利公司 Profitable</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Data table
    st.markdown("### 📋 股票列表 Stock List")
    
    if not filtered_stocks:
        st.warning("没有找到符合条件的股票 No stocks match the filter criteria")
    else:
        # Prepare dataframe - show N/A for unavailable real data
        df_data = []
        for stock in filtered_stocks:
            df_data.append({
                "代码 Ticker": stock['ticker'],
                "公司 Company": f"{stock['company_name_cn']}\n{stock['company_name_en']}",
                "价格 Price (¥)": f"¥{stock['price']:.2f}" if stock['price'] is not None else "N/A",
                "市盈率 P/E": f"{stock['pe_ratio']:.1f}" if stock['pe_ratio'] is not None else "N/A",
                "市销率 P/S": f"{stock['ps_ratio']:.1f}" if stock['ps_ratio'] is not None else "N/A",
                "市净率 P/B": f"{stock['pb_ratio']:.1f}" if stock['pb_ratio'] is not None else "N/A",
                "净资产 NTA (亿)": f"{stock['nta']:.0f}" if stock['nta'] is not None else "N/A",
                "营收 Revenue (亿)": f"{stock['revenue_fy']:.0f}" if stock['revenue_fy'] is not None else "N/A",
                "净利润 Net Income (亿)": f"{stock['net_income_fy']:.0f}" if stock['net_income_fy'] is not None else "N/A",
                "5年营收趋势 5Y Revenue": stock['revenue_sparkline'],
                "5年净利趋势 5Y Income": stock['net_income_sparkline'],
                "报告 Report": f"[查看 View]({stock['report_link']})"
            })
        
        df = pd.DataFrame(df_data)
        
        # Display table with custom formatting
        st.dataframe(
            df,
            use_container_width=True,
            height=600,
            column_config={
                "代码 Ticker": st.column_config.TextColumn(width="small"),
                "公司 Company": st.column_config.TextColumn(width="medium"),
                "价格 Price (¥)": st.column_config.TextColumn(width="small"),
                "5年营收趋势 5Y Revenue": st.column_config.TextColumn(width="small"),
                "5年净利趋势 5Y Income": st.column_config.TextColumn(width="small"),
                "报告 Report": st.column_config.LinkColumn(width="small")
            },
            hide_index=True
        )
        
        # Download button
        csv = df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 下载数据 Download CSV",
            data=csv,
            file_name="sse_stocks_filtered.csv",
            mime="text/csv",
            use_container_width=False
        )


if __name__ == "__main__":
    main()
