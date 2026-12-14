
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image
)

from analytics import load_data, get_fund_report, get_portfolio_report


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "05_OUTPUT" / "Consolidated"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#142D4E")
BLUE = colors.HexColor("#2878B5")
LIGHT_BLUE = colors.HexColor("#EAF1F8")
GREY = colors.HexColor("#596579")
LIGHT_GREY = colors.HexColor("#F2F4F7")
WHITE = colors.white


# ==================================================
# FORMATTING
# ==================================================

def fmt(value, decimals=2):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}"


def pct(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:.2%}"


def safe_sum(df, column):

    if df.empty or column not in df.columns:
        return 0.0

    return pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0).sum()


def create_table(data):

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, LIGHT_BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [WHITE, LIGHT_GREY]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    return table


# ==================================================
# GET DATA
# ==================================================

def build_report_data(report_date):

    data = load_data()

    funds = data["funds"]
    portfolios = data["portfolios"]

    fund_rows = []
    portfolio_holdings = []

    # FUNDS

    for _, fund in funds.iterrows():

        fund_id = fund["Fund_ID"]

        try:

            report = get_fund_report(
                fund_id,
                report_date
            )

            metrics = report.get("metrics", {})
            fund_info = report.get("fund", {})

            fund_rows.append({

                "Fund_ID": fund_id,

                "Fund_Name": fund_info.get(
                    "Fund_Name", fund_id
                ),

                "AUM": report.get("aum", np.nan),

                "NAV": report.get("nav", np.nan),

                "MTD": metrics.get("MTD", np.nan),

                "QTD": metrics.get("QTD", np.nan),

                "YTD": metrics.get(
                    "YTD",
                    report.get("ytd_return", np.nan)
                ),

                "1Y": metrics.get(
                    "1Y",
                    report.get("one_year_return", np.nan)
                ),

                "Volatility": metrics.get(
                    "volatility", np.nan
                ),

                "Sharpe": metrics.get(
                    "sharpe", np.nan
                ),

                "Max_Drawdown": metrics.get(
                    "max_drawdown", np.nan
                )

            })

        except Exception as error:

            print("Fund error:", fund_id, error)

    fund_summary = pd.DataFrame(fund_rows)

    # PORTFOLIOS

    for _, portfolio in portfolios.iterrows():

        portfolio_id = portfolio["Portfolio_ID"]

        try:

            report = get_portfolio_report(
                portfolio_id,
                report_date
            )

            holdings = report.get(
                "holdings",
                pd.DataFrame()
            )

            if not holdings.empty:

                holdings = holdings.copy()

                holdings["Portfolio_ID"] = portfolio_id

                portfolio_holdings.append(holdings)

        except Exception as error:

            print("Portfolio error:", portfolio_id, error)

    if portfolio_holdings:

        holdings = pd.concat(
            portfolio_holdings,
            ignore_index=True
        )

    else:

        holdings = pd.DataFrame()

    # BONDS

    bonds = data["bonds"].copy()

    if not bonds.empty:

        bonds["Date"] = pd.to_datetime(
            bonds["Date"],
            errors="coerce"
        )

        bonds = bonds[
            bonds["Date"] <= pd.Timestamp(report_date)
        ]

        bonds = bonds.sort_values("Date")

        bonds = bonds.groupby(
            "Asset_ID"
        ).tail(1)

    # DERIVATIVES

    derivatives = data["derivatives"].copy()

    if not derivatives.empty:

        derivatives["Date"] = pd.to_datetime(
            derivatives["Date"],
            errors="coerce"
        )

        derivatives = derivatives[
            derivatives["Date"] <= pd.Timestamp(report_date)
        ]

        derivatives = derivatives.sort_values("Date")

        derivatives = derivatives.groupby(
            "Derivative_ID"
        ).tail(1)

    return {
        "funds": fund_summary,
        "portfolios": portfolios,
        "holdings": holdings,
        "bonds": bonds,
        "derivatives": derivatives
    }


# ==================================================
# CHARTS
# ==================================================

def create_performance_chart(funds, filename):

    if funds.empty:
        return None

    chart_data = funds.dropna(
        subset=["YTD"]
    ).sort_values("YTD")

    if chart_data.empty:
        return None

    fig, ax = plt.subplots(figsize=(8, 4))

    bar_colors = [
        "#16845B" if x >= 0 else "#C0392B"
        for x in chart_data["YTD"]
    ]

    ax.barh(
        chart_data["Fund_Name"],
        chart_data["YTD"] * 100,
        color=bar_colors
    )

    ax.axvline(0, color="grey", linewidth=0.8)

    ax.set_title(
        "Fund YTD Performance",
        color="#142D4E"
    )

    ax.set_xlabel("Return (%)")

    fig.tight_layout()

    fig.savefig(
        filename,
        dpi=160,
        bbox_inches="tight"
    )

    plt.close(fig)

    return filename


