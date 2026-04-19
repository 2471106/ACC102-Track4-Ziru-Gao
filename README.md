# Financial Performance Dashboard

## 1. Problem & User
The problem I addressed is: **How can investors and students quickly evaluate and compare the financial performance of major companies?** My target users are individual investors who want to understand company fundamentals and finance students learning financial statement analysis.

## 2. Data
**Source**: Alpha Vantage API (https://www.alphavantage.co/)  
**Access Date**: April 2026  
**Key Fields**:
- Income Statement: Revenue, Gross Profit, Operating Income, Net Income
- Balance Sheet: Total Assets, Current Assets, Current Liabilities, Shareholder Equity
- Company Overview: Market Cap, P/E Ratio, Sector, Industry

**Companies Analyzed**: AMZN (Amazon), TSLA (Tesla), NVDA (NVIDIA), META (Meta Platforms), V (Visa)  
**Time Period**: Most recent 3 years of financial data

## 3. Methods
1. **Data Acquisition**: Fetch financial statements from Alpha Vantage API using `requests` library
2. **Data Processing**: Parse JSON responses, match income statement and balance sheet by year
3. **Metric Calculation**: Calculate 10+ financial metrics including margins, ROE, ROA, growth rates
4. **Performance Evaluation**: Score companies on three dimensions (Profitability 40%, Growth 30%, Efficiency 30%)
5. **Visualization**: Create interactive charts with Plotly (line charts, bar charts, scatter plots, radar charts)
6. **Dashboard**: Build interactive Streamlit interface with session state for data persistence

## 4. Key Findings
- **Performance Varies by Sector**: Technology companies (NVDA, META) show higher margins, while growth companies (TSLA, AMZN) prioritize revenue expansion over profitability
- **Growth vs Profitability Trade-off**: High-growth companies often have lower net margins but stronger revenue growth rates
- **Efficiency Differences**: Asset-light businesses (V, META) show higher asset turnover compared to capital-intensive companies (TSLA, AMZN)
- **ROE vs ROA Relationship**: Companies with high ROE but low ROA may be using leverage to boost returns
- **Consistency Matters**: Companies with stable performance across years tend to have higher overall scores

## 5. How to run
### Prerequisites
- Python 3.11 or higher
- Alpha Vantage API key (free at https://www.alphavantage.co/support/#api-key)

### Installation Steps

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/financial-performance-dashboard.git
cd financial-performance-dashboard

# 2. Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your API key
echo "ALPHA_VANTAGE_API_KEY=your_api_key_here" > .env

# 5. Run the Streamlit app
streamlit run app.py
```

The app will open in your browser at http://localhost:8501

**Note**: Alpha Vantage free tier allows 25 requests per day. Each company requires 3 API calls.

## 6. Product link / Demo

**Live Demo**: [Streamlit App Link](https://your-streamlit-app-url.streamlit.app)  
**Demo Video**: [1-3 minute walkthrough](https://your-video-link)  
**GitHub Repository**: https://github.com/yourusername/financial-performance-dashboard

## 7. Limitations & next steps

### Limitations

**Data Limitations**:
- Alpha Vantage free tier limits to 25 API requests per day
- Financial data may not be real-time (quarterly updates)
- Only 3 years of historical data available
- Some companies may not report all metrics

**Methodology Limitations**:
- Performance thresholds are based on general guidelines, not industry-specific benchmarks
- Weight distribution (40%/30%/30%) is subjective
- No statistical significance testing
- Doesn't account for market conditions, competition, or macroeconomic factors

### Next Steps

**Short-term Improvements**:
- Add industry benchmark data for better context
- Include more companies for peer comparison
- Add export functionality (PDF reports, Excel files)

**Long-term Enhancements**:
- Implement forecasting capabilities using time series models
- Add valuation metrics (P/E, P/B, EV/EBITDA)
- Include cash flow analysis
- Create portfolio tracking feature
- Add support for multiple API keys to bypass rate limits

---

**Note**: This is for educational purposes only. Not investment advice. Always do your own research before making investment decisions.
