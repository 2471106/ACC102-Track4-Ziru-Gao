"""
Financial Performance Dashboard - ACC102 Mini Assignment
Student Name: Ziru Gao
Student ID: 2471106
Date: 2026.4.18

An interactive dashboard for analyzing company financial performance.
I chose Alpha Vantage API because it provides comprehensive financial data
and is accessible for students.
"""

import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv
import os
import time
import warnings

warnings.filterwarnings('ignore')

# Load environment variables
load_dotenv()

# ============================================================================
# CONSTANTS - Configuration parameters for the dashboard
# ============================================================================

# Performance thresholds for evaluation
# I set these based on general market expectations
GROWTH_THRESHOLD_EXCELLENT = 0.20  # 20% growth
GROWTH_THRESHOLD_GOOD = 0.10       # 10% growth
GROWTH_THRESHOLD_FAIR = 0.05       # 5% growth

PROFITABILITY_THRESHOLD_EXCELLENT = 0.15  # 15% margin
PROFITABILITY_THRESHOLD_GOOD = 0.10       # 10% margin
PROFITABILITY_THRESHOLD_FAIR = 0.05       # 5% margin

EFFICIENCY_THRESHOLD_EXCELLENT = 1.5  # Asset turnover
EFFICIENCY_THRESHOLD_GOOD = 1.0
EFFICIENCY_THRESHOLD_FAIR = 0.5

# Company list - I chose these 5 companies because they represent
# different sectors and are well-known for their financial performance
COMPANIES = {
    'AMZN': 'Amazon.com Inc. (E-commerce & Cloud)',
    'TSLA': 'Tesla Inc. (Electric Vehicles)',
    'NVDA': 'NVIDIA Corp. (Semiconductors)',
    'META': 'Meta Platforms Inc. (Social Media)',
    'V': 'Visa Inc. (Financial Services)'
}

# Industry peer groups for comparison
# I defined these based on similar business models
PEER_GROUPS = {
    'AMZN': ['Technology', 'Retail'],
    'TSLA': ['Automotive', 'Technology'],
    'NVDA': ['Technology', 'Semiconductors'],
    'META': ['Technology', 'Social Media'],
    'V': ['Financial Services', 'Payments']
}

# API configuration
# Alpha Vantage free tier: 25 requests per day, 5 per minute
API_RATE_LIMIT_DELAY = 12

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def api_delay() -> None:
    """
    Pause execution to avoid hitting API rate limits.
    
    Alpha Vantage free tier allows 5 calls per minute and 25 calls per day.
    I learned this is necessary after getting blocked several times.
    
    Returns:
        None
    """
    time.sleep(API_RATE_LIMIT_DELAY)


def calculate_growth_rate(current: float, previous: float) -> Optional[float]:
    """
    Calculate year-over-year growth rate.
    
    Args:
        current: Current period value
        previous: Previous period value
        
    Returns:
        Growth rate as decimal (e.g., 0.15 for 15% growth)
        Returns None if previous value is zero or negative
        
    Example:
        >>> calculate_growth_rate(110, 100)
        0.1
    """
    if previous and previous > 0:
        return (current - previous) / previous
    return None


def evaluate_performance(value: float, excellent: float, good: float, fair: float,
                        higher_better: bool = True) -> Tuple[str, int]:
    """
    Evaluate performance against thresholds.
    
    Args:
        value: The value to evaluate
        excellent: Threshold for excellent performance
        good: Threshold for good performance
        fair: Threshold for fair performance
        higher_better: Whether higher values are better
        
    Returns:
        Tuple of (rating string, score 1-5)
        
    Example:
        >>> evaluate_performance(0.25, 0.20, 0.10, 0.05)
        ('Excellent', 5)
    """
    if higher_better:
        if value >= excellent:
            return ('Excellent', 5)
        elif value >= good:
            return ('Good', 4)
        elif value >= fair:
            return ('Fair', 3)
        elif value > 0:
            return ('Weak', 2)
        else:
            return ('Poor', 1)
    else:
        if value <= excellent:
            return ('Excellent', 5)
        elif value <= good:
            return ('Good', 4)
        elif value <= fair:
            return ('Fair', 3)
        elif value > 0:
            return ('Weak', 2)
        else:
            return ('Poor', 1)