def create_allocation_chart(holdings, filename):

    if holdings.empty:
        return None

    if "Asset_Type" not in holdings.columns:
        return None

    allocation = holdings.groupby(
        "Asset_Type"
    )["Market_Value"].sum()

    if allocation.sum() <= 0:
        return None

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.pie(
        allocation.values,
        labels=allocation.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=[
            "#142D4E",
            "#2878B5",
            "#54A0D3",
            "#8AB9DB",
            "#A9C6D9",
            "#D2DFE8"
        ]
    )

    ax.set_title(
        "Portfolio Asset Allocation",
        color="#142D4E"
    )

    fig.tight_layout()

    fig.savefig(
        filename,
        dpi=160,
        bbox_inches="tight"
    )

    plt.close(fig)

    return filename


# ==================================================
# PDF GENERATOR
# ==================================================

def generate_consolidated_pdf(report_date):

    report_date = pd.Timestamp(report_date).date()

    data = build_report_data(report_date)

    funds = data["funds"]
    holdings = data["holdings"]
    bonds = data["bonds"]
    derivatives = data["derivatives"]

    filename = OUTPUT_DIR / (
        f"Consolidated_Report_"
        f"{report_date.strftime('%Y%m%d')}.pdf"
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CorporateTitle",
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=31,
        textColor=NAVY,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="Section",
        fontName="Helvetica-Bold",
        fontSize=15,
        textColor=NAVY,
        spaceBefore=12,
        spaceAfter=10
    ))

    doc = SimpleDocTemplate(
        str(filename),
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm
    )

    story = []

    chart_dir = OUTPUT_DIR / "charts"
    chart_dir.mkdir(exist_ok=True)

    performance_file = chart_dir / "performance.png"
    allocation_file = chart_dir / "allocation.png"

    # COVER

    story.append(Spacer(1, 35 * mm))

    story.append(Paragraph(
        "INVESTMENT REPORTING SYSTEM",
        styles["Normal"]
    ))

    story.append(Spacer(1, 15 * mm))

    story.append(Paragraph(
        "Consolidated Investment Report",
        styles["CorporateTitle"]
    ))

    story.append(Paragraph(
        "Executive overview of funds and portfolios",
        styles["Normal"]
    ))

    story.append(Spacer(1, 20 * mm))

    story.append(create_table([
        ["REPORTING DATE", "REPORT TYPE"],
        [
            report_date.strftime("%d/%m/%Y"),
            "Consolidated"
        ]
    ]))

    story.append(PageBreak())

    # EXECUTIVE SUMMARY

    story.append(Paragraph(
        "1. Executive Summary",
        styles["Section"]
    ))

    total_aum = safe_sum(funds, "AUM")

    avg_ytd = (
        funds["YTD"].mean()
        if not funds.empty else np.nan
    )

    avg_vol = (
        funds["Volatility"].mean()
        if not funds.empty else np.nan
    )

    story.append(create_table([
        ["INDICATOR", "VALUE"],
        ["Total Fund AUM", fmt(total_aum)],
        ["Number of Funds", str(len(funds))],
        ["Number of Portfolios", str(len(data["portfolios"]))],
        ["Average YTD Return", pct(avg_ytd)],
        ["Average Volatility", pct(avg_vol)],
        ["Number of Bonds", str(len(bonds))],
        ["Number of Derivatives", str(len(derivatives))]
    ]))

    story.append(Spacer(1, 10 * mm))

    story.append(Paragraph(
        "Fund returns are presented individually and are not additive. "
        "All figures are based on the synthetic dataset.",
        styles["Normal"]
    ))

    # FUND PERFORMANCE

    story.append(Paragraph(
        "2. Fund Performance",
        styles["Section"]
    ))

    if not funds.empty:

        table_data = [[
            "Fund",
            "AUM",
            "MTD",
            "QTD",
            "YTD",
            "1Y",
            "Volatility",
            "Sharpe"
        ]]

        for _, row in funds.iterrows():

            table_data.append([
                str(row["Fund_Name"])[:18],
                fmt(row["AUM"], 0),
                pct(row["MTD"]),
                pct(row["QTD"]),
                pct(row["YTD"]),
                pct(row["1Y"]),
                pct(row["Volatility"]),
                fmt(row["Sharpe"])
            ])

        performance_table = Table(
            table_data,
            colWidths=[
                32 * mm,
                20 * mm,
                17 * mm,
                17 * mm,
                17 * mm,
                17 * mm,
                23 * mm,
                14 * mm
            ],
            repeatRows=1
        )

        performance_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("GRID", (0, 0), (-1, -1), 0.3, LIGHT_BLUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [WHITE, LIGHT_GREY])
        ]))

        story.append(performance_table)

    chart = create_performance_chart(
        funds,
        performance_file
    )

    if chart:
        story.append(Spacer(1, 8 * mm))
        story.append(Image(
            str(chart),
            width=165 * mm,
            height=82 * mm
        ))

    # PORTFOLIO ALLOCATION

    story.append(PageBreak())

    story.append(Paragraph(
        "3. Portfolio Composition",
        styles["Section"]
    ))

    if not holdings.empty:

        allocation = holdings.groupby(
            "Asset_Type"
        )["Market_Value"].sum().reset_index()

        total = allocation["Market_Value"].sum()

        allocation_table = [
            ["ASSET CLASS", "MARKET VALUE", "WEIGHT"]
        ]

        for _, row in allocation.iterrows():

            weight = (
                row["Market_Value"] / total
                if total != 0 else np.nan
            )

            allocation_table.append([
                str(row["Asset_Type"]),
                fmt(row["Market_Value"]),
                pct(weight)
            ])

        story.append(create_table(allocation_table))

        chart = create_allocation_chart(
            holdings,
            allocation_file
        )

        if chart:

            story.append(Spacer(1, 10 * mm))

            story.append(Image(
                str(chart),
                width=145 * mm,
                height=95 * mm
            ))

    else:

        story.append(Paragraph(
            "No portfolio holdings available.",
            styles["Normal"]
        ))

    # FIXED INCOME

    story.append(Paragraph(
        "4. Fixed Income",
        styles["Section"]
    ))

    if not bonds.empty:

        story.append(create_table([
            ["INDICATOR", "VALUE"],
            ["Number of Bonds", str(len(bonds))],
            [
                "Average YTM",
                pct(bonds["Yield_To_Maturity"].mean())
            ],
            [
                "Average Duration",
                fmt(bonds["Duration"].mean()) + " years"
            ],
            [
                "Total Market Value",
                fmt(safe_sum(bonds, "Market_Value"))
            ]
        ]))

    else:

        story.append(Paragraph(
            "No bond information available.",
            styles["Normal"]
        ))

    # DERIVATIVES

    story.append(Paragraph(
        "5. Derivatives Exposure",
        styles["Section"]
    ))

    if not derivatives.empty:

        story.append(create_table([
            ["INDICATOR", "VALUE"],
            ["Number of Positions", str(len(derivatives))],
            ["Total Notional", fmt(safe_sum(derivatives, "Notional"))],
            ["Market Value", fmt(safe_sum(derivatives, "Market_Value"))],
            ["Total Exposure", fmt(safe_sum(derivatives, "Exposure"))]
        ]))

    else:

        story.append(Paragraph(
            "No derivatives available.",
            styles["Normal"]
        ))

    # DISCLAIMER

    story.append(PageBreak())

    story.append(Paragraph(
        "6. Methodology and Disclaimer",
        styles["Section"]
    ))

    story.append(Paragraph(
        "This report uses synthetic data for analytical and "
        "educational purposes. It does not represent actual "
        "investment positions or market quotations. Historical "
        "performance does not guarantee future results. "
        "Fund AUM and portfolio holdings are reported separately "
        "to avoid double counting. Derivative notional, market "
        "value and exposure are distinct financial measures.",
        styles["Normal"]
    ))

    # FOOTER

    def footer(canvas, doc):

        canvas.saveState()

        width, height = A4

        canvas.setStrokeColor(LIGHT_BLUE)

        canvas.line(
            17 * mm,
            14 * mm,
            width - 17 * mm,
            14 * mm
        )

        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(GREY)

        canvas.drawString(
            17 * mm,
            9 * mm,
            "INVESTMENT REPORTING | CONFIDENTIAL"
        )

        canvas.drawRightString(
            width - 17 * mm,
            9 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    return filename
