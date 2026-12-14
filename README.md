Investment Reporting Platform

Python-based Investment Analytics and Automated Financial Reporting

Overview

Investment Reporting Platform is a Python-based application designed to analyze investment funds and portfolios through an interactive dashboard and automated financial reporting.

The project combines financial data processing, investment performance analysis, risk measurement, fixed income analytics and derivatives exposure monitoring.

It provides a centralized reporting environment where users can select investment funds, analyze portfolio information and generate professional PDF reports for specific reporting dates.

All datasets are synthetic and intended exclusively for educational, analytical and demonstration purposes.

Key Features
1. Investment Fund Analytics
Fund-level performance monitoring.
Historical NAV and price analysis.
MTD, QTD, YTD and annual returns.
Benchmark comparisons.
Assets under management (AUM).
2. Portfolio Analytics
Portfolio composition and allocation.
Asset-level exposure analysis.
Investment concentration monitoring.
Portfolio holdings analysis.
3. Risk Analytics
Historical volatility.
Sharpe ratio.
Sortino ratio.
Maximum drawdown.
Risk-adjusted performance indicators.
4. Fixed Income Analytics
Bond market value.
Yield to maturity (YTM).
Modified or effective duration, where available.
Fixed income portfolio analysis.
5. Derivatives Analytics
Derivatives positions.
Notional exposure.
Market value monitoring.
Derivatives exposure analysis.
6. Automated Financial Reporting
Individual investment fund reports.
Consolidated investment reports.
PDF generation.
Historical reporting dates.
Financial tables and graphical visualizations.
Technology Stack
Technology	Purpose
Python	Core programming language
Pandas	Financial data processing
NumPy	Numerical calculations
Streamlit	Interactive dashboard
Matplotlib	Data visualization
ReportLab	PDF report generation
CSV	Synthetic financial datasets
Git / GitHub	Version control and project hosting
Project Structure
text
INVESTMENT_REPORTING/
│
├── 01_DATA/
│   ├── Data_Dictionary.csv
│   ├── Dim_Assets.csv
│   ├── Dim_Benchmarks.csv
│   ├── Dim_Date.csv
│   ├── Dim_Funds.csv
│   ├── Dim_Portfolios.csv
│   ├── Fact_Benchmarks.csv
│   ├── Fact_Bond_Data.csv
│   ├── Fact_Derivatives.csv
│   ├── Fact_Portfolio_Holdings.csv
│   ├── Fact_Prices.csv
│   └── Fact_Returns.csv
│
├── 02_APP/
│   ├── app.py
│   ├── analytics.py
│   ├── advanced_analytics.py
│   ├── pdf_generator.py
│   └── consolidated_report.py
│
├── 04_CHARTS/
│
├── 05_OUTPUT/
│
├── 06_DOCUMENTATION/
│   └── methodology.md
│
├── generar_datos.py
├── requirements.txt
├── .gitignore
└── README.md
Code Documentation
File	Description
generar_datos.py	Generates synthetic investment datasets, including funds, benchmarks, historical prices, portfolio holdings, bonds and derivatives.
analytics.py	Provides the core financial data processing engine and fund and portfolio reporting functions.
advanced_analytics.py	Implements advanced investment performance and risk analytics.
app.py	Provides the interactive Streamlit dashboard for investment analysis.
pdf_generator.py	Generates individual investment reports in PDF format.
consolidated_report.py	Generates consolidated reports covering fund performance, portfolio allocation, fixed income and derivatives exposure.
Installation
Requirements
Python 3.10 or higher.
pip.
macOS, Windows or Linux.
1. Clone the repository
bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd INVESTMENT_REPORTING
2. Create a virtual environment
bash
python3 -m venv .venv
source .venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Launch the application
bash
streamlit run 02_APP/app.py


The application will open in your default browser.

Generating PDF Reports

The application includes individual and consolidated reporting functionality.

Example of consolidated PDF generation:

bash
PYTHONPATH=02_APP python -c "from consolidated_report import generate_consolidated_pdf; print(generate_consolidated_pdf('2025-12-31'))"


Generated reports are stored in the project's output directory.

Data Architecture

The project uses a dimensional data model divided into:

Dimension tables

Funds.
Portfolios.
Assets.
Benchmarks.
Dates.

Fact tables

Historical prices.
Investment returns.
Benchmark performance.
Portfolio holdings.
Bond information.
Derivatives positions.

This structure supports consistent financial analysis across different investment instruments and reporting periods.

Disclaimer

This project uses synthetic financial data and does not represent actual investment funds, market quotations, client portfolios or financial positions.

The analytics and reports are intended for educational and demonstration purposes only. They should not be interpreted as investment recommendations or financial advice.

Author

Investment Analytics & Financial Reporting Project

Skills demonstrated: Python, Financial Analytics, Portfolio Analysis, Risk Management, Data Visualization, Business Intelligence and Automated Reporting.
