
import pandas as pd
import numpy as np


# =====================================================
# ADVANCED FINANCIAL ANALYTICS
# =====================================================

def calculate_returns(prices):
    """Calcula rentabilidades a partir de una serie de precios."""

    prices = pd.Series(prices).dropna().sort_index()

    if len(prices) < 2:
        return pd.Series(dtype=float)

    return prices.pct_change().dropna()


def calculate_period_return(prices, period="YTD"):
    """Calcula rentabilidad de distintos periodos."""

    prices = pd.Series(prices).dropna().sort_index()

    if len(prices) < 2:
        return np.nan

    end_date = prices.index[-1]
    end_value = prices.iloc[-1]

    if period == "YTD":
        start_date = pd.Timestamp(
            year=end_date.year, month=1, day=1
        )
    elif period == "1Y":
        start_date = end_date - pd.DateOffset(years=1)
    elif period == "QTD":
        quarter = (end_date.month - 1) // 3
        start_month = quarter * 3 + 1
        start_date = pd.Timestamp(
            year=end_date.year,
            month=start_month,
            day=1
        )
    elif period == "MTD":
        start_date = pd.Timestamp(
            year=end_date.year,
            month=end_date.month,
            day=1
        )
    else:
        return np.nan

    previous = prices[prices.index < start_date]

    if previous.empty:
        return np.nan

    start_value = previous.iloc[-1]

    if start_value == 0:
        return np.nan

    return end_value / start_value - 1


def calculate_volatility(prices, periods=252):
    """Volatilidad anualizada."""

    returns = calculate_returns(prices)

    if len(returns) < 2:
        return np.nan

    return returns.std() * np.sqrt(periods)


def calculate_sharpe(prices, risk_free_rate=0.02):
    """Ratio Sharpe con tasa libre de riesgo anual."""

    returns = calculate_returns(prices)

    if len(returns) < 2:
        return np.nan

    daily_rf = (1 + risk_free_rate) ** (1 / 252) - 1

    excess_returns = returns - daily_rf

    volatility = excess_returns.std()

    if volatility == 0 or pd.isna(volatility):
        return np.nan

    return (
        excess_returns.mean() / volatility
    ) * np.sqrt(252)


def calculate_sortino(prices, risk_free_rate=0.02):
    """Ratio Sortino."""

    returns = calculate_returns(prices)

    if len(returns) < 2:
        return np.nan

    daily_rf = (1 + risk_free_rate) ** (1 / 252) - 1

    excess = returns - daily_rf

    downside = excess[excess < 0]

    if len(downside) < 2:
        return np.nan

    downside_deviation = np.sqrt(
        (downside ** 2).mean()
    )

    if downside_deviation == 0:
        return np.nan

    return (
        excess.mean() / downside_deviation
    ) * np.sqrt(252)


def calculate_max_drawdown(prices):
    """Máxima caída desde un máximo histórico."""

    prices = pd.Series(prices).dropna()

    if len(prices) < 2:
        return np.nan

    running_max = prices.cummax()

    drawdowns = prices / running_max - 1

    return drawdowns.min()


def calculate_tracking_error(fund_prices, benchmark_prices):
    """Tracking error anualizado."""

    fund_returns = calculate_returns(fund_prices)
    benchmark_returns = calculate_returns(benchmark_prices)

    combined = pd.concat(
        [fund_returns, benchmark_returns],
        axis=1,
        join="inner"
    ).dropna()

    if len(combined) < 2:
        return np.nan

    active_returns = combined.iloc[:, 0] - combined.iloc[:, 1]

    return active_returns.std() * np.sqrt(252)


def calculate_information_ratio(fund_prices, benchmark_prices):
    """Information Ratio anualizado."""

    fund_returns = calculate_returns(fund_prices)
    benchmark_returns = calculate_returns(benchmark_prices)

    combined = pd.concat(
        [fund_returns, benchmark_returns],
        axis=1,
        join="inner"
    ).dropna()

    if len(combined) < 2:
        return np.nan

    active = combined.iloc[:, 0] - combined.iloc[:, 1]

    tracking_error = active.std() * np.sqrt(252)

    if tracking_error == 0 or pd.isna(tracking_error):
        return np.nan

    annualized_active_return = active.mean() * 252

    return annualized_active_return / tracking_error


