# Dashboard — Setup Instructions

Interactive dashboard for Brent Oil Price Change Point Analysis.

## Architecture

```
dashboard/
├── backend/       Flask REST API (Python)
└── frontend/      React app (JavaScript)
```

---

## Backend Setup (Flask)

```bash
cd dashboard/backend

# Install dependencies
pip install flask flask-cors pandas numpy

# Run the API server
python app.py
```

API will be available at `http://localhost:5000`

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/prices` | Historical prices (`?start=&end=&resample=W`) |
| GET | `/api/returns` | Daily log returns |
| GET | `/api/events` | Key events (`?category=&start=&end=`) |
| GET | `/api/changepoints` | Bayesian model results |
| GET | `/api/stats` | Summary statistics |
| GET | `/api/volatility` | Rolling volatility (`?window=30`) |

---

## Frontend Setup (React)

```bash
cd dashboard/frontend

# Install dependencies
npm install

# Start development server
npm start
```

App will open at `http://localhost:3000`

The `proxy` field in `package.json` forwards `/api` calls to `http://localhost:5000`, so both servers must be running.

---

## Features

- **Price Chart** — Full price history with event overlay lines (filterable by category)
- **Volatility Chart** — Daily log returns + 30-day rolling volatility
- **Change Points** — Bayesian model results with impact quantification table
- **Events Table** — Searchable, filterable, sortable events dataset
- **Date Range Filter** — Custom range + quick presets (2008 GFC, COVID era, etc.)
- **Stats Cards** — Mean/max/min price and observation count

---

## Production Build

```bash
cd dashboard/frontend
npm run build
# Static files will be in frontend/build/
```