def format_billions(value: float) -> str:
    """
    Format large numbers in billions.
    
    Args:
        value: Value in dollars
        
    Returns:
        Formatted string (e.g., "$150.5B")
        
    Example:
        >>> format_billions(150500000000)
        '$150.5B'
    """
    if value >= 1e9:
        return f"${value/1e9:.1f}B"
    elif value >= 1e6:
        return f"${value/1e6:.1f}M"
    else:
        return f"${value:.0f}"


def format_percentage(value: float) -> str:
    """
    Format decimal as percentage.
    
    Args:
        value: Decimal value (e.g., 0.15 for 15%)
        
    Returns:
        Formatted string (e.g., "15.0%")
    """
    return f"{value * 100:.1f}%"

# ============================================================================
# DATA FETCHING FUNCTIONS
# ============================================================================

@st.cache_data(ttl=3600)
def fetch_company_overview(symbol: str, api_key: str) -> Dict:
    """
    Fetch company overview and key metrics from Alpha Vantage.
    
    Args:
        symbol: Stock ticker symbol
        api_key: Alpha Vantage API key
        
    Returns:
        Dictionary with company information and key metrics
        
    Note:
        I cache this for 1 hour to minimize API calls.
    """
    base_url = "https://www.alphavantage.co/query"
    
    params = {
        'function': 'OVERVIEW',
        'symbol': symbol,
        'apikey': api_key
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        data = response.json()
        
        # Check for API errors
        if "Information" in data:
            return {
                'symbol': symbol,
                'error': data['Information']
            }
        
        if "Error Message" in data:
            return {
                'symbol': symbol,
                'error': data['Error Message']
            }
        
        return {
            'symbol': symbol,
            'name': data.get('Name', symbol),
            'sector': data.get('Sector', 'Unknown'),
            'industry': data.get('Industry', 'Unknown'),
            'market_cap': float(data.get('MarketCapitalization', 0)),
            'pe_ratio': float(data.get('PERatio', 0)) if data.get('PERatio') else None,
            'pb_ratio': float(data.get('PriceToBookRatio', 0)) if data.get('PriceToBookRatio') else None,
            'dividend_yield': float(data.get('DividendYield', 0)) if data.get('DividendYield') else None,
            'eps': float(data.get('EPS', 0)) if data.get('EPS') else None,
            'beta': float(data.get('Beta', 0)) if data.get('Beta') else None,
            '52week_high': float(data.get('52WeekHigh', 0)) if data.get('52WeekHigh') else None,
            '52week_low': float(data.get('52WeekLow', 0)) if data.get('52WeekLow') else None,
        }
    except Exception as e:
        return {
            'symbol': symbol,
            'error': str(e)
        }


@st.cache_data(ttl=3600)
def fetch_financial_statements(symbol: str, api_key: str) -> Optional[Dict]:
    """
    Fetch income statement and balance sheet data.
    
    Args:
        symbol: Stock ticker symbol
        api_key: Alpha Vantage API key
        
    Returns:
        Dictionary with financial data for multiple years
        
    Note:
        Each company requires 3 API calls (Overview, Income, Balance).
        With 25 calls/day limit, I can analyze about 8 companies per day.
    """
    base_url = "https://www.alphavantage.co/query"
    
    data = {
        'symbol': symbol,
        'overview': None,
        'years': []
    }
    
    try:
        # Step 1: Get company overview
        overview = fetch_company_overview(symbol, api_key)
        
        if 'error' in overview:
            return None
        
        data['overview'] = overview
        
        # Wait to avoid rate limit
        api_delay()
        
        # Step 2: Get income statement
        params = {
            'function': 'INCOME_STATEMENT',
            'symbol': symbol,
            'apikey': api_key
        }
        
        response = requests.get(base_url, params=params, timeout=10)
        income_data = response.json()
        
        # Check for errors
        if "Information" in income_data:
            st.error(f"Daily limit reached: {income_data['Information']}")
            return None
        
        # Wait again
        api_delay()
        
        # Step 3: Get balance sheet
        params = {
            'function': 'BALANCE_SHEET',
            'symbol': symbol,
            'apikey': api_key
        }
        
        response = requests.get(base_url, params=params, timeout=10)
        balance_data = response.json()
        
        # Check for errors
        if "Information" in balance_data:
            st.error(f"Daily limit reached: {balance_data['Information']}")
            return None
        
        # Step 4: Parse and combine data
        if 'annualReports' in income_data and 'annualReports' in balance_data:
            income_reports = income_data['annualReports']
            balance_reports = balance_data['annualReports']
            
            # Get last 3 years of data
            for i, income in enumerate(income_reports[:3]):
                year = income.get('fiscalDateEnding', '')[:4]
                
                # Find matching balance sheet
                balance = None
                for b in balance_reports:
                    if b.get('fiscalDateEnding', '')[:4] == year:
                        balance = b
                        break
                
                if balance:
                    try:
                        year_data = {
                            'year': int(year),
                            'revenue': float(income.get('totalRevenue', 0)),
                            'gross_profit': float(income.get('grossProfit', 0)),
                            'operating_income': float(income.get('operatingIncome', 0)),
                            'net_income': float(income.get('netIncome', 0)),
                            'total_assets': float(balance.get('totalAssets', 0)),
                            'total_equity': float(balance.get('totalShareholderEquity', 0)),
                            'current_assets': float(balance.get('totalCurrentAssets', 0)),
                            'current_liabilities': float(balance.get('totalCurrentLiabilities', 0)),
                        }
                        
                        # Calculate total liabilities
                        if year_data['total_assets'] and year_data['total_equity']:
                            year_data['total_liabilities'] = (
                                year_data['total_assets'] - year_data['total_equity']
                            )
                        else:
                            year_data['total_liabilities'] = 0
                        
                        data['years'].append(year_data)
                        
                    except (ValueError, TypeError):
                        continue
        
        return data
        
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {str(e)}")
        return None


def calculate_performance_metrics(data: Dict) -> List[Dict]:
    """
    Calculate comprehensive performance metrics.
    
    Args:
        data: Dictionary with financial data
        
    Returns:
        List of dictionaries with calculated metrics for each year
        
    Note:
        I calculate multiple categories of metrics:
        - Profitability: Gross margin, Operating margin, Net margin, ROE, ROA
        - Growth: Revenue growth, Net income growth
        - Efficiency: Asset turnover, Equity multiplier
        - Liquidity: Current ratio
    """
    if not data or not data.get('years'):
        return []
    
    metrics_list = []
    years_data = sorted(data['years'], key=lambda x: x['year'])
    
    for i, year_data in enumerate(years_data):
        metrics = {
            'symbol': data['symbol'],
            'company': data['overview']['name'] if data.get('overview') else data['symbol'],
            'sector': data['overview']['sector'] if data.get('overview') else 'Unknown',
            'year': year_data['year'],
        }
        
        # Profitability metrics
        if year_data['revenue'] > 0:
            metrics['gross_margin'] = year_data['gross_profit'] / year_data['revenue']
            metrics['operating_margin'] = year_data['operating_income'] / year_data['revenue']
            metrics['net_margin'] = year_data['net_income'] / year_data['revenue']
        else:
            metrics['gross_margin'] = None
            metrics['operating_margin'] = None
            metrics['net_margin'] = None
        
        if year_data['total_assets'] > 0:
            metrics['roa'] = year_data['net_income'] / year_data['total_assets']
            metrics['asset_turnover'] = year_data['revenue'] / year_data['total_assets']
        else:
            metrics['roa'] = None
            metrics['asset_turnover'] = None
        
        if year_data['total_equity'] > 0:
            metrics['roe'] = year_data['net_income'] / year_data['total_equity']
            metrics['equity_multiplier'] = year_data['total_assets'] / year_data['total_equity']
        else:
            metrics['roe'] = None
            metrics['equity_multiplier'] = None
        
        # Liquidity metrics
        if year_data['current_liabilities'] > 0:
            metrics['current_ratio'] = year_data['current_assets'] / year_data['current_liabilities']
        else:
            metrics['current_ratio'] = None
        
        # Leverage metrics
        if year_data['total_assets'] > 0:
            metrics['debt_to_assets'] = year_data['total_liabilities'] / year_data['total_assets']
        else:
            metrics['debt_to_assets'] = None
        
        # Growth metrics (compare with previous year)
        if i > 0:
            prev_year = years_data[i-1]
            
            if prev_year['revenue'] > 0:
                metrics['revenue_growth'] = calculate_growth_rate(
                    year_data['revenue'], prev_year['revenue']
                )
            else:
                metrics['revenue_growth'] = None
            
            if prev_year['net_income'] > 0 and year_data['net_income'] > 0:
                metrics['net_income_growth'] = calculate_growth_rate(
                    year_data['net_income'], prev_year['net_income']
                )
            else:
                metrics['net_income_growth'] = None
        else:
            metrics['revenue_growth'] = None
            metrics['net_income_growth'] = None
        
        # Store raw values for display
        metrics['revenue'] = year_data['revenue']
        metrics['net_income'] = year_data['net_income']
        metrics['total_assets'] = year_data['total_assets']
        
        metrics_list.append(metrics)
    
    return metrics_list


def evaluate_company_performance(metrics_list: List[Dict]) -> List[Dict]:
    """
    Evaluate overall company performance with scores.
    
    Args:
        metrics_list: List of calculated metrics
        
    Returns:
        List with added performance scores and ratings
        
    Note:
        I evaluate three dimensions:
        - Profitability (40% weight): How well the company generates profit
        - Growth (30% weight): How fast the company is growing
        - Efficiency (30% weight): How well the company uses its assets
    """
    if not metrics_list:
        return []
    
    evaluated_list = []
    
    for metrics in metrics_list:
        evaluated = metrics.copy()
        
        # Evaluate profitability
        if metrics.get('net_margin'):
            rating, score = evaluate_performance(
                metrics['net_margin'],
                PROFITABILITY_THRESHOLD_EXCELLENT,
                PROFITABILITY_THRESHOLD_GOOD,
                PROFITABILITY_THRESHOLD_FAIR
            )
            evaluated['profitability_rating'] = rating
            evaluated['profitability_score'] = score
        else:
            evaluated['profitability_rating'] = 'N/A'
            evaluated['profitability_score'] = 0
        
        # Evaluate growth
        if metrics.get('revenue_growth'):
            rating, score = evaluate_performance(
                metrics['revenue_growth'],
                GROWTH_THRESHOLD_EXCELLENT,
                GROWTH_THRESHOLD_GOOD,
                GROWTH_THRESHOLD_FAIR
            )
            evaluated['growth_rating'] = rating
            evaluated['growth_score'] = score
        else:
            evaluated['growth_rating'] = 'N/A'
            evaluated['growth_score'] = 0
        
        # Evaluate efficiency
        if metrics.get('asset_turnover'):
            rating, score = evaluate_performance(
                metrics['asset_turnover'],
                EFFICIENCY_THRESHOLD_EXCELLENT,
                EFFICIENCY_THRESHOLD_GOOD,
                EFFICIENCY_THRESHOLD_FAIR
            )
            evaluated['efficiency_rating'] = rating
            evaluated['efficiency_score'] = score
        else:
            evaluated['efficiency_rating'] = 'N/A'
            evaluated['efficiency_score'] = 0
        
        # Calculate overall score (weighted average)
        if (evaluated['profitability_score'] > 0 and 
            evaluated['growth_score'] > 0 and 
            evaluated['efficiency_score'] > 0):
            evaluated['overall_score'] = (
                evaluated['profitability_score'] * 0.40 +
                evaluated['growth_score'] * 0.30 +
                evaluated['efficiency_score'] * 0.30
            )
        else:
            evaluated['overall_score'] = 0
        
        evaluated_list.append(evaluated)
    
    return evaluated_list

# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_revenue_trend_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create revenue trend line chart.
    
    Args:
        df: DataFrame with revenue data
        
    Returns:
        Plotly Figure object
    """
    fig = px.line(
        df.sort_values('year'),
        x='year',
        y='revenue',
        color='company',
        markers=True,
        title='Revenue Trend Analysis',
        labels={'revenue': 'Revenue ($)', 'year': 'Year'}
    )
    
    fig.update_traces(line_width=2, marker_size=8)
    fig.update_layout(hovermode='x unified')
    
    return fig


def create_margin_comparison_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create margin comparison bar chart.
    
    Args:
        df: DataFrame with margin data
        
    Returns:
        Plotly Figure object
    """
    latest_year = df['year'].max()
    latest_data = df[df['year'] == latest_year]
    
    fig = go.Figure()
    
    margins = ['gross_margin', 'operating_margin', 'net_margin']
    margin_names = ['Gross Margin', 'Operating Margin', 'Net Margin']
    colors = ['#2ecc71', '#3498db', '#e74c3c']
    
    for margin, name, color in zip(margins, margin_names, colors):
        fig.add_trace(go.Bar(
            name=name,
            x=latest_data['company'],
            y=latest_data[margin] * 100,
            marker_color=color,
            text=[f"{v*100:.1f}%" for v in latest_data[margin]],
            textposition='outside'
        ))
    
    fig.update_layout(
        barmode='group',
        title=f'Profitability Margins Comparison ({latest_year})',
        yaxis_title='Margin (%)',
        showlegend=True
    )
    
    return fig


def create_roe_roa_scatter(df: pd.DataFrame) -> go.Figure:
    """
    Create ROE vs ROA scatter plot.
    
    Args:
        df: DataFrame with ROE and ROA data
        
    Returns:
        Plotly Figure object
    """
    latest_year = df['year'].max()
    latest_data = df[df['year'] == latest_year]
    
    fig = px.scatter(
        latest_data,
        x='roa',
        y='roe',
        color='company',
        size='revenue',
        title=f'ROE vs ROA Analysis ({latest_year})',
        labels={'roa': 'Return on Assets (%)', 'roe': 'Return on Equity (%)'},
        hover_data=['company', 'sector']
    )
    
    fig.update_traces(marker=dict(sizemode='diameter', sizeref=1e10))
    fig.update_layout(xaxis_tickformat='.1%', yaxis_tickformat='.1%')
    
    return fig


def create_performance_radar(df: pd.DataFrame) -> go.Figure:
    """
    Create performance radar chart.
    
    Args:
        df: DataFrame with performance scores
        
    Returns:
        Plotly Figure object
    """
    latest_year = df['year'].max()
    latest_data = df[df['year'] == latest_year]
    
    categories = ['Profitability', 'Growth', 'Efficiency']
    
    fig = go.Figure()
    
    for _, row in latest_data.iterrows():
        values = [
            row.get('profitability_score', 0),
            row.get('growth_score', 0),
            row.get('efficiency_score', 0)
        ]
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name=row['company']
        ))
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
        showlegend=True,
        title=f'Performance Radar ({latest_year})'
    )
    
    return fig


