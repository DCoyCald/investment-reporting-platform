
from pathlib import Path
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak
)

from analytics import get_fund_report, format_pct

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "05_OUTPUT"
CHART_DIR = BASE_DIR / "04_CHARTS"

OUTPUT_DIR.mkdir(exist_ok=True)
CHART_DIR.mkdir(exist_ok=True)

NAVY = colors.HexColor("#142D4E")
BLUE = colors.HexColor("#2878B5")
LIGHT_BLUE = colors.HexColor("#EAF1F8")
GREY = colors.HexColor("#65758B")
LIGHT_GREY = colors.HexColor("#F2F4F7")
GREEN = colors.HexColor("#18845B")


def create_performance_chart(report):
    """Genera gráfico histórico del fondo y benchmark."""

    prices = report["prices"]
    benchmark = report["benchmark_prices"]

    fig, ax = plt.subplots(figsize=(9, 3.5))

    normalized_fund = prices / prices.iloc[0] * 100
    ax.plot(
        normalized_fund.index,
        normalized_fund.values,
        color="#2878B5",
        linewidth=2,
        label="Investment Fund"
    )

    if not benchmark.empty:
        benchmark = benchmark[
            benchmark.index >= prices.index.min()
        ]

        if not benchmark.empty:
            normalized_bm = benchmark / benchmark.iloc[0] * 100
            ax.plot(
                normalized_bm.index,
                normalized_bm.values,
                color="#E29A35",
                linewidth=1.8,
                label="Benchmark"
            )

    ax.set_title(
        "Historical Performance (Base 100)",
        fontsize=12,
        fontweight="bold",
        loc="left"
    )

    ax.set_ylabel("Indexed value")
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()

    chart_path = CHART_DIR / "fund_performance.png"
    fig.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    return chart_path


