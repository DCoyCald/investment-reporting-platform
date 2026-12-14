
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "01_DATA"

def load_data():
    """Carga las tablas CSV del proyecto."""
    files = {
        "funds": "Dim_Funds.csv",
        "portfolios": "Dim_Portfolios.csv",
        "assets": "Dim_Assets.csv",
        "benchmarks": "Dim_Benchmarks.csv",
        "prices": "Fact_Prices.csv",
        "holdings": "Fact_Portfolio_Holdings.csv",
        "bonds": "Fact_Bond_Data.csv",
        "derivatives": "Fact_Derivatives.csv",
        "benchmark_prices": "Fact_Benchmarks.csv",
        "returns": "Fact_Returns.csv"
    }

    data = {}
    for key, filename in files.items():
        path = DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"No se encuentra: {path}")
        data[key] = pd.read_csv(path)

    for key in ["prices", "holdings", "bonds",
                "derivatives", "benchmark_prices"]:
        data[key]["Date"] = pd.to_datetime(data[key]["Date"])

    data["prices"]["Price"] = pd.to_numeric(
        data["prices"]["Price"], errors="coerce"
    )
    data["prices"]["Daily_Return"] = pd.to_numeric(
        data["prices"]["Daily_Return"], errors="coerce"
    )

    return data


def calculate_metrics(prices, risk_free_rate=0.02):
    """Calcula métricas de rendimiento a partir de precios."""
    prices = prices.dropna().sort_index()

    if len(prices) < 2:
        return {}

    returns = prices.pct_change().dropna()

    if returns.empty:
        return {}

    total_return = prices.iloc[-1] / prices.iloc[0] - 1

    annualized_volatility = (
        returns.std() * np.sqrt(252)
    )

    periods = len(returns)
    annualized_return = (
        (prices.iloc[-1] / prices.iloc[0]) ** (252 / periods) - 1
        if periods > 0 else np.nan
    )

    daily_rf = (1 + risk_free_rate) ** (1 / 252) - 1
    excess_returns = returns - daily_rf

    sharpe = (
        excess_returns.mean() / returns.std() * np.sqrt(252)
        if returns.std() > 0 else np.nan
    )

    running_max = prices.cummax()
    drawdowns = prices / running_max - 1
    max_drawdown = drawdowns.min()

    return {
        "total_return": total_return,
        "annualized_return": annualized_return,
        "volatility": annualized_volatility,
        "sharpe": sharpe,
        "max_drawdown": max_drawdown,
        "observations": len(prices)
    }


def period_return(series, start_date, end_date):
    """Calcula rentabilidad entre dos fechas usando último precio disponible."""
    series = series.dropna().sort_index()
    selected = series.loc[
        (series.index >= start_date) &
        (series.index <= end_date)
    ]

    if len(selected) < 2:
        return np.nan

    return selected.iloc[-1] / selected.iloc[0] - 1


def get_fund_report(fund_id, as_of_date):
    """Prepara los datos de análisis de un fondo."""
    data = load_data()

    funds = data["funds"]
    selected = funds[funds["Fund_ID"] == fund_id]

    if selected.empty:
        raise ValueError(f"Fondo no encontrado: {fund_id}")

    fund = selected.iloc[0].to_dict()
    as_of_date = pd.Timestamp(as_of_date)

    prices = data["prices"]
    prices = prices[
        (prices["Asset_ID"] == fund_id) &
        (prices["Date"] <= as_of_date)
    ].copy()

    prices = prices.sort_values("Date")

    if prices.empty:
        raise ValueError("No hay precios para el fondo en esa fecha.")

    price_series = prices.set_index("Date")["Price"]
    nav = float(prices.iloc[-1]["NAV"] or prices.iloc[-1]["Price"])

    metrics = calculate_metrics(price_series)

    first_date = price_series.index.min()
    ytd_start = pd.Timestamp(year=as_of_date.year, month=1, day=1)
    one_year_start = as_of_date - pd.DateOffset(years=1)

    ytd = period_return(price_series, ytd_start, as_of_date)
    one_year = period_return(price_series, one_year_start, as_of_date)

    # Benchmark asociado al fondo
    benchmark_id = fund.get("Benchmark_ID")
    benchmark_data = data["benchmark_prices"]

    benchmark_data = benchmark_data[
        (benchmark_data["Benchmark_ID"] == benchmark_id) &
        (benchmark_data["Date"] <= as_of_date)
    ].sort_values("Date")

    benchmark_series = (
        benchmark_data.set_index("Date")["Index_Level"]
        if not benchmark_data.empty else pd.Series(dtype=float)
    )

    benchmark_return = (
        period_return(benchmark_series, ytd_start, as_of_date)
        if not benchmark_series.empty else np.nan
    )

    # Evolución histórica mensual
    monthly = price_series.resample("ME").last().dropna()

    # Datos del último registro
    latest = prices.iloc[-1]

    return {
        "fund": fund,
        "as_of_date": as_of_date,
        "nav": nav,
        "aum": float(latest["AUM"]) if pd.notna(latest["AUM"]) else np.nan,
        "management_fee": float(fund["Management_Fee"]),
        "first_date": first_date,
        "metrics": metrics,
        "ytd_return": ytd,
        "one_year_return": one_year,
        "benchmark_return": benchmark_return,
        "benchmark_id": benchmark_id,
        "prices": price_series,
        "monthly_prices": monthly,
        "benchmark_prices": benchmark_series
    }


def get_portfolio_report(portfolio_id, as_of_date):
    """Obtiene composición, bonos y derivados de una cartera."""
    data = load_data()
    as_of_date = pd.Timestamp(as_of_date)

    portfolio = data["portfolios"]
    portfolio = portfolio[
        portfolio["Portfolio_ID"] == portfolio_id
    ]

    if portfolio.empty:
        raise ValueError(f"Cartera no encontrada: {portfolio_id}")

    holdings = data["holdings"]
    holdings = holdings[
        (holdings["Portfolio_ID"] == portfolio_id) &
        (holdings["Date"] <= as_of_date)
    ]

    if holdings.empty:
        raise ValueError("No hay posiciones para esa cartera.")

    latest_date = holdings["Date"].max()
    holdings = holdings[holdings["Date"] == latest_date].copy()

    holdings = holdings.merge(
        data["assets"],
        on="Asset_ID",
        how="left"
    )

    holdings["Weight"] = pd.to_numeric(
        holdings["Weight"], errors="coerce"
    )

    holdings["Market_Value"] = pd.to_numeric(
        holdings["Market_Value"], errors="coerce"
    )

    bonds = data["bonds"]
    bonds = bonds[
        (bonds["Date"] <= as_of_date) &
        (bonds["Asset_ID"].isin(
            holdings.loc[
                holdings["Asset_Type"] == "Bond", "Asset_ID"
            ]
        ))
    ]

    if not bonds.empty:
        bonds = bonds.sort_values("Date").groupby(
            "Asset_ID", as_index=False
        ).tail(1)

    derivatives = data["derivatives"]
    derivatives = derivatives[
        (derivatives["Portfolio_ID"] == portfolio_id) &
        (derivatives["Date"] <= as_of_date)
    ]

    if not derivatives.empty:
        derivatives = derivatives[
            derivatives["Date"] == derivatives["Date"].max()
        ].copy()

    return {
        "portfolio": portfolio.iloc[0].to_dict(),
        "as_of_date": as_of_date,
        "holdings_date": latest_date,
        "holdings": holdings,
        "bonds": bonds,
        "derivatives": derivatives
    }


def format_pct(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:.2%}"


def format_number(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f}"