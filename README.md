
# Investment Reporting Platform

**Investment Analytics | Portfolio Management | Financial Reporting**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analytics-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Scientific%20Computing-013243?logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-Development-orange)

---

## Overview

Investment Reporting Platform is an end-to-end investment analytics and financial reporting application developed in Python.

The platform provides a centralized environment to monitor investment funds, analyze portfolio performance, evaluate investment risk and generate automated financial reports.

By combining financial data processing, portfolio analytics, fixed income calculations and derivatives exposure monitoring, the application transforms structured investment datasets into meaningful financial insights.

Through an interactive Streamlit dashboard, users can explore fund performance, analyze portfolio composition and generate individual or consolidated PDF reports for specific reporting dates.

The project simulates analytical and reporting workflows commonly found in asset management companies and investment operations teams.

**Data Disclaimer:** All datasets are synthetic and generated exclusively for educational, analytical and demonstration purposes.

---

## Key Features

### 1. Investment Fund Analytics

- Fund-level performance monitoring.
- Historical Net Asset Value (NAV) analysis.
- Month-to-Date (MTD), Quarter-to-Date (QTD) and Year-to-Date (YTD) returns.
- Annual performance calculations.
- Benchmark comparisons.
- Assets Under Management (AUM) monitoring.

### 2. Portfolio Analytics

- Portfolio composition and asset allocation.
- Asset-level exposure analysis.
- Investment concentration monitoring.
- Portfolio holdings analysis.
- Exposure breakdown by investment category.

### 3. Risk Analytics

- Historical volatility.
- Sharpe ratio.
- Sortino ratio.
- Maximum drawdown.
- Risk-adjusted performance indicators.

### 4. Fixed Income Analytics

- Bond market valuation.
- Yield to Maturity (YTM).
- Modified and effective duration, where available.
- Fixed income portfolio analysis.
- Bond exposure monitoring.

### 5. Derivatives Analytics

- Derivatives positions monitoring.
- Notional exposure calculations.
- Market value analysis.
- Derivatives portfolio exposure monitoring.

### 6. Automated Financial Reporting

- Individual investment fund reports.
- Consolidated investment reports.
- Automated PDF generation.
- Historical reporting date selection.
- Financial tables and graphical visualizations.
- Integrated fund, portfolio, fixed income and derivatives reporting.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Financial data processing and manipulation |
| NumPy | Numerical and statistical calculations |
| Streamlit | Interactive analytical dashboard |
| Matplotlib | Financial charts and visualizations |
| ReportLab | Automated PDF report generation |
| CSV | Structured financial datasets |
| Git / GitHub | Version control and project hosting |

---

## Project Structure

The repository is organized into modular components, separating financial datasets, application logic, analytical functionality, reporting outputs and documentation.

### Main Directories

| Directory | Description |
|---|---|
| `01_DATA/` | Synthetic financial datasets covering funds, portfolios, assets, benchmarks, prices, returns, bonds and derivatives. |
| `02_APP/` | Application modules, financial analytics engine, Streamlit dashboard and PDF reporting functionality. |
| `04_CHARTS/` | Financial charts and data visualizations. |
| `05_OUTPUT/` | Generated PDF reports and reporting outputs. |
| `06_DOCUMENTATION/` | Technical documentation and financial calculation methodologies. |

### Root Files

| File | Description |
|---|---|
| `generar_datos.py` | Synthetic financial data generation script. |
| `requirements.txt` | Python dependencies. |
| `.gitignore` | Git configuration and excluded files. |
| `README.md` | Project documentation. |

### Application Modules

Located in `02_APP/`:

| Module | Functionality |
|---|---|
| `app.py` | Interactive Streamlit dashboard. |
| `analytics.py` | Core financial data processing and reporting engine. |
| `advanced_analytics.py` | Advanced investment performance and risk analytics. |
| `pdf_generator.py` | Individual investment fund PDF report generation. |
| `consolidated_report.py` | Consolidated financial reporting across funds, portfolios, fixed income and derivatives. |

---

## Installation & Setup

### Prerequisites

- Python 3.10 or higher.
- pip package manager.
- Git.
- macOS, Windows or Linux.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd INVESTMENT_REPORTING
```

### 2. Create a Virtual Environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Launch the Application

```bash
streamlit run 02_APP/app.py
```

The application will automatically open in your default browser.

---

## Automated PDF Reporting

The platform supports individual fund reporting and consolidated investment reporting.

### Consolidated Report Generation

To generate a consolidated PDF report for a specific reporting date:

```bash
PYTHONPATH=02_APP python -c "from consolidated_report import generate_consolidated_pdf; print(generate_consolidated_pdf('2025-12-31'))"
```

The generated PDF report is saved in the project's output directory.

### Reporting Components

Consolidated reports include:

- Investment fund performance.
- Portfolio composition and allocation.
- Fixed income positions and analytics.
- Derivatives exposure.
- Financial tables and graphical visualizations.

---

## Data Architecture

The platform uses a dimensional data model designed to organize financial information and support consistent analytical reporting.

### Dimension Tables

| Dataset | Description |
|---|---|
| `Dim_Funds` | Investment fund reference information. |
| `Dim_Portfolios` | Portfolio identification and attributes. |
| `Dim_Assets` | Financial instrument reference data. |
| `Dim_Benchmarks` | Benchmark reference information. |
| `Dim_Date` | Historical and reporting date dimension. |

### Fact Tables

| Dataset | Description |
|---|---|
| `Fact_Prices` | Historical asset prices and NAV information. |
| `Fact_Returns` | Investment performance observations. |
| `Fact_Benchmarks` | Historical benchmark performance. |
| `Fact_Portfolio_Holdings` | Portfolio positions and asset allocations. |
| `Fact_Bond_Data` | Fixed income instrument information. |
| `Fact_Derivatives` | Derivatives positions and exposure information. |

This architecture enables the integration of different financial instruments and investment metrics across funds, portfolios and reporting periods.

---

## Documentation

Additional technical and analytical documentation is available in:

`06_DOCUMENTATION/methodology.md`

This document provides further information about the financial methodologies and analytical calculations implemented in the platform.

---

## Disclaimer

This project uses entirely synthetic financial data and does not represent actual investment funds, market quotations, client portfolios or financial positions.

All calculations, analytics and reports are intended exclusively for educational and demonstration purposes.

Nothing contained in this project should be interpreted as investment advice or a recommendation to buy or sell financial instruments.

---

## Author

**Investment Analytics & Financial Reporting Project**

### Areas of Expertise Demonstrated

- Investment Fund Analytics
- Portfolio Management
- Performance Measurement
- Risk Management
- Fixed Income Analytics
- Derivatives Exposure
- Financial Data Processing
- Automated Financial Reporting
- Python & Business Intelligence

---

**Transforming financial data into investment insights.**
