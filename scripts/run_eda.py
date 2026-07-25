"""
run_eda.py
----------
Standalone script to run the full EDA pipeline and save all plots.

Usage:
    python scripts/run_eda.py
    python scripts/run_eda.py --data data/BrentOilPrices.csv

Author: Birhan Energies Data Science Team
"""

import sys
import argparse
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for script mode
import matplotlib.pyplot as plt

from src.data_loader import load_brent_prices, compute_log_returns, load_key_events, dataset_summary
from src.eda import (
    plot_price_series,
    plot_log_returns,
    plot_acf_pacf,
    plot_decade_distributions,
    run_adf_test,
    compute_rolling_stats,
    descriptive_stats_by_period,
)


def main(data_path: str):
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("  Birhan Energies — Brent Oil EDA Pipeline")
    print("=" * 60)

    # --- Load data ---
    print("\n[1/7] Loading data...")
    df = load_brent_prices(data_path)
    events = load_key_events()
    summary = dataset_summary(df)
    print("Dataset Summary:")
    for k, v in summary.items():
        print(f"  {k:20s}: {v}")

    # --- Compute log returns ---
    print("\n[2/7] Computing log returns...")
    df_ret = compute_log_returns(df)
    print(f"  Log return mean : {df_ret['LogReturn'].mean():.6f}")
    print(f"  Log return std  : {df_ret['LogReturn'].std():.6f}")

    # --- Stationarity tests ---
    print("\n[3/7] Stationarity tests (ADF)...")
    run_adf_test(df["Price"], "Raw Price")
    run_adf_test(df_ret["LogReturn"], "Log Returns")

    # --- Plot price series ---
    print("\n[4/7] Plotting price series...")
    fig, _ = plot_price_series(df, events_df=events)
    fig.savefig(output_dir / "price_series_with_events.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: data/price_series_with_events.png")

    # --- Plot log returns ---
    print("\n[5/7] Plotting log returns + volatility...")
    fig, _ = plot_log_returns(df_ret)
    fig.savefig(output_dir / "log_returns_volatility.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: data/log_returns_volatility.png")

    # --- Plot decade distributions ---
    print("\n[6/7] Plotting decade distributions...")
    fig, _ = plot_decade_distributions(df)
    fig.savefig(output_dir / "decade_distributions.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: data/decade_distributions.png")

    # --- ACF/PACF ---
    print("\n[7/7] Plotting ACF/PACF...")
    fig, _ = plot_acf_pacf(df_ret["LogReturn"], lags=40, title_prefix="Log Returns")
    fig.savefig(output_dir / "acf_pacf_returns.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Saved: data/acf_pacf_returns.png")

    # --- Annual stats ---
    print("\nAnnual Statistics (selected years):")
    stats = descriptive_stats_by_period(df)
    key_years = [y for y in [1990, 1998, 2003, 2008, 2014, 2016, 2020, 2022] if y in stats.index]
    print(stats.loc[key_years].to_string())

    print("\n✓ EDA complete. All plots saved to data/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Brent Oil EDA pipeline")
    parser.add_argument(
        "--data",
        default="data/BrentOilPrices.csv",
        help="Path to BrentOilPrices.csv (default: data/BrentOilPrices.csv)"
    )
    args = parser.parse_args()
    main(args.data)