def calculate_all_metrics(prices, benchmark_prices=None):
    """Calcula el conjunto de métricas financieras."""

    prices = pd.Series(prices).dropna().sort_index()

    if len(prices) < 2:
        return {}

    returns = calculate_returns(prices)

    elapsed_days = (
        prices.index[-1] - prices.index[0]
    ).days

    annualized_return = np.nan

    if elapsed_days > 0 and prices.iloc[0] > 0:
        annualized_return = (
            (prices.iloc[-1] / prices.iloc[0])
            ** (365.25 / elapsed_days)
        ) - 1

    result = {
        "total_return": prices.iloc[-1] / prices.iloc[0] - 1,
        "annualized_return": annualized_return,
        "MTD": calculate_period_return(prices, "MTD"),
        "QTD": calculate_period_return(prices, "QTD"),
        "YTD": calculate_period_return(prices, "YTD"),
        "1Y": calculate_period_return(prices, "1Y"),
        "volatility": calculate_volatility(prices),
        "sharpe": calculate_sharpe(prices),
        "sortino": calculate_sortino(prices),
        "max_drawdown": calculate_max_drawdown(prices)
    }

    if benchmark_prices is not None:
        result["tracking_error"] = calculate_tracking_error(
            prices, benchmark_prices
        )

        result["information_ratio"] = calculate_information_ratio(
            prices, benchmark_prices
        )

    return result


# =====================================================
# PORTFOLIO ANALYSIS
# =====================================================

def calculate_asset_allocation(holdings):

    if holdings.empty:
        return pd.DataFrame()

    allocation = (
        holdings.groupby("Asset_Type")["Market_Value"]
        .sum()
        .reset_index()
    )

    total = allocation["Market_Value"].sum()

    if total != 0:
        allocation["Weight"] = (
            allocation["Market_Value"] / total
        )

    return allocation


def calculate_concentration(holdings):

    if holdings.empty:
        return np.nan

    total = holdings["Market_Value"].sum()

    if total <= 0:
        return np.nan

    weights = holdings["Market_Value"] / total

    return (weights ** 2).sum()


def calculate_top_positions(holdings, n=10):

    if holdings.empty:
        return pd.DataFrame()

    return holdings.sort_values(
        "Market_Value",
        ascending=False
    ).head(n)


# =====================================================
# CONSOLIDATED ANALYSIS
# =====================================================

def consolidate_funds(funds, fund_reports):

    rows = []

    for fund_id, report in fund_reports.items():

        metrics = report.get("metrics", {})
        fund = report.get("fund", {})

        rows.append({
            "Fund_ID": fund_id,
            "Fund_Name": fund.get("Fund_Name", fund_id),
            "AUM": report.get("aum", np.nan),
            "NAV": report.get("nav", np.nan),
            "MTD": metrics.get("MTD", np.nan),
            "QTD": metrics.get("QTD", np.nan),
            "YTD": metrics.get("YTD", np.nan),
            "1Y": metrics.get("1Y", np.nan),
            "Volatility": metrics.get("volatility", np.nan),
            "Sharpe": metrics.get("sharpe", np.nan),
            "Max_Drawdown": metrics.get("max_drawdown", np.nan)
        })

    return pd.DataFrame(rows)


def calculate_consolidated_aum(fund_summary):

    if fund_summary.empty:
        return 0

    return fund_summary["AUM"].sum()


def calculate_consolidated_allocation(portfolio_holdings):

    if portfolio_holdings.empty:
        return pd.DataFrame()

    return calculate_asset_allocation(
        portfolio_holdings
    )


# =====================================================
# FIXED INCOME
# =====================================================

def calculate_bond_summary(bonds):

    if bonds.empty:
        return {}

    return {
        "number_of_bonds": len(bonds),
        "average_ytm": bonds["Yield_To_Maturity"].mean(),
        "average_duration": bonds["Duration"].mean(),
        "total_market_value": (
            bonds["Market_Value"].sum()
            if "Market_Value" in bonds.columns
            else np.nan
        )
    }


# =====================================================
# DERIVATIVES
# =====================================================

def calculate_derivative_summary(derivatives):

    if derivatives.empty:
        return {}

    return {
        "total_notional": derivatives["Notional"].sum(),
        "market_value": derivatives["Market_Value"].sum(),
        "total_exposure": derivatives["Exposure"].sum(),
        "positions": len(derivatives)
    }
