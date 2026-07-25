# Brent Oil Price Change Point Analysis
### Birhan Energies | Data Science Challenge — Week 10/11

> Detecting structural breaks in Brent crude oil prices and associating them with geopolitical and economic events using Bayesian change point analysis.

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Analysis Workflow](#analysis-workflow)
3. [Assumptions and Limitations](#assumptions-and-limitations)
4. [Project Structure](#project-structure)
5. [Setup Instructions](#setup-instructions)
6. [Key Events Dataset](#key-events-dataset)
7. [Stakeholder Communication](#stakeholder-communication)

---

## Project Overview

Brent crude oil prices are one of the most globally watched financial indicators, driven by a complex interplay of geopolitical events, OPEC policy decisions, macroeconomic shocks, and supply/demand dynamics. This project applies **Bayesian change point detection** to identify and quantify structural breaks in Brent oil prices from **May 1987 to September 2022**, linking detected shifts to real-world events.

**Target audience:** Investors, policymakers, energy company executives, and financial analysts.

---

## Analysis Workflow

### Step 1: Data Acquisition and Loading
- Load `BrentOilPrices.csv` (daily prices, 1987–2022)
- Parse the `Date` column from `day-month-year` format to `datetime`
- Validate data integrity: check for missing values, duplicate dates, outliers

### Step 2: Exploratory Data Analysis (EDA)
- **Raw price plot:** Visualize the full 35-year price series to identify macro trends and shock periods
- **Log returns:** Compute `log(P_t) - log(P_{t-1})` to normalize the series and achieve approximate stationarity
- **Volatility clustering:** Plot rolling standard deviation to identify periods of high market turbulence
- **Descriptive statistics:** Mean, median, standard deviation by decade

### Step 3: Time Series Properties Investigation
- **Trend analysis:** Apply Hodrick-Prescott filter or rolling mean decomposition
- **Stationarity testing:** Run Augmented Dickey-Fuller (ADF) test on raw prices and log returns
  - Raw prices are expected to be non-stationary (unit root present)
  - Log returns are expected to be stationary
- **Autocorrelation:** Plot ACF/PACF to understand serial dependence
- These results directly inform why we model log returns for the change point analysis

### Step 4: Compile Key Events Dataset
- Research 20+ major geopolitical, economic, and OPEC events (1990–2022)
- Store in `data/key_events.csv` with: `date`, `event`, `category`, `expected_price_impact`, `description`
- Categories: Geopolitical Conflict, OPEC Policy, Economic Shock, Sanctions/Policy, Natural Disaster

### Step 5: Bayesian Change Point Modeling (PyMC)
Build a single-change-point model first, then extend:

```
tau ~ DiscreteUniform(0, N)        # switch point prior
μ₁ ~ Normal(mean_price, σ)        # mean before change
μ₂ ~ Normal(mean_price, σ)        # mean after change
σ  ~ HalfNormal(20)               # shared standard deviation

μ  = switch(tau > t, μ₂, μ₁)     # regime selection
y  ~ Normal(μ, σ)                 # likelihood
```

- Run MCMC with `pm.sample()` (4 chains, 2000 draws, 1000 tuning steps)
- Check convergence: `r_hat < 1.01`, effective sample size > 400

### Step 6: Model Interpretation and Event Association
- Plot posterior distribution of `tau` → identifies the most probable change point date
- Compare detected dates against `key_events.csv`
- Quantify impact: "Price shifted from $X → $Y (+Z%) around [Event Name]"
- Formulate causal hypotheses with appropriate uncertainty language

### Step 7: Dashboard Development (Task 3)
- **Backend:** Flask REST API serving analysis results as JSON
- **Frontend:** React app with Recharts visualizations
- Features: date range filter, event overlay toggle, volatility indicators

---

## Assumptions and Limitations

### Assumptions
1. **Price reflects available information:** Daily closing prices are assumed to incorporate all publicly known information at that point in time (weak-form efficiency assumption).
2. **Events are discrete:** Key events are assigned a single start date, though their market impact is often gradual and cumulative.
3. **Normal likelihood:** The Bayesian model assumes price residuals follow a Normal distribution, which underestimates fat-tailed behavior common in commodity markets.
4. **Single change point per model run:** The basic model detects one structural break at a time; the market has likely experienced many.
5. **Log returns approximate stationarity:** We assume log returns are stationary enough for Bayesian change point modeling, although volatility clustering violates strict stationarity.

### Limitations
1. **Data frequency:** Daily prices miss intraday volatility and reaction dynamics immediately following news events.
2. **Omitted variables:** The model does not include macroeconomic covariates (GDP, inflation, exchange rates, inventories) that co-drive prices.
3. **Confounding:** Multiple events often overlap in time, making it impossible to cleanly isolate one event's impact.
4. **Computational cost:** Full Bayesian MCMC over 9,000+ observations requires tuning for convergence and can be slow.

### Correlation vs. Causation
**This is the most critical limitation.** When the model detects a change point near a known event, it identifies a **statistical co-occurrence in time** — not a causal mechanism. For example:
- A change point detected in late 2014 coincides with OPEC's production decision in November 2014.
- However, the price decline was already underway due to US shale supply growth months earlier.
- The model cannot distinguish between the event "causing" the break and the event "coinciding with" an already-evolving trend.

True causal inference would require counterfactual analysis (what would prices have been without the event?), controlled experimental design (impossible in macro-economics), or structural causal models with domain expert-validated assumptions. **All impact statements in this analysis should be interpreted as probabilistic associations, not proven causal effects.**

---

## Project Structure

```
.
├── .vscode/
│   └── settings.json
├── .github/
│   └── workflows/
│       └── unittests.yml
├── .gitignore
├── requirements.txt
├── README.md
├── data/
│   ├── BrentOilPrices.csv          # Source data (add manually)
│   └── key_events.csv              # Compiled events dataset
├── src/
│   ├── __init__.py
│   ├── data_loader.py              # Data loading utilities
│   ├── eda.py                      # EDA helper functions
│   └── change_point_model.py       # PyMC model definitions
├── notebooks/
│   ├── __init__.py
│   ├── README.md
│   ├── 01_EDA.ipynb                # Exploratory Data Analysis
│   └── 02_change_point_model.ipynb # Bayesian modeling
├── scripts/
│   ├── __init__.py
│   ├── README.md
│   └── run_eda.py                  # Standalone EDA script
├── tests/
│   ├── __init__.py
│   └── test_data_loader.py
└── dashboard/
    ├── backend/                    # Flask API (Task 3)
    └── frontend/                   # React app (Task 3)
```

---

## Setup Instructions

```bash
# 1. Clone the repository
git clone <repo-url>
cd brent-oil-analysis

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Linux/Mac
# venv\Scripts\activate       # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add the data file
# Place BrentOilPrices.csv in the data/ directory

# 5. Launch Jupyter
jupyter notebook notebooks/
```

---

## Key Events Dataset

Located at `data/key_events.csv`. Contains 22 major events across these categories:

| Category | Count | Examples |
|---|---|---|
| Geopolitical Conflict | 6 | Gulf War, Iraq War, Libya, Russia-Ukraine |
| OPEC Policy | 4 | 2014 output freeze, 2016 cuts, COVID response |
| Economic Shock | 3 | Asian crisis, 2008 GFC, COVID-19 |
| Sanctions/Policy | 3 | Iran JCPOA, US withdrawal, Russia sanctions |
| Natural Disaster | 1 | Hurricane Katrina |
| Market Events | 2 | 2008 peak, negative WTI futures |

---

## Stakeholder Communication

| Audience | Format | Channel | Frequency |
|---|---|---|---|
| Investors & Analysts | Dashboard, PDF report | Interactive web app, email | On-demand |
| Policymakers | Executive summary (2-page brief) | Official briefing documents | Per analysis cycle |
| Energy Companies | Full technical report + notebooks | GitHub, internal portal | Quarterly |
| Academic / Internal | Jupyter notebooks, documented code | GitHub repository | Continuous |

---

## References

- [Bayesian Changepoint Detection with PyMC](https://www.pymc.io/blog/chris_F_pydata2022.html)
- [Change Point Detection in Time Series (Forecastegy)](https://forecastegy.com/posts/change-point-detection-time-series-python/)
- [MCMC Explained — Towards Data Science](https://towardsdatascience.com/monte-carlo-markov-chain-mcmc-explained-94e3a6c8de11)
- [Bayesian Time Series Review (Warwick)](https://warwick.ac.uk/fac/sci/statistics/staff/academic-research/steel/steel_homepage/bayesiantsrev.pdf)
