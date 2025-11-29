"""
Custom CSS styles for premium SSE Stock Screener UI
"""
from config import COLORS

def get_custom_css() -> str:
    """Return custom CSS for the Streamlit app"""
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Global styles */
    .stApp {{
        background: linear-gradient(135deg, {COLORS['background']} 0%, #0D1B2A 100%);
        font-family: 'Inter', sans-serif;
    }}
    
    /* Hide Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    
    /* Header styling */
    .main-header {{
        background: linear-gradient(135deg, {COLORS['secondary']} 0%, {COLORS['primary']} 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0, 217, 255, 0.2);
    }}
    
    .main-header h1 {{
        color: white;
        font-weight: 700;
        font-size: 2.5rem;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }}
    
    .main-header p {{
        color: rgba(255,255,255,0.9);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }}
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {{
        background: {COLORS['surface']};
        border-right: 1px solid {COLORS['border']};
    }}
    
    [data-testid="stSidebar"] h2 {{
        color: {COLORS['primary']};
        font-weight: 600;
    }}
    
    /* Filter section */
    .filter-section {{
        background: {COLORS['surface']};
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        border: 1px solid {COLORS['border']};
    }}
    
    /* Data table styling */
    .dataframe {{
        border-radius: 8px;
        overflow: hidden;
    }}
    
    .dataframe thead th {{
        background: linear-gradient(135deg, {COLORS['secondary']} 0%, {COLORS['primary']} 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 12px !important;
        text-align: left !important;
    }}
    
    .dataframe tbody tr:hover {{
        background-color: rgba(0, 217, 255, 0.1) !important;
        transition: all 0.2s ease;
    }}
    
    .dataframe tbody td {{
        padding: 10px !important;
        color: {COLORS['text']} !important;
        border-bottom: 1px solid {COLORS['border']} !important;
    }}
    
    /* Metrics cards */
    .metric-card {{
        background: {COLORS['surface']};
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid {COLORS['primary']};
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }}
    
    .metric-card h3 {{
        color: {COLORS['primary']};
        font-size: 2rem;
        margin: 0;
        font-weight: 700;
    }}
    
    .metric-card p {{
        color: {COLORS['text_secondary']};
        margin-top: 0.5rem;
        font-size: 0.9rem;
    }}
    
    /* Buttons */
    .stButton button {{
        background: linear-gradient(135deg, {COLORS['secondary']} 0%, {COLORS['primary']} 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 217, 255, 0.3);
    }}
    
    .stButton button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 217, 255, 0.4);
    }}
    
    /* Sliders */
    .stSlider {{
        padding: 1rem 0;
    }}
    
    /* Links */
    a {{
        color: {COLORS['primary']};
        text-decoration: none;
        transition: color 0.2s ease;
    }}
    
    a:hover {{
        color: {COLORS['accent']};
    }}
    
    /* Warning badge */
    .mock-data-warning {{
        background: linear-gradient(135deg, #FF6B9D 0%, #C44569 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        font-weight: 500;
        display: inline-block;
        box-shadow: 0 4px 12px rgba(255, 107, 157, 0.3);
    }}
    
    /* Sparkline styling */
    .sparkline {{
        font-family: monospace;
        font-size: 1.1rem;
        letter-spacing: 1px;
        color: {COLORS['primary']};
    }}
    
    /* Loading animation */
    .stSpinner > div {{
        border-top-color: {COLORS['primary']} !important;
    }}
    </style>
    """
