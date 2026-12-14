Investment Reporting Platform
Investment Analytics · Portfolio Management · Financial Reporting

<p align="center">
 <strong>A Python-based platform for investment analytics, portfolio monitoring and automated financial reporting.</strong>
</p>

<p align="center">
 <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" />
 <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" />
 <img src="https://img.shields.io/badge/Pandas-Data%20Analytics-150458?logo=pandas&logoColor=white" />
 <img src="https://img.shields.io/badge/NumPy-Scientific%20Computing-013243?logo=numpy&logoColor=white" />
 <img src="https://img.shields.io/badge/Status-Development-orange" />
</p>

Overview

Investment Reporting Platform is an end-to-end investment analytics and financial reporting application developed in Python.

The platform provides a centralized environment to monitor investment funds, analyze portfolio performance, evaluate investment risk and generate automated financial reports.

Combining financial data processing, portfolio analytics, fixed income calculations and derivatives exposure monitoring, the application transforms structured investment datasets into actionable insights and professional reporting outputs.

Through an interactive Streamlit dashboard, users can explore fund performance, examine portfolio composition and generate individual or consolidated PDF reports for specific reporting dates.

The project simulates the analytical and reporting workflows commonly found in asset management companies and investment operations teams.

Data disclaimer: All datasets are synthetic and created exclusively for educational, analytical and demonstration purposes.
Key Features
1. Investment Fund Analytics
Fund-level performance monitoring.
Historical Net Asset Value (NAV) analysis.
Month-to-Date (MTD), Quarter-to-Date (QTD) and Year-to-Date (YTD) returns.
Annual performance calculations.
Benchmark comparisons.
Assets Under Management (AUM) monitoring.
2. Portfolio Analytics
Portfolio composition and asset allocation.
Asset-level exposure analysis.
Investment concentration monitoring.
Portfolio holdings analysis.
Exposure breakdown by investment category.
3. Risk Analytics
Historical volatility.
Sharpe ratio.
Sortino ratio.
Maximum drawdown.
Risk-adjusted performance indicators.
4. Fixed Income Analytics
Bond market valuation.
Yield to Maturity (YTM).
Modified and effective duration, where available.
Fixed income portfolio analysis.
Bond exposure monitoring.
5. Derivatives Analytics
Derivatives positions monitoring.
Notional exposure calculations.
Market value analysis.
Derivatives portfolio exposure monitoring.
6. Automated Financial Reporting
Individual investment fund reports.
Consolidated investment reports.
Automated PDF generation.
Historical reporting date selection.
Financial tables and graphical visualizations.
Integrated fund, portfolio, fixed income and derivatives reporting.
Technology Stack
Technology	Application
Python	Core programming language
Pandas	Financial data processing and manipulation
NumPy	Numerical and statistical calculations
Streamlit	Interactive analytical dashboard
Matplotlib	Financial charts and visualizations
ReportLab	Automated PDF report generation
CSV	Structured synthetic financial datasets
Git / GitHub	Version control and project management
Project Architecture

The project follows a modular structure, separating financial datasets, analytical logic, dashboard components, reporting functionality and documentation.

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
Core Modules
Module	Responsibility
generar_datos.py	Generates synthetic financial datasets, including funds, benchmarks, prices, holdings, bonds and derivatives.
analytics.py	Core financial data processing engine and fund and portfolio reporting functions.
advanced_analytics.py	Advanced investment performance and risk calculations.
app.py	Interactive Streamlit dashboard and analytical interface.
pdf_generator.py	Individual investment fund PDF report generation.
consolidated_report.py	Consolidated reporting across fund performance, portfolio allocation, fixed income and derivatives.
Installation & Setup
Prerequisites
Python 3.10 or higher.
pip package manager.
Git.
macOS, Windows or Linux.
1. Clone the repository
bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd INVESTMENT_REPORTING
2. Create a virtual environment

macOS / Linux

bash
python3 -m venv .venv
source .venv/bin/activate


Windows

bash
python -m venv .venv
.venv\Scripts\activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Launch the application
bash
streamlit run 02_APP/app.py


The application will automatically open in your default browser.

Automated PDF Reporting

The platform supports both individual fund reporting and consolidated investment reporting.

Consolidated Report Generation

To generate a consolidated PDF report for a specific reporting date:

bash
PYTHONPATH=02_APP python -c "from consolidated_report import generate_consolidated_pdf; print(generate_consolidated_pdf('2025-12-31'))"


The generated PDF report is saved in the project's output directory.

Reporting functionality includes:

Investment fund performance.
Portfolio composition and allocation.
Fixed income positions and analytics.
Derivatives exposure.
Financial tables and graphical visualizations.
Data Architecture

The platform uses a dimensional data model designed to organize financial information and support consistent analytical reporting.

Dimension Tables
Dataset	Description
Dim_Funds	Investment fund reference information.
Dim_Portfolios	Portfolio identification and attributes.
Dim_Assets	Financial instrument reference data.
Dim_Benchmarks	Benchmark reference information.
Dim_Date	Reporting and historical date dimension.
Fact Tables
Dataset	Description
Fact_Prices	Historical asset prices and NAV information.
Fact_Returns	Investment performance observations.
Fact_Benchmarks	Historical benchmark performance.
Fact_Portfolio_Holdings	Portfolio positions and asset allocations.
Fact_Bond_Data	Fixed income instrument information.
Fact_Derivatives	Derivatives positions and exposure information.

This architecture enables the integration of different financial instruments and investment metrics across funds, portfolios and reporting periods.

Documentation

Additional technical and analytical documentation is available in:

text
06_DOCUMENTATION/
└── methodology.md


This document provides further information about the financial methodologies and analytical calculations implemented in the platform.

Disclaimer

This project uses entirely synthetic financial data and does not represent actual investment funds, market quotations, client portfolios or financial positions.

All calculations, analytics and reports are intended exclusively for educational and demonstration purposes.

Nothing contained in this project should be interpreted as investment advice or a recommendation to buy or sell financial instruments.

Author

Investment Analytics & Financial Reporting Project

Focus areas:

Investment Fund Analytics
Portfolio Management
Performance Measurement
Risk Management
Fixed Income Analytics
Derivatives Exposure
Financial Data Processing
Automated Financial Reporting
Python & Business Intelligence

<p align="center">
 <strong>Transforming financial data into investment insights.</strong>
</p>
