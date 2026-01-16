# Export Transaction Analysis Dashboard

A comprehensive analytics dashboard for analyzing e-commerce export transactions with AI-powered insights.

## 📊 Project Overview

This project provides an end-to-end solution for analyzing export transaction data, including:
- SQL queries for data extraction
- Week-over-week (WoW) analysis
- Contribution to Growth (CTG) calculations
- Interactive Streamlit dashboard
- AI-powered business insights using LLM

## 🚀 Features

### 1. Data Extraction
- **SparkSQL Query**: Extracts 12 weeks of export transaction data
- **Export Definition**: Cross-border transactions (SHIP_FROM_COUNTRY ≠ SHIP_TO_COUNTRY)
- **Filters**: US, UK, Germany as origin countries
- **Top 10 Destinations**: By GMV (Gross Merchandise Value)

### 2. Analysis Engine
- **Week-over-Week Comparison**: Track changes in transactions and GMV
- **CTG Calculation**: Contribution to Growth metrics showing impact of each dimension
- **Dynamic Filtering**: Analyze by country, vertical, shipping program, etc.

### 3. Interactive Dashboard
- **KPI Cards**: Real-time metrics with color-coded changes (green ↑ / red ↓)
- **CTG Analysis Tab**: 
  - Sequential dimension selection
  - Waterfall charts (green for drivers, red for draggers)
  - Mathematical validation
  - Detailed breakdown tables with CSV export
- **AI Insights Tab**:
  - LLM-powered business analysis
  - Key drivers identification
  - Business impact assessment
  - Actionable recommendations

## 📁 Project Structure

```
project_files/
├── src/
│   ├── query_transactions.sql      # SparkSQL export transaction query
│   ├── analysis.py                 # WoW & CTG analysis script
│   └── app_dashboard.py            # Streamlit dashboard
├── data/                           # Data files (not in repo)
│   ├── transactions_sample.csv     # Query results
│   └── ctg_summary.csv            # CTG analysis output
├── llm_chat_boilerplate.py        # LLM integration wrapper
├── sql-test.py                     # SQL query execution utility
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🛠️ Installation

### Prerequisites
- Python 3.10+
- Access to eBay data warehouse
- pychomsky (for AI insights)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/shatsrivastava/shipping.git
cd shipping
```

2. **Install dependencies**
```bash
python -m pip install -r requirements.txt
```

3. **Install pychomsky (for AI insights)**
```bash
python -m pip install pychomsky==0.3.19.dev1 --extra-index-url https://artifactory.corp.ebay.com/artifactory/api/pypi/pypi-coreai/simple
```

4. **Configure database credentials**
Create a `secrets.txt` file (not in repo):
```
UID=your_username
PWD=your_password
```

## 🎯 Usage

### 1. Extract Data

Run the SQL query to extract export transaction data:

```bash
python sql-test.py "placeholder" -f src/query_transactions.sql -o data/transactions_sample.csv
```

### 2. Run Analysis

Generate CTG metrics and identify drivers/draggers:

```bash
python src/analysis.py
```

### 3. Launch Dashboard

Start the interactive Streamlit dashboard:

```bash
streamlit run src/app_dashboard.py
```

Or:

```bash
python -m streamlit run src/app_dashboard.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📖 Key Concepts

### Export Transactions
Transactions where the shipping origin country differs from the destination country (cross-border sales).

### Contribution to Growth (CTG)
```
CTG = (change for dimension value) / (previous period total) × 100
```

This metric shows how much each dimension value contributes to the overall percentage change. The sum of all CTGs equals the total percentage change.

### Week-over-Week (WoW) Analysis
Compares current week metrics to the previous week to identify trends and changes.

## 🤖 AI Insights

The dashboard integrates with Azure OpenAI via pychomsky to provide:
- **Key Drivers Analysis**: What's causing the changes
- **Business Impact**: Implications for the business
- **Recommendations**: Actionable next steps

Configuration:
- Temperature: 0.1 (factual, deterministic)
- Max tokens: 800 (concise responses)

## 📊 Dashboard Guide

### KPI Cards
- **Total Transactions**: Count of export transactions
- **Total GMV (USD)**: Gross merchandise value in USD
- Both show week-over-week percentage change

### CTG Analysis Tab
1. Select week from sidebar
2. Optionally filter by Ship From Country
3. Add dimensions sequentially (VERTICAL, C2C_B2C, etc.)
4. Choose metric (GMV or Transactions)
5. View waterfall chart and detailed breakdown

### AI Insights Tab
1. Configure your analysis in CTG Analysis tab
2. Click "Generate AI Insights"
3. Review AI-generated analysis and recommendations

## 🔧 Configuration

### Query Parameters
- **Time Range**: 12 weeks (configurable in SQL)
- **Origin Countries**: US, UK, Germany
- **Top Destinations**: Top 10 by GMV

### Dashboard Settings
- **Layout**: Wide mode
- **Charts**: Plotly interactive visualizations
- **Export**: CSV download available

## 📝 Example Workflow

1. **Initial Analysis**
   - Select latest week
   - Add VERTICAL dimension
   - Identify which verticals are driving/dragging growth

2. **Drill Down**
   - Add SHIP_TO_COUNTRY dimension
   - See vertical × country combinations
   - Identify specific market opportunities

3. **Generate Insights**
   - Switch to AI Insights tab
   - Generate automated analysis
   - Review recommendations

4. **Export Data**
   - Download detailed CTG breakdown as CSV
   - Share with stakeholders

## 🏗️ Technical Details

### Technologies
- **Backend**: Python, Pandas, NumPy
- **Frontend**: Streamlit
- **Visualization**: Plotly
- **AI**: Azure OpenAI (via pychomsky)
- **Database**: Teradata (via pyodbc)

### Performance
- Handles 60K+ transaction records
- Real-time CTG calculations
- Cached data loading for speed

## 📚 File Descriptions

- **query_transactions.sql**: SparkSQL query for export transactions
- **analysis.py**: Week-over-week and CTG calculation engine
- **app_dashboard.py**: Main Streamlit dashboard application
- **llm_chat_boilerplate.py**: Reusable LLM integration wrapper
- **sql-test.py**: Utility for executing SQL queries
- **requirements.txt**: Python package dependencies

## 🤝 Contributing

This project is maintained by the Data Analytics Team for shipping analytics.

## 📧 Contact

For questions or support, contact the Data Analytics Team.

## 📄 License

Internal eBay use only.

---

**Version**: 1.0  
**Last Updated**: November 2025  
**Author**: Data Analytics Team
