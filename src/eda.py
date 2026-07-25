"""
eda.py
------
Exploratory Data Analysis helper functions for Brent oil price time series.
Covers trend visualization, stationarity testing, volatility analysis,
and event overlay plotting.

Author: Birhan Energies Data Science Team
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

# Global plot style
sns.set_theme(style="darkgrid", palette="muted")
FIGURE_SIZE = (14, 5)


# ---------------------------------------------------------------------------
# Visualization helpers
# ---------------------------------------------------------------------------

def plot_price_series(df: pd.DataFrame, events_df: pd.DataFrame = None,
                      price_col: str = "Price", title: str = "Brent Crude Oil Price (USD/barrel)"):
    """
    Plot the full Brent oil price time series with optional event overlays.

    Parameters
    ----------
    df : pd.DataFrame
        Price DataFrame with DatetimeIndex.
    events_df : pd.DataFrame, optional
        Events DataFrame from load_key_events(). If provided, vertical lines
        and labels are added for each event.
    price_col : str
        Name of the price column.
    title : str
        Plot title.
    """
    fig, ax = plt.subplots(figsize=(16, 6))

    ax.plot(df.index, df[price_col], linewidth=0.9, color="#1f77b4", label="Brent Price")
    ax.fill_between(df.index, df[price_col], alpha=0.1, color="#1f77b4")

    if events_df is not None:
        # Filter events to the date range in the data
        mask = (events_df["date"] >= df.index.min()) & (events_df["date"] <= df.index.max())
        relevant = events_df[mask]

        colors = {
            "Geopolitical Conflict": "#e74c3c",
            "OPEC Policy":           "#2ecc71",
            "Economic Shock":        "#9b59b6",
            "Sanctions/Policy":      "#f39c12",
            "Natural Disaster":      "#1abc9c",
            "Market Event":          "#e67e22",
            "Economic/Demand":       "#3498db",
        }

        for _, row in relevant.iterrows():
            color = colors.get(row["category"], "#7f8c8d")
            ax.axvline(x=row["date"], color=color, linewidth=0.8, linestyle="--", alpha=0.7)
            ax.text(
                row["date"], ax.get_ylim()[1] * 0.95,
                row["event"][:22] + "…" if len(row["event"]) > 22 else row["event"],
                rotation=90, fontsize=6, color=color, va="top", alpha=0.85
            )

    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD/barrel)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    plt.tight_layout()
    return fig, ax


def plot_log_returns(df: pd.DataFrame, return_col: str = "LogReturn",
                     title: str = "Brent Oil Daily Log Returns"):
    """
    Plot log returns and a rolling volatility band.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing a 'LogReturn' column (output of compute_log_returns).
    return_col : str
        Name of the log return column.
    title : str
        Plot title.
    """
    fig, axes = plt.subplots(2, 1, figsize=(16, 8), sharex=True)

    # Top panel: log returns
    axes[0].plot(df.index, df[return_col], linewidth=0.6, color="#2c3e50", alpha=0.8)
    axes[0].axhline(0, color="red", linewidth=0.8, linestyle="--")
    axes[0].set_title(title, fontsize=13, fontweight="bold")
    axes[0].set_ylabel("Log Return")

    # Bottom panel: rolling 30-day volatility (std of log returns)
    rolling_vol = df[return_col].rolling(window=30).std()
    axes[1].fill_between(df.index, rolling_vol, alpha=0.5, color="#e74c3c", label="30-day rolling std")
    axes[1].set_title("30-Day Rolling Volatility", fontsize=12)
    axes[1].set_ylabel("Volatility (std)")
    axes[1].set_xlabel("Date")
    axes[1].legend()

    plt.tight_layout()
    return fig, axes


def plot_acf_pacf(series: pd.Series, lags: int = 40, title_prefix: str = ""):
    """
    Plot ACF and PACF side by side for a given time series.

    Parameters
    ----------
    series : pd.Series
        Time series to analyze.
    lags : int
        Number of lags to show.
    title_prefix : str
        Prefix string for subplot titles.
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 4))

    plot_acf(series.dropna(), lags=lags, ax=axes[0], title=f"{title_prefix} ACF")
    plot_pacf(series.dropna(), lags=lags, ax=axes[1], title=f"{title_prefix} PACF", method="ywm")

    plt.tight_layout()
    return fig, axes