def create_monthly_chart(report):
    """Genera gráfico de evolución mensual del NAV."""

    monthly = report["monthly_prices"]

    fig, ax = plt.subplots(figsize=(9, 2.8))

    ax.fill_between(
        monthly.index,
        monthly.values,
        color="#2878B5",
        alpha=0.12
    )

    ax.plot(
        monthly.index,
        monthly.values,
        color="#2878B5",
        linewidth=2
    )

    ax.set_title(
        "Monthly NAV Evolution",
        fontsize=12,
        fontweight="bold",
        loc="left"
    )

    ax.grid(alpha=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()

    chart_path = CHART_DIR / "monthly_nav.png"
    fig.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    return chart_path


def add_footer(canvas, doc):
    canvas.saveState()

    width, height = A4

    canvas.setStrokeColor(colors.HexColor("#DCE3EA"))
    canvas.line(18*mm, 15*mm, width-18*mm, 15*mm)

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)

    canvas.drawString(
        18*mm, 10*mm,
        "INVESTMENT REPORTING SYSTEM | SYNTHETIC DATA"
    )

    canvas.drawRightString(
        width-18*mm, 10*mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


def generate_fund_pdf(fund_id, as_of_date):
    """Genera el informe PDF de un fondo."""

    report = get_fund_report(fund_id, as_of_date)
    fund = report["fund"]
    metrics = report["metrics"]

    safe_name = fund["Fund_Name"].replace(" ", "_")
    date_text = report["as_of_date"].strftime("%Y%m%d")

    filename = f"{safe_name}_{date_text}.pdf"
    pdf_path = OUTPUT_DIR / filename

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=18*mm,
        leftMargin=18*mm,
        topMargin=17*mm,
        bottomMargin=22*mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=28,
        textColor=NAVY,
        alignment=TA_LEFT,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="SectionTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=NAVY,
        spaceBefore=12,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=GREY
    ))

    elements = []

    # PORTADA Y ENCABEZADO
    elements.append(Paragraph(
        "INVESTMENT REPORT",
        styles["ReportTitle"]
    ))

    elements.append(Paragraph(
        f"{fund['Fund_Name']} | {report['as_of_date']:%d %B %Y}",
        styles["Heading2"]
    ))

    elements.append(Spacer(1, 5*mm))

    elements.append(Paragraph(
        "FUND OVERVIEW",
        styles["SectionTitle"]
    ))

    overview = [
        ["Fund ID", fund["Fund_ID"],
         "Category", fund["Category"]],
        ["Currency", fund["Currency"],
         "Risk Profile", fund["Risk_Profile"]],
        ["Benchmark", report["benchmark_id"],
         "Management Fee", f"{report['management_fee']:.2%}"]
    ]

    overview_table = Table(
        overview,
        colWidths=[30*mm, 55*mm, 32*mm, 55*mm]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), LIGHT_GREY),
        ("TEXTCOLOR", (0,0), (0,-1), GREY),
        ("TEXTCOLOR", (2,0), (2,-1), GREY),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("FONTNAME", (1,0), (1,-1), "Helvetica-Bold"),
        ("FONTNAME", (3,0), (3,-1), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.4, colors.white),
        ("PADDING", (0,0), (-1,-1), 8)
    ]))

    elements.append(overview_table)

    # KEY PERFORMANCE INDICATORS
    elements.append(Paragraph(
        "KEY PERFORMANCE INDICATORS",
        styles["SectionTitle"]
    ))

    kpis = [
        ["NAV", "YTD Return", "1Y Return", "AUM"],
        [
            f"{report['nav']:,.2f}",
            format_pct(report["ytd_return"]),
            format_pct(report["one_year_return"]),
            f"{report['aum']:,.0f}" if pd.notna(report["aum"]) else "N/A"
        ]
    ]

    kpi_table = Table(
        kpis,
        colWidths=[43*mm, 43*mm, 43*mm, 43*mm],
        rowHeights=[9*mm, 15*mm]
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("BACKGROUND", (0,1), (-1,1), LIGHT_BLUE),
        ("TEXTCOLOR", (0,1), (-1,1), NAVY),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 8),
        ("FONTSIZE", (0,1), (-1,1), 12),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BOX", (0,0), (-1,-1), 0.5, colors.white),
        ("PADDING", (0,0), (-1,-1), 5)
    ]))

    elements.append(kpi_table)

    # HISTORICAL PERFORMANCE
    elements.append(Paragraph(
        "HISTORICAL PERFORMANCE",
        styles["SectionTitle"]
    ))

    chart1 = create_performance_chart(report)

    elements.append(Image(
        str(chart1),
        width=174*mm,
        height=68*mm
    ))

    # RISK ANALYSIS
    elements.append(Paragraph(
        "RISK & RETURN ANALYSIS",
        styles["SectionTitle"]
    ))

    risk_table_data = [
        ["Metric", "Value", "Interpretation"],
        [
            "Annualized Return",
            format_pct(metrics.get("annualized_return", float("nan"))),
            "Annualized historical return"
        ],
        [
            "Annualized Volatility",
            format_pct(metrics.get("volatility", float("nan"))),
            "Annualized standard deviation"
        ],
        [
            "Sharpe Ratio",
            f"{metrics.get('sharpe', float('nan')):.2f}",
            "Excess return per unit of risk"
        ],
        [
            "Maximum Drawdown",
            format_pct(metrics.get("max_drawdown", float("nan"))),
            "Largest historical peak-to-trough decline"
        ],
        [
            "Benchmark YTD",
            format_pct(report["benchmark_return"]),
            "Benchmark year-to-date return"
        ]
    ]

    risk_table = Table(
        risk_table_data,
        colWidths=[48*mm, 30*mm, 94*mm],
        repeatRows=1
    )

    risk_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.white, LIGHT_GREY]),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#DCE3EA")),
        ("PADDING", (0,0), (-1,-1), 7)
    ]))

    elements.append(risk_table)

    elements.append(Spacer(1, 7*mm))

    elements.append(Paragraph(
        "DATA & METHODOLOGY",
        styles["SectionTitle"]
    ))

    elements.append(Paragraph(
        "This report uses synthetic historical market data created "
        "for analytical and demonstration purposes. Returns are "
        "calculated from available daily prices. Volatility and "
        "Sharpe ratio are annualized using 252 trading days. "
        "The Sharpe ratio uses an assumed annual risk-free rate "
        "of 2%. Results are not actual investment performance "
        "and should not be used for investment decisions.",
        styles["SmallText"]
    ))

    doc.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    return pdf_path


if __name__ == "__main__":
    path = generate_fund_pdf("F001", "2025-12-31")
    print("\nPDF GENERADO CORRECTAMENTE")
    print(path)
