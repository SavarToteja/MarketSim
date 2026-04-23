# MarketSim

An agent-based financial market simulator with a custom limit order book, five trading agent archetypes, and stylized facts validation. Built with Python/FastAPI on the backend and React on the frontend.

## Features

- **Limit Order Book** — price-time priority matching engine supporting limit, market, and cancel orders via continuous double auction
- **5 Agent Archetypes** — momentum, mean-reversion, fundamental, noise, and market maker agents interact concurrently each tick
- **Stylized Facts Validation** — fat-tailed return distributions (excess kurtosis, Hill estimator) and volatility clustering (Ljung-Box test on squared returns) computed from simulation output
- **REST API** — FastAPI backend with async simulation execution; configurable agent counts, tick length, initial price, and fundamental value
- **React Dashboard** — live price chart, order book depth ladder, per-agent performance table, and analytics panel

## Architecture

```
MarketSim/
├── backend/
│   ├── app/
│   │   ├── lob/                  # Limit order book + matching engine
│   │   ├── agents/               # Five agent archetypes
│   │   ├── simulation/           # Simulation runner + market state
│   │   ├── analytics/            # Stylized facts analyzer
│   │   └── api/                  # FastAPI routes + Pydantic schemas
│   └── tests/                    # 39 unit + integration tests
└── frontend/
    └── src/
        ├── components/           # PriceChart, OrderBook, AgentStats, Analytics
        ├── hooks/                # useSimulation (idle→running→complete state machine)
        └── api/                  # API client
```

## Agent Archetypes

| Agent | Strategy |
|-------|----------|
| **Momentum** | Tracks N-period returns; buys into uptrends, sells into downtrends |
| **Mean Reversion** | Bollinger-band logic; sells when price is high relative to rolling mean, buys when low |
| **Fundamental** | Holds a private fair-value estimate with noise; trades toward it when price diverges |
| **Noise** | Submits random limit and market orders each tick |
| **Market Maker** | Posts two-sided quotes with volatility-adjusted spreads; cancels and reposts every tick |

## Getting Started

### Backend

Requires Python 3.10+ and the packages in `backend/requirements.txt`.

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### Frontend

Requires Node 18+.

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:5173
```

### Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/simulation/start` | Launch a simulation, returns `simulation_id` |
| GET | `/simulation/status/{id}` | Poll completion status |
| GET | `/simulation/result/{id}` | Full results: tick history, agent states, analytics |
| GET | `/market/prices/{id}` | Price and volume series |
| GET | `/market/orderbook/{id}` | Order book snapshot at a given tick |
| GET | `/analytics/stylized-facts/{id}` | Kurtosis, Hill estimator, Ljung-Box, ACF |
| GET | `/analytics/agent-performance/{id}` | Per-agent PnL and trade count |

## Tech Stack

- **Backend** — Python, FastAPI, NumPy, Pandas, SciPy, statsmodels, sortedcontainers
- **Frontend** — React, TypeScript, Vite, Recharts