def create_growth_comparison_chart(df: pd.DataFrame) -> go.Figure:
    """
    Create growth rate comparison chart.
    
    Args:
        df: DataFrame with growth data
        
    Returns:
        Plotly Figure object
    """
    latest_year = df['year'].max()
    latest_data = df[df['year'] == latest_year]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Revenue Growth',
        x=latest_data['company'],
        y=latest_data['revenue_growth'] * 100,
        marker_color='#3498db',
        text=[f"{v*100:.1f}%" for v in latest_data['revenue_growth']],
        textposition='outside'
    ))
    
    fig.update_layout(
        title=f'Revenue Growth Rate ({latest_year})',
        yaxis_title='Growth Rate (%)',
        showlegend=False
    )
    
    return fig

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """
    Main application function.
    
    This dashboard provides comprehensive financial performance analysis
    for selected companies using Alpha Vantage data.
    """
    
    # Page configuration
    st.set_page_config(
        page_title="Financial Performance Dashboard",
        page_icon="📈",
        layout="wide"
    )
    
    # Initialize session state
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    
    # Title
    st.title("📈 Financial Performance Dashboard")
    st.markdown("*An interactive tool for analyzing company financial performance*")
    
    # API limit warning
    st.warning("""
    ⚠️ **Important**: Alpha Vantage free tier limits to **25 requests per day**.
    
    **Tips:**
    - Each company requires 3 API calls
    - Use multiple API keys for more requests
    - Register with different emails to get more keys
    """)
    
    # Sidebar
    st.sidebar.header("Dashboard Settings")
    
    # Company selection
    selected = st.sidebar.multiselect(
        "Select companies to analyze",
        list(COMPANIES.keys()),
        default=['AMZN', 'TSLA', 'NVDA'],
        format_func=lambda x: COMPANIES[x]
    )
    
    # API Key input
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔑 API Configuration")
    
    env_api_key = os.getenv('ALPHA_VANTAGE_API_KEY', '')
    
    if env_api_key:
        st.sidebar.success("✅ API key loaded from .env file")
        api_key = env_api_key
    else:
        api_key = st.sidebar.text_input(
            "Alpha Vantage API Key",
            type="password",
            help="Get your free API key at: https://www.alphavantage.co/support/#api-key"
        )
        
        if not api_key:
            st.sidebar.warning("⚠️ Please enter your API key")
            st.sidebar.info("""
            **How to get a free API key:**
            1. Visit: https://www.alphavantage.co/support/#api-key
            2. Enter your email
            3. Get instant free access
            """)
            st.stop()
    
    # Analysis button
    if st.button("📊 Analyze Performance", type="primary"):
        if not selected:
            st.error("Please select at least one company")
        else:
            # Calculate API calls needed
            calls_needed = len(selected) * 3
            st.info(f"""
            **API Calls Needed:** {calls_needed}
            **Daily Limit:** 25 requests per API key
            """)
            
            # Fetch data
            all_data = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, symbol in enumerate(selected):
                status_text.text(
                    f"Fetching data for {symbol}... ({i+1}/{len(selected)})"
                )
                progress_bar.progress((i + 1) / len(selected))
                
                data = fetch_financial_statements(symbol, api_key)
                if data:
                    metrics = calculate_performance_metrics(data)
                    if metrics:
                        evaluated = evaluate_company_performance(metrics)
                        if evaluated:
                            all_data.extend(evaluated)
                
                # Wait between requests
                if i < len(selected) - 1:
                    api_delay()
            
            progress_bar.empty()
            status_text.empty()
            
            if not all_data:
                st.error("Failed to fetch data. Please check your API key.")
                st.info("""
                **Common issues:**
                - Invalid API key
                - Daily limit exceeded
                - Network connection issues
                """)
            else:
                st.session_state.df = pd.DataFrame(all_data)
                st.session_state.data_loaded = True
                st.success(f"✅ Successfully loaded data for {len(selected)} companies!")
    
    # Display analysis if data is loaded
    if st.session_state.data_loaded and st.session_state.df is not None:
        df = st.session_state.df
        
        # Key metrics summary
        st.subheader("Performance Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        latest_year = df['year'].max()
        latest_data = df[df['year'] == latest_year]
        
        with col1:
            avg_score = latest_data['overall_score'].mean()
            st.metric("Avg Performance Score", f"{avg_score:.2f}/5.0")
        
        with col2:
            avg_roe = latest_data['roe'].mean() * 100
            st.metric("Avg ROE", f"{avg_roe:.1f}%")
        
        with col3:
            avg_margin = latest_data['net_margin'].mean() * 100
            st.metric("Avg Net Margin", f"{avg_margin:.1f}%")
        
        with col4:
            avg_growth = latest_data['revenue_growth'].mean() * 100
            st.metric("Avg Revenue Growth", f"{avg_growth:.1f}%")
        
        # Tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Performance Scores",
            "📈 Trends",
            "📉 Comparisons",
            "🔍 Detailed Metrics",
            "⚠️ Limitations"
        ])
        
        # Tab 1: Performance Scores
        with tab1:
            st.subheader("Performance Evaluation")
            
            st.info("""
            **Scoring System:**
            - **Profitability (40%)**: Net margin, ROE, ROA
            - **Growth (30%)**: Revenue growth rate
            - **Efficiency (30%)**: Asset turnover
            
            **Rating Scale:**
            - 5 = Excellent, 4 = Good, 3 = Fair, 2 = Weak, 1 = Poor
            """)
            
            # Display scores table
            display_df = latest_data[['company', 'profitability_rating', 'profitability_score',
                                     'growth_rating', 'growth_score',
                                     'efficiency_rating', 'efficiency_score',
                                     'overall_score']].copy()
            
            display_df['overall_score'] = display_df['overall_score'].round(2)
            display_df.columns = ['Company', 'Profitability', 'Profitability Score',
                                 'Growth', 'Growth Score',
                                 'Efficiency', 'Efficiency Score',
                                 'Overall']
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            # Radar chart
            fig = create_performance_radar(df)
            st.plotly_chart(fig, use_container_width=True)
        
        # Tab 2: Trends
        with tab2:
            st.subheader("Financial Trends")
            
            trend_type = st.selectbox(
                "Select trend to analyze:",
                ["Revenue Trend", "Profitability Trend", "ROE/ROA Trend"],
                key='trend_selector'
            )
            
            if trend_type == "Revenue Trend":
                fig = create_revenue_trend_chart(df)
                st.plotly_chart(fig, use_container_width=True)
                
                st.info("""
                **Interpretation:**
                - Upward trend indicates growing business
                - Compare growth rates across companies
                - Look for consistent growth patterns
                """)
            
            elif trend_type == "Profitability Trend":
                # Create profitability trend
                fig = px.line(
                    df.sort_values('year'),
                    x='year',
                    y='net_margin',
                    color='company',
                    markers=True,
                    title='Net Margin Trend',
                    labels={'net_margin': 'Net Margin', 'year': 'Year'}
                )
                fig.update_layout(yaxis_tickformat='.1%')
                st.plotly_chart(fig, use_container_width=True)
                
                st.info("""
                **Interpretation:**
                - Rising margins indicate improving efficiency
                - Declining margins may signal competitive pressure
                """)
            
            else:  # ROE/ROA Trend
                fig = px.line(
                    df.sort_values('year'),
                    x='year',
                    y=['roe', 'roa'],
                    facet_col='company',
                    facet_col_wrap=2,
                    title='ROE and ROA Trends',
                    labels={'value': 'Return', 'year': 'Year'}
                )
                fig.update_layout(yaxis_tickformat='.1%')
                st.plotly_chart(fig, use_container_width=True)
        
        # Tab 3: Comparisons
        with tab3:
            st.subheader("Company Comparisons")
            
            comparison_type = st.selectbox(
                "Select comparison type:",
                ["Profitability Margins", "ROE vs ROA", "Growth Rates"],
                key='comparison_selector'
            )
            
            if comparison_type == "Profitability Margins":
                fig = create_margin_comparison_chart(df)
                st.plotly_chart(fig, use_container_width=True)
                
                st.info("""
                **Margin Analysis:**
                - **Gross Margin**: Production efficiency
                - **Operating Margin**: Operational efficiency
                - **Net Margin**: Overall profitability
                """)
            
            elif comparison_type == "ROE vs ROA":
                fig = create_roe_roa_scatter(df)
                st.plotly_chart(fig, use_container_width=True)
                
                st.info("""
                **Interpretation:**
                - Upper-right: High returns on both equity and assets
                - High ROE + Low ROA: May indicate high leverage
                - Low ROE + High ROA: May indicate low leverage
                """)
            
            else:  # Growth Rates
                fig = create_growth_comparison_chart(df)
                st.plotly_chart(fig, use_container_width=True)
        
        # Tab 4: Detailed Metrics
        with tab4:
            st.subheader("Detailed Financial Metrics")
            
            # Metrics table
            metrics_df = latest_data[['company', 'year', 'revenue', 'net_income',
                                     'gross_margin', 'operating_margin', 'net_margin',
                                     'roe', 'roa', 'asset_turnover',
                                     'current_ratio', 'debt_to_assets']].copy()
            
            # Format values
            metrics_df['revenue'] = metrics_df['revenue'].apply(format_billions)
            metrics_df['net_income'] = metrics_df['net_income'].apply(format_billions)
            
            for col in ['gross_margin', 'operating_margin', 'net_margin', 'roe', 'roa', 'debt_to_assets']:
                metrics_df[col] = (metrics_df[col] * 100).round(1).astype(str) + '%'
            
            metrics_df['asset_turnover'] = metrics_df['asset_turnover'].round(2)
            metrics_df['current_ratio'] = metrics_df['current_ratio'].round(2)
            
            metrics_df.columns = ['Company', 'Year', 'Revenue', 'Net Income',
                                 'Gross Margin', 'Op Margin', 'Net Margin',
                                 'ROE', 'ROA', 'Asset Turnover',
                                 'Current Ratio', 'Debt/Assets']
            
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)
            
            # Metric definitions
            with st.expander("📚 Metric Definitions"):
                st.markdown("""
                **Profitability Metrics:**
                - **Gross Margin** = Gross Profit / Revenue
                - **Operating Margin** = Operating Income / Revenue
                - **Net Margin** = Net Income / Revenue
                - **ROE** = Net Income / Shareholder Equity
                - **ROA** = Net Income / Total Assets
                
                **Efficiency Metrics:**
                - **Asset Turnover** = Revenue / Total Assets
                
                **Liquidity Metrics:**
                - **Current Ratio** = Current Assets / Current Liabilities
                
                **Leverage Metrics:**
                - **Debt-to-Assets** = Total Liabilities / Total Assets
                """)
        
        # Tab 5: Limitations
        with tab5:
            st.subheader("Limitations & Disclaimers")
            
            st.warning("⚠️ **This is NOT investment advice. For educational purposes only.**")
            
            st.markdown("### Data Limitations")
            st.markdown("""
            - **API Limits**: Alpha Vantage free tier allows 25 calls per day
            - **Data Delays**: Financial data may not be real-time
            - **Missing Values**: Some metrics may not be available
            - **Small Sample**: Only analyzing 5 companies
            """)
            
            st.markdown("### Methodology Limitations")
            st.markdown("""
            - **Threshold Choices**: Performance thresholds are based on general guidelines
            - **Weight Assignment**: 40%/30%/30% weights are subjective
            - **No Statistical Tests**: Results are descriptive, not inferential
            - **Simplified Analysis**: Many factors not considered (market conditions, competition, etc.)
            """)
            
            st.markdown("### What I Learned")
            st.markdown("""
            Building this dashboard taught me:
            
            1. **API Integration**: Managing rate limits and error handling
            2. **Financial Analysis**: Understanding different performance metrics
            3. **Data Visualization**: Creating meaningful charts with Plotly
            4. **User Experience**: Designing an intuitive interface
            
            If I had more time, I would:
            - Add more companies for better comparison
            - Include industry benchmarks
            - Add forecasting capabilities
            - Implement more sophisticated analysis
            """)
            
            st.markdown("### AI Disclosure")
            st.info("""
            **AI Tools Used:**
            - Claude (Anthropic) for code suggestions and debugging
            - Used approximately 20-25% of development time
            
            **My Contribution:**
            - Designed the dashboard structure
            - Selected companies and metrics
            - Created the evaluation system
            - Wrote all documentation
            - Tested and refined the application
            
            **Understanding:**
            I confirm I understand how this dashboard works and can explain:
            - How data is fetched and processed
            - How each metric is calculated
            - How the evaluation system works
            - What the limitations are
            """)
        
        # Export
        st.sidebar.markdown("---")
        st.sidebar.subheader("Export Data")
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.sidebar.download_button(
            "📥 Download CSV",
            csv,
            f"performance_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
            "text/csv"
        )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>Financial Performance Dashboard | ACC102 Mini Assignment</p>
        <p style='font-size: 0.9em;'>Built with Python, Streamlit, and Alpha Vantage API</p>
        <p style='font-size: 0.9em;'>⚠️ For educational purposes only. Not investment advice.</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
