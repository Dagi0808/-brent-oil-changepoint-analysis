"""
app.py
------
Flask REST API for the Brent Oil Price Change Point Analysis Dashboard.

Endpoints:
    GET /api/prices          — Historical Brent oil prices (with optional date range)
    GET /api/returns         — Daily log returns
    GET /api/events          — Key geopolitical/economic events
    GET /api/changepoints    — Detected change points from Bayesian model
    GET /api/stats           — Summary statistics

Author: Birhan Energies Data Science Team
"""

import json
import sys
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

# ---------------------------------------------------------------------------
# Path setup — allow importing from project src
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from src.data_loader import load_brent_prices, compute_log_returns, load_key_events

# ---------------------------------------------------------------------------
# App initialization
# ---------------------------------------------------------------------------
app = Flask(__name__)
CORS(app)  # Allow all origins for local development

DATA_DIR = ROOT / "data"

# ---------------------------------------------------------------------------
# Data loading (cached at startup)
# ---------------------------------------------------------------------------

def load_all_data():
    """Load and cache all datasets at server startup."""
    prices_path = DATA_DIR / "BrentOilPrices.csv"
    events_path = DATA_DIR / "key_events.csv"
    cp_path     = DATA_DIR / "changepoint_results.json"

    data = {}

    # Prices
    if prices_path.exists():
        df = load_brent_prices(prices_path)
        df_ret = compute_log_returns(df)
        data["prices"] = df
        data["returns"] = df_ret
    else:
        # Generate synthetic data for demo if real data not present
        dates = pd.date_range("2000-01-01", "2022-09-30", freq="B")
        np.random.seed(42)
        prices = np.cumsum(np.random.randn(len(dates)) * 1.5) + 50
        prices = np.abs(prices) + 20
        df = pd.DataFrame({"Price": prices}, index=dates)
        df.index.name = "Date"
        df_ret = compute_log_returns(df)
        data["prices"] = df
        data["returns"] = df_ret

    # Events
    if events_path.exists():
        data["events"] = load_key_events(events_path)
    else:
        data["events"] = pd.DataFrame(columns=["date","event","category","expected_price_impact","description"])

    # Change point results
    if cp_path.exists():
        with open(cp_path) as f:
            data["changepoints"] = json.load(f)
    else:
        # Placeholder results
        data["changepoints"] = {
            "full_series_changepoint": {
                "date": "2008-10-15",
                "hdi_low": "2008-09-01",
                "hdi_high": "2008-11-30",
                "price_before": 98.5,
                "price_after": 42.3,
                "pct_change": -57.1,
                "mu1": 0.000312,
                "mu2": -0.002145
            },
            "sub_period_changepoints": [
                {"Period": "2008 GFC", "Change Point Date": "2008-10-15",
                 "Price Before ($)": 98.5, "Price After ($)": 42.3, "Change (%)": -57.1},
                {"Period": "2014-2016 OPEC Crash", "Change Point Date": "2014-11-28",
                 "Price Before ($)": 86.2, "Price After ($)": 54.1, "Change (%)": -37.2},
                {"Period": "2020 COVID", "Change Point Date": "2020-03-11",
                 "Price Before ($)": 54.8, "Price After ($)": 24.6, "Change (%)": -55.1},
            ]
        }

    return data


# Load once at startup
_data = load_all_data()


# ---------------------------------------------------------------------------
# Helper: parse date range query params
# ---------------------------------------------------------------------------

def get_date_range(df: pd.DataFrame):
    """Extract and validate start/end date from request query params."""
    start = request.args.get("start")
    end   = request.args.get("end")

    if start:
        try:
            df = df[df.index >= pd.to_datetime(start)]
        except Exception:
            pass
    if end:
        try:
            df = df[df.index <= pd.to_datetime(end)]
        except Exception:
            pass
    return df


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


