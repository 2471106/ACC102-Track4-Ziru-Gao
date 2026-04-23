# Reflection Report: Financial Performance Dashboard

---

## Analytical Problem and Intended Audience

The problem I addressed is: How can investors and students evaluate company financial performance across multiple dimensions? My target users are individual investors wanting to understand company fundamentals beyond stock prices, finance students learning financial statement analysis, and business professionals needing quick company comparisons. This matters because many people look at revenue without understanding performance drivers like profitability, growth, and efficiency.

## Dataset Description and Selection Rationale

I chose Alpha Vantage API because it provides comprehensive financial data for free, perfect for educational projects. I selected 5 major companies from high-growth sectors: Amazon, Tesla, NVIDIA, Meta, and Visa. These represent different business models including e-commerce, automotive, semiconductors, social media, and payments. They show interesting contrasts in balancing growth versus profitability. The data was accessed in April 2026 and includes 3 years of financial statements, allowing trend analysis and year-over-year growth calculations.

## Python Methods Used

I implemented several Python techniques. For data acquisition, I used the requests library to fetch financial data with comprehensive error handling for API failures and rate limits. I added caching with @st.cache_data to minimize API calls and created delays to respect the 5 calls per minute limit. For financial calculations, I computed multiple metric categories: profitability metrics including Gross Margin, Operating Margin, Net Margin, ROE, and ROA; growth metrics including Revenue Growth Rate and Net Income Growth Rate; and efficiency metrics including Asset Turnover. I created a three-dimensional evaluation system scoring companies on Profitability (40%), Growth (30%), and Efficiency (30%), with scores from 1 to 5. For visualization, I used Plotly for interactive charts and built a Streamlit dashboard with session state for data persistence.

## Main Insights and Outputs

The dashboard produces performance scores showing that NVIDIA has high profitability due to strong margins, while Tesla shows high growth but lower profitability, reflecting its growth-first strategy. Trend analysis revealed that Amazon's revenue growth has been consistent but margins remain thin, and NVIDIA's profitability surged recently due to AI chip demand. Company comparisons show that technology companies have higher margins than e-commerce, and Visa has exceptional ROE and ROA due to its asset-light business model. The detailed metrics table displays all calculated metrics for comprehensive analysis.

## Limitations, Reliability Issues, and Possible Improvements

Data limitations include Alpha Vantage's strict 25 daily request limit, severely restricting analysis capacity. Financial data updates quarterly, not real-time. Some companies don't report all metrics, causing gaps. Methodology limitations include threshold choices based on general expectations that may not fit all industries, subjective weight distribution, and no statistical analysis. Reliability concerns include high-growth companies often having low profitability by design, and asset-light businesses naturally showing different profiles than capital-intensive ones. Possible improvements include adding multiple API key support, including more companies, and implementing forecasting capabilities.

## Personal Contribution and Learning

I designed and built the entire dashboard independently, selecting companies, defining the evaluation system, implementing all logic, creating the interface, and writing documentation. I learned technical skills including API integration, financial calculations, and interactive visualization. I gained financial knowledge about performance dimensions and the growth versus profitability trade-off. The main challenges were managing API limits and handling missing data. The biggest lesson was that financial analysis requires both technical ability and domain knowledge to interpret numbers correctly.

---

## AI Usage Declaration

1. AI Tool Used: Skywork AI, Doubao
2. Model/Version: Doubao 3.0, Skywork AI v1.0
3. Purpose of AI Use: Code debugging, API integration guidance, documentation improvement, and text polishing.
4.Example prompt(s) used:
"How do I make sure my Streamlit charts update correctly when I switch between tabs?"
"Can you help me understand how ROE is calculated and what it tells us about a company's performance?"
"Write a short, natural English script for presenting my financial dashboard project."
5. How you used the AI output:
I used AI to understand API response structures, debug specific coding issues, and improve code organization. I verified all code through independent testing, revised content to match my actual implementation, and added my own analysis and insights. AI provided suggestions, but I made all final decisions regarding project design, metric selection, and result interpretation.
6. Student Declaration:
This submission reflects my own understanding
I have disclosed all AI usage
I take responsibility for this submission
7. Student Name: Ziru Gao
Student ID: 2471106
Date: 2026.4.19