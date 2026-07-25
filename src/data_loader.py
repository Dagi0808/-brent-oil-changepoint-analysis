"""
data_loader.py
--------------
Utility functions for loading and preprocessing the Brent oil price dataset
and the key events CSV.

Author: Birhan Energies Data Science Team
"""

import pandas as pd
import numpy as np
from pathlib import Path


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PRICE_FILE = DATA_DIR / "BrentOilPrices.csv"
EVENTS_FILE = DATA_DIR / "key_events.csv"


# ---------------------------------------------------------------------------
# Price data
# ---------------------------------------------------------------------------

def load_brent_prices(filepath: str | Path = PRICE_FILE) -> pd.DataFrame:
    """
    Load Brent oil price data and return a clean, indexed DataFrame.

    Parameters
    ----------
    filepath : str or Path
        Path to BrentOilPrices.csv.

    Returns
    -------
    pd.DataFrame
        DataFrame with DatetimeIndex and a single 'Price' column (float).

    Notes
    -----
    The raw file uses 'day-month-year' format (e.g. '20-May-87').
    Missing values are forward-filled (weekends/holidays have no trading data).
    """
    df = pd.read_csv(filepath)

    # Normalize column names (strip whitespace, title-case)
    df.columns = df.columns.str.strip()

    # Parse the date column — handles 'day-Mon-YY' and 'day-Mon-YYYY'
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=True)

    # Sort chronologically and set index
    df = df.sort_values("Date").set_index("Date")

    # Ensure Price is numeric; coerce errors to NaN then forward-fill
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["Price"] = df["Price"].ffill()

    return df


def compute_log_returns(df: pd.DataFrame, price_col: str = "Price") -> pd.DataFrame:
    """
    Compute daily log returns: log(P_t) - log(P_{t-1}).

    Log returns are preferred over simple returns because:
    - They are time-additive
    - They better approximate stationarity
    - They are symmetric around zero

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with a price column and DatetimeIndex.
    price_col : str
        Name of the price column.

    Returns
    -------
    pd.DataFrame
        Original DataFrame with an added 'LogReturn' column. The first row
        will be NaN (no prior price) and is dropped.
    """
    df = df.copy()
    df["LogReturn"] = np.log(df[price_col]).diff()
    df = df.dropna(subset=["LogReturn"])
    return df


# ---------------------------------------------------------------------------
# Events data
# ---------------------------------------------------------------------------

def load_key_events(filepath: str | Path = EVENTS_FILE) -> pd.DataFrame:
    """
    Load the curated key events dataset.

    Parameters
    ----------
    filepath : str or Path
        Path to key_events.csv.

    Returns
    -------
    pd.DataFrame
        Events DataFrame with a 'date' column parsed as datetime.
    """
    df = pd.read_csv(filepath)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Quick summary
# ---------------------------------------------------------------------------

def dataset_summary(df: pd.DataFrame) -> dict:
    """
    Return a quick summary dictionary for the price DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Brent price DataFrame (output of load_brent_prices).

    Returns
    -------
    dict
        Keys: start_date, end_date, n_observations, mean_price,
              min_price, max_price, missing_values.
    """
    return {
        "start_date": str(df.index.min().date()),
        "end_date": str(df.index.max().date()),
        "n_observations": len(df),
        "mean_price": round(df["Price"].mean(), 2),
        "min_price": round(df["Price"].min(), 2),
        "max_price": round(df["Price"].max(), 2),
        "missing_values": int(df["Price"].isna().sum()),
    }