def plot_decade_distributions(df: pd.DataFrame, price_col: str = "Price"):
    """
    Plot price distribution per decade as violin plots to show
    how the spread and center have shifted over time.
    """
    df = df.copy()
    df["Decade"] = (df.index.year // 10 * 10).astype(str) + "s"

    fig, ax = plt.subplots(figsize=(12, 5))
    order = sorted(df["Decade"].unique())
    sns.violinplot(data=df, x="Decade", y=price_col, order=order,
                   palette="Set2", inner="quartile", ax=ax)
    ax.set_title("Brent Oil Price Distribution by Decade", fontsize=13, fontweight="bold")
    ax.set_xlabel("Decade")
    ax.set_ylabel("Price (USD/barrel)")
    plt.tight_layout()
    return fig, ax


# ---------------------------------------------------------------------------
# Statistical tests
# ---------------------------------------------------------------------------

def run_adf_test(series: pd.Series, series_name: str = "Series") -> dict:
    """
    Run the Augmented Dickey-Fuller test for stationarity.

    H₀: The series has a unit root (non-stationary).
    H₁: The series is stationary.

    A p-value < 0.05 leads us to reject H₀ (series is stationary).

    Parameters
    ----------
    series : pd.Series
        Time series to test.
    series_name : str
        Label for display purposes.

    Returns
    -------
    dict
        Keys: test_statistic, p_value, n_lags, n_obs, critical_values,
              is_stationary (bool at 5% level), series_name.
    """
    result = adfuller(series.dropna(), autolag="AIC")

    output = {
        "series_name":    series_name,
        "test_statistic": round(result[0], 4),
        "p_value":        round(result[1], 6),
        "n_lags":         result[2],
        "n_obs":          result[3],
        "critical_values": {k: round(v, 4) for k, v in result[4].items()},
        "is_stationary":  result[1] < 0.05,
    }

    # Pretty print to console
    print(f"\n{'='*50}")
    print(f"ADF Test — {series_name}")
    print(f"{'='*50}")
    print(f"  Test Statistic : {output['test_statistic']}")
    print(f"  p-value        : {output['p_value']}")
    print(f"  # Lags Used    : {output['n_lags']}")
    print(f"  Critical Values:")
    for level, val in output["critical_values"].items():
        print(f"    {level}: {val}")
    conclusion = "STATIONARY (reject H₀)" if output["is_stationary"] else "NON-STATIONARY (fail to reject H₀)"
    print(f"  Conclusion     : {conclusion} at 5% significance")

    return output


def compute_rolling_stats(df: pd.DataFrame, price_col: str = "Price",
                           windows: list[int] = [30, 90, 365]) -> pd.DataFrame:
    """
    Compute rolling mean and standard deviation for multiple window sizes.

    Parameters
    ----------
    df : pd.DataFrame
        Price DataFrame with DatetimeIndex.
    price_col : str
        Name of the price column.
    windows : list of int
        Rolling window sizes in days.

    Returns
    -------
    pd.DataFrame
        Original DataFrame with added rolling mean/std columns.
    """
    df = df.copy()
    for w in windows:
        df[f"RollingMean_{w}d"] = df[price_col].rolling(w).mean()
        df[f"RollingStd_{w}d"]  = df[price_col].rolling(w).std()
    return df


def descriptive_stats_by_period(df: pd.DataFrame, price_col: str = "Price") -> pd.DataFrame:
    """
    Return a summary table of descriptive statistics broken down by year.

    Useful for identifying which years had the most extreme prices
    or the highest volatility.
    """
    df = df.copy()
    df["Year"] = df.index.year
    stats = df.groupby("Year")[price_col].agg(
        Mean="mean",
        Median="median",
        Std="std",
        Min="min",
        Max="max",
        Range=lambda x: x.max() - x.min()
    ).round(2)
    return stats
