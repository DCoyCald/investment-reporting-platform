
import streamlit as st
import pandas as pd
import sys
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "02_APP"))

from analytics import load_data, get_fund_report, get_portfolio_report, format_pct
from pdf_generator import generate_fund_pdf

st.set_page_config(
    page_title="Investment Reporting",
    page_icon="📊",
    layout="wide"
)

# COLORES CORPORATIVOS
NAVY = "#142D4E"
BLUE = "#2878B5"

# DISEÑO Y CONTRASTE
st.markdown("""
<style>
.stApp {
    background-color: #F3F5F8;
    color: #24364B;
}

h1, h2, h3 {
    color: #142D4E !important;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 22px 18px !important;
    border-radius: 12px !important;
    border: 1px solid #D5DEE9 !important;
    box-shadow: 0 3px 8px rgba(20,45,78,0.08);
}

div[data-testid="stMetricLabel"] p {
    color: #52657D !important;
    font-size: 14px !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #142D4E !important;
    font-size: 30px !important;
    font-weight: 800 !important;
}

div[data-testid="stMetricDelta"] {
    font-weight: 700 !important;
}

section[data-testid="stSidebar"] {
    background-color: #142D4E !important;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

.stButton > button {
    background-color: #142D4E !important;
    color: white !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #D5DEE9;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# CARGAR DATOS
@st.cache_data
def get_data():
    return load_data()

try:
    data = get_data()
except Exception as error:
    st.error(f"Error cargando datos: {error}")
    st.stop()


# FUNCIONES
def fund_name(fund_id):
    return data["funds"].loc[
        data["funds"]["Fund_ID"] == fund_id,
        "Fund_Name"
    ].iloc[0]


def portfolio_name(portfolio_id):
    return data["portfolios"].loc[
        data["portfolios"]["Portfolio_ID"] == portfolio_id,
        "Portfolio_Name"
    ].iloc[0]


def header(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.divider()


# MENÚ LATERAL
st.sidebar.title("INVESTMENT")
st.sidebar.subheader("REPORTING SYSTEM")
st.sidebar.caption("ASSET MANAGEMENT ANALYTICS")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Executive Summary",
        "Fund Performance",
        "Portfolio Analysis",
        "Fixed Income",
        "Derivatives",
        "Generate PDF"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Version 2.0 | Synthetic Dataset")


# ==================================================
# 1. EXECUTIVE SUMMARY
# ==================================================

if page == "Executive Summary":

    header(
        "Executive Summary",
        "Investment fund monitoring and performance overview"
    )

    funds = data["funds"]

    fund_id = st.selectbox(
        "Investment Fund",
        funds["Fund_ID"].tolist(),
        format_func=fund_name
    )

    report_date = st.date_input(
        "Reporting Date",
        value=date(2025, 12, 31),
        min_value=date(2022, 1, 1),
        max_value=date(2025, 12, 31)
    )

    report = get_fund_report(fund_id, report_date)
    metrics = report["metrics"]
    currency = report["fund"]["Currency"]

    st.subheader(report["fund"]["Fund_Name"])

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("NAV", f"{report['nav']:,.2f} {currency}")
    c2.metric("YTD RETURN", format_pct(report["ytd_return"]))
    c3.metric("1Y RETURN", format_pct(report["one_year_return"]))
    c4.metric("AUM", f"{report['aum']:,.0f} {currency}")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "VOLATILITY",
        format_pct(metrics.get("volatility", float("nan")))
    )

    c2.metric(
        "SHARPE RATIO",
        f"{metrics.get('sharpe', float('nan')):.2f}"
    )

    c3.metric(
        "MAX DRAWDOWN",
        format_pct(metrics.get("max_drawdown", float("nan")))
    )

    st.divider()

    st.subheader("Historical Performance")
    st.line_chart(report["prices"], color=BLUE, height=350)

    st.subheader("Monthly NAV")
    st.line_chart(report["monthly_prices"], color=BLUE)

    st.subheader("Fund Information")
    st.dataframe(
        pd.DataFrame([report["fund"]]),
        width="stretch",
        hide_index=True
    )


# ==================================================
# 2. FUND PERFORMANCE
# ==================================================

elif page == "Fund Performance":

    header(
        "Fund Performance",
        "Historical returns and risk indicators"
    )

    funds = data["funds"]

    fund_id = st.selectbox(
        "Select Fund",
        funds["Fund_ID"].tolist(),
        format_func=fund_name
    )

    report_date = st.date_input(
        "Reporting Date",
        value=date(2025, 12, 31),
        key="performance_date",
        min_value=date(2022, 1, 1),
        max_value=date(2025, 12, 31)
    )

    report = get_fund_report(fund_id, report_date)
    metrics = report["metrics"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("TOTAL RETURN", format_pct(metrics.get("total_return", float("nan"))))
    c2.metric("YTD RETURN", format_pct(report["ytd_return"]))
    c3.metric("1Y RETURN", format_pct(report["one_year_return"]))
    c4.metric("BENCHMARK YTD", format_pct(report["benchmark_return"]))

    st.divider()

    st.subheader("Historical NAV")
    st.line_chart(report["prices"], color=BLUE, height=400)

    st.subheader("Monthly NAV")
    st.line_chart(report["monthly_prices"], color=BLUE)

    st.subheader("Risk Indicators")

    st.write("Annualized Volatility:", format_pct(metrics.get("volatility", float("nan"))))
    st.write("Sharpe Ratio:", metrics.get("sharpe", "N/A"))
    st.write("Maximum Drawdown:", format_pct(metrics.get("max_drawdown", float("nan"))))


# ==================================================
# 3. PORTFOLIO ANALYSIS
# ==================================================

elif page == "Portfolio Analysis":

    header(
        "Portfolio Analysis",
        "Portfolio composition and asset allocation"
    )

    portfolios = data["portfolios"]

    portfolio_id = st.selectbox(
        "Select Portfolio",
        portfolios["Portfolio_ID"].tolist(),
        format_func=portfolio_name
    )

    report_date = st.date_input(
        "Reporting Date",
        value=date(2025, 12, 31),
        key="portfolio_date"
    )

    report = get_portfolio_report(portfolio_id, report_date)
    holdings = report["holdings"]

    c1, c2 = st.columns(2)

    c1.metric(
        "TOTAL MARKET VALUE",
        f"{holdings['Market_Value'].sum():,.2f} EUR"
    )

    c2.metric(
        "NUMBER OF POSITIONS",
        len(holdings)
    )

    st.divider()

    st.subheader("Asset Allocation")

    allocation = holdings.groupby("Asset_Type")["Market_Value"].sum()

    st.bar_chart(allocation, color=BLUE)

    st.subheader("Portfolio Holdings")

    st.dataframe(
        holdings,
        width="stretch",
        hide_index=True
    )


# ==================================================
# 4. FIXED INCOME
# ==================================================

elif page == "Fixed Income":

    header(
        "Fixed Income Analysis",
        "Bond universe and yield analysis"
    )

    bonds = data["bonds"].copy()

    report_date = st.date_input(
        "Reporting Date",
        value=date(2025, 12, 31),
        key="bond_date"
    )

    bonds["Date"] = pd.to_datetime(bonds["Date"])

    bonds = bonds[bonds["Date"] <= pd.Timestamp(report_date)]

    bonds = bonds.sort_values("Date").groupby("Asset_ID").tail(1)

    if bonds.empty:
        st.warning("No bond data available.")
        st.stop()

    c1, c2, c3 = st.columns(3)

    c1.metric("AVERAGE YTM", format_pct(bonds["Yield_To_Maturity"].mean()))
    c2.metric("AVERAGE DURATION", f"{bonds['Duration'].mean():.2f} years")
    c3.metric("NUMBER OF BONDS", len(bonds))

    st.divider()

    st.subheader("Yield by Bond")

    st.bar_chart(
        bonds.set_index("Asset_ID")["Yield_To_Maturity"],
        color=BLUE
    )

    st.subheader("Bond Positions")

    st.dataframe(bonds, width="stretch", hide_index=True)


# ==================================================
# 5. DERIVATIVES
# ==================================================

elif page == "Derivatives":

    header(
        "Derivatives Exposure",
        "Notional amounts and market exposure"
    )

    derivatives = data["derivatives"].copy()

    report_date = st.date_input(
        "Reporting Date",
        value=date(2025, 12, 31),
        key="derivative_date"
    )

    derivatives["Date"] = pd.to_datetime(derivatives["Date"])

    derivatives = derivatives[
        derivatives["Date"] <= pd.Timestamp(report_date)
    ]

    derivatives = derivatives.sort_values("Date").groupby("Derivative_ID").tail(1)

    if derivatives.empty:
        st.warning("No derivatives available.")
        st.stop()

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL NOTIONAL", f"{derivatives['Notional'].sum():,.0f} EUR")
    c2.metric("NET MARKET VALUE", f"{derivatives['Market_Value'].sum():,.0f} EUR")
    c3.metric("TOTAL EXPOSURE", f"{derivatives['Exposure'].sum():,.0f} EUR")

    st.divider()

    st.subheader("Exposure by Derivative Type")

    exposure = derivatives.groupby("Type")["Notional"].sum()

    st.bar_chart(exposure, color=BLUE)

    st.subheader("Derivative Positions")

    st.dataframe(derivatives, width="stretch", hide_index=True)


# ==================================================
# 6. PDF GENERATOR
# ==================================================

elif page == "Generate PDF":

    header(
        "Investment Report Generator",
        "Create professional PDF investment reports"
    )

    funds = data["funds"]

    fund_id = st.selectbox(
        "Select Investment Fund",
        funds["Fund_ID"].tolist(),
        format_func=fund_name
    )

    report_date = st.date_input(
        "Reference Date",
        value=date(2025, 12, 31),
        min_value=date(2022, 1, 1),
        max_value=date(2025, 12, 31),
        key="pdf_date"
    )

    st.divider()

    st.subheader("Report Configuration")

    c1, c2 = st.columns(2)

    c1.metric("SELECTED FUND", fund_id)
    c2.metric("REFERENCE DATE", report_date.strftime("%d/%m/%Y"))

    if st.button("GENERATE INVESTMENT REPORT", type="primary", width="stretch"):

        try:
            with st.spinner("Generating PDF..."):

                pdf_path = generate_fund_pdf(
                    fund_id,
                    report_date
                )

            st.success("PDF generated successfully!")

            with open(pdf_path, "rb") as pdf:

                st.download_button(
                    "DOWNLOAD PDF REPORT",
                    data=pdf,
                    file_name=pdf_path.name,
                    mime="application/pdf",
                    width="stretch"
                )

            st.info(f"Saved at: {pdf_path}")

        except Exception as error:
            st.error(f"PDF generation error: {error}")


# FOOTER

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#52657D;font-size:11px;padding:10px">
    INVESTMENT REPORTING SYSTEM | SYNTHETIC DATA | VERSION 2.0
    </div>
    """,
    unsafe_allow_html=True
)