@app.route("/api/prices", methods=["GET"])
def get_prices():
    """
    Return historical Brent oil price data.

    Query params:
        start (str): ISO date, e.g. 2010-01-01
        end   (str): ISO date, e.g. 2022-09-30
        resample (str): Optional resampling frequency — 'W', 'M', 'Q', 'Y'

    Returns:
        JSON array of {date, price} objects.
    """
    df = get_date_range(_data["prices"])

    resample = request.args.get("resample")
    if resample and resample in ("W", "M", "Q", "Y"):
        df = df["Price"].resample(resample).mean().dropna().to_frame()

    records = [
        {"date": str(idx.date()), "price": round(float(row["Price"]), 2)}
        for idx, row in df.iterrows()
    ]
    return jsonify(records)


@app.route("/api/returns", methods=["GET"])
def get_returns():
    """
    Return daily log returns.

    Query params:
        start, end (str): ISO date range
    """
    df = get_date_range(_data["returns"])
    records = [
        {
            "date":      str(idx.date()),
            "logReturn": round(float(row["LogReturn"]), 6),
            "price":     round(float(row["Price"]), 2)
        }
        for idx, row in df.iterrows()
    ]
    return jsonify(records)


@app.route("/api/events", methods=["GET"])
def get_events():
    """
    Return the key events dataset.

    Query params:
        category (str): Filter by event category
        start, end (str): Filter by date range
    """
    events = _data["events"].copy()

    category = request.args.get("category")
    if category:
        events = events[events["category"].str.lower() == category.lower()]

    start = request.args.get("start")
    end   = request.args.get("end")
    if start:
        events = events[events["date"] >= pd.to_datetime(start)]
    if end:
        events = events[events["date"] <= pd.to_datetime(end)]

    records = [
        {
            "date":                str(row["date"].date()),
            "event":               row["event"],
            "category":            row["category"],
            "expected_price_impact": row["expected_price_impact"],
            "description":         row.get("description", "")
        }
        for _, row in events.iterrows()
    ]
    return jsonify(records)


@app.route("/api/changepoints", methods=["GET"])
def get_changepoints():
    """
    Return Bayesian change point detection results.
    """
    return jsonify(_data["changepoints"])


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """
    Return summary statistics for the price series.

    Query params:
        start, end (str): ISO date range
    """
    df = get_date_range(_data["prices"])

    # Decade breakdown
    df_copy = df.copy()
    df_copy["decade"] = (df_copy.index.year // 10 * 10).astype(str) + "s"
    decade_stats = (
        df_copy.groupby("decade")["Price"]
        .agg(mean="mean", median="median", std="std", min="min", max="max")
        .round(2)
        .reset_index()
        .to_dict("records")
    )

    # Overall
    overall = {
        "start_date":     str(df.index.min().date()),
        "end_date":       str(df.index.max().date()),
        "n_observations": len(df),
        "mean_price":     round(float(df["Price"].mean()), 2),
        "median_price":   round(float(df["Price"].median()), 2),
        "std_price":      round(float(df["Price"].std()), 2),
        "min_price":      round(float(df["Price"].min()), 2),
        "max_price":      round(float(df["Price"].max()), 2),
        "by_decade":      decade_stats,
    }

    return jsonify(overall)


@app.route("/api/volatility", methods=["GET"])
def get_volatility():
    """
    Return rolling volatility (30-day std of log returns).

    Query params:
        start, end (str): ISO date range
        window (int): Rolling window in days (default 30)
    """
    df = get_date_range(_data["returns"])
    window = int(request.args.get("window", 30))

    rolling_vol = df["LogReturn"].rolling(window).std().dropna()
    records = [
        {"date": str(idx.date()), "volatility": round(float(val), 6)}
        for idx, val in rolling_vol.items()
    ]
    return jsonify(records)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import os
    print("Starting Birhan Energies API server...")
    print(f"Data directory: {DATA_DIR}")
    print(f"Prices loaded: {len(_data['prices'])} rows")
    print(f"Events loaded: {len(_data['events'])} rows")
    debug = os.environ.get("FLASK_ENV") != "production"
    port  = int(os.environ.get("PORT", 5000))
    app.run(debug=debug, host="0.0.0.0", port=port)
