"""
change_point_model.py
---------------------
Bayesian change point detection model using PyMC.
Detects structural breaks (shifts in mean) in Brent oil price log returns.

Model specification (single change point):
    tau  ~ DiscreteUniform(0, N-1)     -- switch point index
    mu1  ~ Normal(0, 0.05)             -- mean log return before tau
    mu2  ~ Normal(0, 0.05)             -- mean log return after tau
    sigma~ HalfNormal(0.05)            -- shared std deviation
    mu   = switch(tau >= t, mu2, mu1)  -- regime selector
    y    ~ Normal(mu, sigma)           -- likelihood

Author: Birhan Energies Data Science Team
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pymc as pm
import arviz as az


# ---------------------------------------------------------------------------
# Model building
# ---------------------------------------------------------------------------

def build_single_changepoint_model(log_returns: np.ndarray) -> pm.Model:
    """
    Build a single change-point Bayesian model on log returns.

    Parameters
    ----------
    log_returns : np.ndarray
        Array of daily log returns (stationary).

    Returns
    -------
    pm.Model
        Compiled PyMC model (not yet sampled).
    """
    n = len(log_returns)

    with pm.Model() as model:
        # --- Priors ---

        # Switch point: uniform over all valid indices
        tau = pm.DiscreteUniform("tau", lower=0, upper=n - 1)

        # Mean log return before and after the change point
        # Centered near 0 with small std (daily log returns are small)
        mu1 = pm.Normal("mu1", mu=0.0, sigma=0.05)
        mu2 = pm.Normal("mu2", mu=0.0, sigma=0.05)

        # Shared standard deviation (half-normal: must be positive)
        sigma = pm.HalfNormal("sigma", sigma=0.05)

        # --- Switch function ---
        # Select mu1 before tau, mu2 from tau onwards
        idx = np.arange(n)
        mu = pm.math.switch(tau >= idx, mu1, mu2)

        # --- Likelihood ---
        y_obs = pm.Normal("y_obs", mu=mu, sigma=sigma, observed=log_returns)

    return model


# ---------------------------------------------------------------------------
# Sampling
# ---------------------------------------------------------------------------

def run_sampler(model: pm.Model, draws: int = 2000, tune: int = 1000,
                chains: int = 4, target_accept: float = 0.9,
                random_seed: int = 42) -> az.InferenceData:
    """
    Run MCMC sampling on the given PyMC model.

    Parameters
    ----------
    model : pm.Model
        Built PyMC model.
    draws : int
        Number of posterior samples per chain.
    tune : int
        Number of tuning (burn-in) steps per chain.
    chains : int
        Number of independent Markov chains.
    target_accept : float
        Target acceptance probability for NUTS sampler (higher = more conservative).
    random_seed : int
        Seed for reproducibility.

    Returns
    -------
    az.InferenceData
        ArviZ InferenceData object with posterior, sample_stats, etc.
    """
    with model:
        trace = pm.sample(
            draws=draws,
            tune=tune,
            chains=chains,
            target_accept=target_accept,
            random_seed=random_seed,
            progressbar=True,
            return_inferencedata=True,
        )
    return trace


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

def check_convergence(trace: az.InferenceData) -> pd.DataFrame:
    """
    Check MCMC convergence diagnostics.

    Looks for:
    - r_hat close to 1.0 (< 1.01 is ideal; > 1.1 indicates non-convergence)
    - ess_bulk and ess_tail > 400 (effective sample size)

    Parameters
    ----------
    trace : az.InferenceData

    Returns
    -------
    pd.DataFrame
        Summary statistics from ArviZ with convergence flags.
    """
    summary = az.summary(trace, round_to=4)

    # Flag variables that may not have converged
    summary["converged"] = (summary["r_hat"] < 1.01) & (summary["ess_bulk"] > 400)

    print("\n=== Convergence Diagnostics ===")
    print(summary[["mean", "sd", "hdi_3%", "hdi_97%", "r_hat", "ess_bulk", "converged"]])

    n_issues = (~summary["converged"]).sum()
    if n_issues == 0:
        print("\n✓ All parameters converged (r_hat < 1.01, ess_bulk > 400)")
    else:
        print(f"\n⚠ {n_issues} parameter(s) may not have converged — consider increasing draws/tune")

    return summary


# ---------------------------------------------------------------------------
# Interpretation
# ---------------------------------------------------------------------------

def get_changepoint_date(trace: az.InferenceData,
                         date_index: pd.DatetimeIndex) -> dict:
    """
    Extract the most probable change point date from the posterior.

    Parameters
    ----------
    trace : az.InferenceData
        MCMC trace.
    date_index : pd.DatetimeIndex
        Date index of the time series (same length as the data used to fit).

    Returns
    -------
    dict
        Keys: map_index (int), map_date (pd.Timestamp),
              posterior_mean_index (float), hdi_low (int), hdi_high (int).
    """
    tau_samples = trace.posterior["tau"].values.flatten()

    # MAP estimate: most frequent index
    map_idx = int(np.bincount(tau_samples.astype(int)).argmax())

    # HDI
    hdi = az.hdi(trace, var_names=["tau"], hdi_prob=0.94)
    hdi_low  = int(hdi["tau"].values[0])
    hdi_high = int(hdi["tau"].values[1])

    result = {
        "map_index":           map_idx,
        "map_date":            date_index[map_idx],
        "posterior_mean_index": float(np.mean(tau_samples)),
        "hdi_low_index":       hdi_low,
        "hdi_high_index":      hdi_high,
        "hdi_low_date":        date_index[hdi_low],
        "hdi_high_date":       date_index[hdi_high],
    }

    print("\n=== Change Point Estimate ===")
    print(f"  MAP Date         : {result['map_date'].date()}")
    print(f"  94% HDI          : {result['hdi_low_date'].date()} — {result['hdi_high_date'].date()}")

    return result


def quantify_impact(trace: az.InferenceData,
                    price_df: pd.DataFrame,
                    cp_info: dict,
                    price_col: str = "Price") -> dict:
    """
    Quantify the price impact around the detected change point.

    Uses the 30-day window before and after the MAP change point date
    to estimate the mean price shift.

    Parameters
    ----------
    trace : az.InferenceData
        MCMC trace.
    price_df : pd.DataFrame
        Original price DataFrame with DatetimeIndex.
    cp_info : dict
        Output of get_changepoint_date().
    price_col : str
        Name of the price column.

    Returns
    -------
    dict
        Price before/after change point with percentage change.
    """
    cp_date = cp_info["map_date"]

    window = pd.Timedelta(days=30)
    before = price_df.loc[cp_date - window : cp_date][price_col].mean()
    after  = price_df.loc[cp_date : cp_date + window][price_col].mean()
    pct_change = ((after - before) / before) * 100

    # Model parameter posteriors
    mu1_mean = float(trace.posterior["mu1"].values.mean())
    mu2_mean = float(trace.posterior["mu2"].values.mean())

    result = {
        "cp_date":           cp_date,
        "price_before_30d":  round(before, 2),
        "price_after_30d":   round(after, 2),
        "pct_change":        round(pct_change, 2),
        "mu1_posterior_mean": round(mu1_mean, 6),
        "mu2_posterior_mean": round(mu2_mean, 6),
    }

    print("\n=== Impact Quantification ===")
    print(f"  Change Point Date    : {cp_date.date()}")
    print(f"  Avg Price (30d pre)  : ${result['price_before_30d']:.2f}")
    print(f"  Avg Price (30d post) : ${result['price_after_30d']:.2f}")
    print(f"  Price Change         : {result['pct_change']:+.1f}%")
    print(f"  μ₁ (before, log ret) : {result['mu1_posterior_mean']:.6f}")
    print(f"  μ₂ (after,  log ret) : {result['mu2_posterior_mean']:.6f}")

    return result


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_tau_posterior(trace: az.InferenceData,
                       date_index: pd.DatetimeIndex,
                       cp_info: dict):
    """
    Plot the posterior distribution of the change point (tau).

    A sharp, narrow peak indicates high certainty about the change point date.
    """
    tau_samples = trace.posterior["tau"].values.flatten().astype(int)

    fig, ax = plt.subplots(figsize=(14, 4))

    # Convert index samples to dates for x-axis
    date_counts = pd.Series(date_index[tau_samples]).value_counts().sort_index()
    ax.bar(date_counts.index, date_counts.values, width=1.5,
           color="#3498db", alpha=0.7, label="Posterior of τ")

    ax.axvline(cp_info["map_date"], color="red", linewidth=2,
               linestyle="--", label=f"MAP: {cp_info['map_date'].date()}")
    ax.axvspan(cp_info["hdi_low_date"], cp_info["hdi_high_date"],
               alpha=0.15, color="orange", label="94% HDI")

    ax.set_title("Posterior Distribution of Change Point (τ)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Posterior Probability (counts)")
    ax.legend()
    plt.tight_layout()
    return fig, ax


def plot_mu_posteriors(trace: az.InferenceData):
    """
    Plot the posterior distributions of mu1 and mu2 (before/after means).
    """
    fig, ax = plt.subplots(figsize=(10, 4))

    mu1_samples = trace.posterior["mu1"].values.flatten()
    mu2_samples = trace.posterior["mu2"].values.flatten()

    ax.hist(mu1_samples, bins=60, alpha=0.6, color="#3498db",
            label=f"μ₁ (before) — mean: {mu1_samples.mean():.5f}")
    ax.hist(mu2_samples, bins=60, alpha=0.6, color="#e74c3c",
            label=f"μ₂ (after)  — mean: {mu2_samples.mean():.5f}")

    ax.axvline(mu1_samples.mean(), color="#1a5276", linewidth=2, linestyle="--")
    ax.axvline(mu2_samples.mean(), color="#922b21", linewidth=2, linestyle="--")
    ax.axvline(0, color="black", linewidth=1, linestyle="-", alpha=0.5)

    ax.set_title("Posterior Distributions: Mean Log Return Before vs. After Change Point",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Mean Log Return")
    ax.set_ylabel("Frequency")
    ax.legend()
    plt.tight_layout()
    return fig, ax
