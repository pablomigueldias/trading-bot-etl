# Synca Quant | Algorithmic Trading

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)

**Synca Quant** is a fully autonomous quantitative trading system (Algorithmic Trading), designed with a decoupled microservices architecture. It leverages an AI Super-Ensemble to operate simultaneously in both the Cryptocurrency (24/7) and Stock markets.

---

## System Architecture (Data Flow)

The system was designed for high availability (Fault-Tolerant) and separation of concerns (SoC), strictly isolating the execution engine from the observability dashboard.

```mermaid
graph TD
    subgraph Data Layer [Data Sources & ETL]
        A[Alpaca API] -->|Market Data M15| B(ETL Processor / Worker)
    end

    subgraph Intelligence [Super-Ensemble AI]
        B --> C{Scikit-Learn Random Forest}
        B --> D{Synca LLM Sentiment}
        B --> E{Technical Math Indicators}
    end

    subgraph Execution [Risk Management & Execution]
        C & D & E -->|Consensus: BUY/SELL| F(Risk Manager)
        F -->|Calculate ATR & Stops| G[Alpaca Execution Engine]
        G -->|Bracket Order| A
    end

    subgraph Observability [Analytics & Frontend]
        B -->|Persist Candles| H[(PostgreSQL)]
        H --> I(FastAPI BFF)
        A -.->|Live Equity & P&L| I
        I -->|JSON REST API| J[React + Tailwind Dashboard]
    end
```

---

## Core Modules

### 1. Multi-Market Radar (ETL)
An autonomous Python worker running on a temporal loop (built-in 15-minute crontab). It extracts raw data from the Alpaca broker using intelligent routing: it distinguishes the stock market (SIP/IEX) from cryptocurrencies to prevent crashes during market closing hours.

### 2. The Brain (Predictive Machine Learning)
A local model factory that extracts the last 2 to 3 years of an asset's data, performs Feature Engineering (RSI, MACD, stochastic lags), and trains Decision Trees (`RandomForestClassifier`). The system loads these "memories" (`.joblib` files) directly into RAM for low-latency inference.

### 3. The Shield (Dynamic Risk Management)
An enterprise-grade capital protection system. Instead of a fixed Stop-Loss, it relies on the **ATR (Average True Range)** to calculate the exact market volatility in real-time.
- **Risk/Reward Ratio:** It risks 1.5x the ATR (Stop-Loss) to target a 3.0x profit (Take-Profit).

### 4. Bracket Execution (Order Routing)
Sends structured order packets (`Bracket Orders`) via the Alpaca SDK. A single API call triggers the market entry, the take-profit limit, and the safety stop-loss directly on the broker's server.

### 5. Synca Analytics (React Frontend)
An institutional dashboard designed with React, Vite, and Tailwind CSS. It consumes the FastAPI Backend-for-Frontend (BFF) to display real-time equity, open P&L, the status of the AIs monitoring the market, and a grid of high-frequency radars.

---

## How to Run Locally

### Prerequisites
- Python 3.12+ (Managed via `poetry`)
- Node.js 18+
- PostgreSQL database running on a local port.
- Paper Trading account on [Alpaca Markets](https://alpaca.markets/).

### 1. Backend (The Quantitative Engine)
Open a terminal in the `backend` folder:

```bash
# Install dependencies
poetry install

# Configure environment variables (Alpaca API keys and DB URI)
cp .env.example .env

# Step A: Train the AI Models
poetry run python -m src.ml.trainer

# Step B: Start the Autonomous Worker (The Bot)
poetry run python -m src.main

# Step C: Start the Analytics API (In a separate terminal)
poetry run uvicorn src.api.server:app --reload --port 8002
```

### 2. Frontend (The Control Panel)
Open a terminal in the `frontend` folder:

```bash
# Install React dependencies
npm install

# Start the development server
npm run dev
```
The dashboard will be available at `http://localhost:5173`.