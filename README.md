#  Synca Quant | Algorithmic Trading

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)

O **Synca Quant** é um sistema de negociação quantitativa (Algorithmic Trading) 100% autônomo, projetado com uma arquitetura de microsserviços desacoplados. Ele utiliza um Super-Ensemble de Inteligência Artificial para operar simultaneamente o mercado de Criptomoedas (24/7) e de Ações.

---

## Arquitetura do Sistema (Data Flow)

O sistema foi desenhado visando alta disponibilidade (Fault-Tolerant) e separação de responsabilidades (SoC), dividindo o motor de execução do painel de observabilidade.

```mermaid
graph TD
    subgraph Data Layer [Fontes de Dados & ETL]
        A[Alpaca API] -->|Market Data M15| B(ETL Processor / Worker)
    end

    subgraph Intelligence [Super-Ensemble AI]
        B --> C{Scikit-Learn Random Forest}
        B --> D{Synca LLM Sentiment}
        B --> E{Technical Math Indicators}
    end

    subgraph Execution [Gestão de Risco & Execução]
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

## Core Modules (Módulos do Sistema)

### 1. Radar Multi-Mercado (ETL)
Worker autônomo em Python rodando em loop temporal (Crontab embutido de 15 min). Extrai dados brutos da corretora Alpaca com roteamento inteligente: distingue o mercado de ações (SIP/IEX) das criptomoedas para evitar falhas durante o fechamento das bolsas.

### 2. O Cérebro (Machine Learning Preditivo)
Fábrica de modelos local que extrai os últimos 2 a 3 anos de um ativo, realiza Feature Engineering (RSI, MACD, Lags estocásticos) e treina Árvores de Decisão (`RandomForestClassifier`). O sistema carrega essas "memórias" (`.joblib`) em RAM para inferência de baixa latência.

### 3. A Blindagem (Dynamic Risk Management)
Sistema Enterprise de proteção de capital. Em vez de Stop-Loss fixo, utiliza o **ATR (Average True Range)** para calcular a volatilidade exata do mercado em tempo real.
- **Risco/Retorno:** Arrisca 1.5x o ATR (Stop-Loss) para buscar 3.0x de lucro (Take-Profit).

### 4. Execução Bracket (Order Routing)
Envio de pacotes de ordens estruturadas (`Bracket Orders`) via SDK da Alpaca. Uma única chamada de API engatilha a entrada a mercado, o limite de ganho e a trava de segurança diretamente no servidor da corretora.

### 5. Synca Analytics (Frontend React)
Painel institucional desenhado com React, Vite e Tailwind CSS. Consome o Backend-for-Frontend (BFF) em FastAPI para apresentar o capital em tempo real, P&L aberto, status das IAs vigiando o mercado e grid de radares de alta frequência.

---

## Como Executar Localmente

### Pré-requisitos
- Python 3.12+ (Gerenciado via `poetry`)
- Node.js 18+
- Banco de Dados PostgreSQL rodando na porta local.
- Conta de simulação (Paper Trading) na [Alpaca Markets](https://alpaca.markets/).

### 1. Backend (O Motor Quantitativo)
Abra um terminal na pasta `backend`:

```bash
# Instale as dependências
poetry install

# Configure as variáveis de ambiente (Chaves da Alpaca e DB)
cp .env.example .env

# Passo A: Treine os Modelos de IA
poetry run python -m src.ml.trainer

# Passo B: Inicie o Worker Autônomo (O Robô)
poetry run python -m src.main

# Passo C: Inicie a API Analítica (Em um terminal separado)
poetry run uvicorn src.api.server:app --reload --port 8002
```

### 2. Frontend (O Painel de Controle)
Abra um terminal na pasta `frontend`:

```bash
# Instale as dependências do React
npm install

# Inicie o servidor de desenvolvimento
npm run dev
```
O painel estará disponível em `http://localhost:5173`.

