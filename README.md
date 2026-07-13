# 🇻🇳 Vietnam Stock Data Pipeline

An end-to-end **ELT pipeline** for the Vietnamese stock market (HOSE & HNX), built as a hands-on data engineering portfolio project.

Collects daily stock prices, company listings, and financial news — transforms and loads them into a Data Warehouse for analysis in Metabase.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Data Sources                        │
│   vnstock (HOSE · HNX OHLC)   VnEconomy (RSS news)     │
└───────────────────┬─────────────────────────────────────┘
                    │ Python extract/
                    ▼
┌─────────────────────────────────────────────────────────┐
│            PostgreSQL — Raw Layer (public schema)        │
│        raw_companies · raw_candles · raw_news           │
└───────────────────┬─────────────────────────────────────┘
                    │ dbt (staging → marts)
                    ▼
┌─────────────────────────────────────────────────────────┐
│         PostgreSQL — Warehouse Layer (warehouse schema)  │
│   dim_companies · dim_times · fact_candles · fact_news  │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
              Metabase Dashboard
```

**Orchestration:** Kestra (scheduled daily at 08:00 ICT)  
**Infrastructure:** Docker Compose

→ See [`docs/data_model.md`](docs/data_model.md) for full schema documentation.

---

## Screenshots

### Metabase Dashboard
![Vietnam Stock Market Dashboard](docs/dashboard.png)

> Close price comparison across 5 tickers (HPG, VCB, VHM, VIC, VNM), VNM monthly trading volume, and VNM average close price — 2024.

### dbt Lineage Graph
![dbt Lineage](docs/architecture_lineage.png)

### Architecture Overview
![Architecture](docs/architecture_overview.png)

---

## Tech Stack

| Layer | Tool |
|---|---|
| Containerization | Docker + Docker Compose |
| Data Sources | vnstock 4.x, VnEconomy RSS |
| Raw Database | PostgreSQL 16 |
| Transformation | dbt |
| Warehouse | PostgreSQL (`warehouse` schema) |
| Orchestration | Kestra |
| BI / Dashboard | Metabase |
| Testing | pytest |
| Language | Python 3.11+, SQL |

---

## Business Requirements

| # | Requirement | Tables |
|---|---|---|
| BR1 | Stock price trend analysis (OHLC) | `fact_candles` + `dim_times` |
| BR2 | Market sentiment from financial news | `fact_news` |
| BR3 | Trading volume analysis | `fact_candles` |
| BR4 | Sector & industry analysis | `fact_candles` + `dim_companies` |

---

## Project Structure

```
stock-data-pipeline/
├── extract/                  # Python extraction scripts
│   ├── __init__.py
│   ├── companies.py          # Company listing — HOSE & HNX
│   ├── vnstock_ohlc.py       # Daily OHLC prices via vnstock 4.x
│   └── news_scraper.py       # Financial news from VnEconomy RSS
├── load/
│   ├── __init__.py
│   ├── schema.sql            # Raw layer DDL (PostgreSQL)
│   └── postgres_loader.py    # Upsert data into PostgreSQL
├── stock_transform/          # dbt project
│   └── models/
│       ├── staging/          # stg_companies, stg_candles, stg_news
│       └── marts/            # dim_companies, dim_times, fact_candles, fact_news
├── tests/                    # Unit tests (pytest)
│   ├── conftest.py           # Shared fixtures
│   ├── test_companies.py
│   ├── test_ohlc.py
│   ├── test_news_scraper.py
│   └── test_postgres_loader.py
├── orchestration/
│   └── daily_flow.yaml       # Kestra pipeline definition
├── docs/
│   ├── data_model.md
│   ├── dashboard.png
│   ├── architecture_overview.png
│   └── architecture_lineage.png
├── main.py                   # Pipeline entry point
├── docker-compose.yml
├── Makefile                  # Shortcuts for common commands
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

---

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.11+

### 1. Clone the repository

```bash
git clone https://github.com/minnobug/stock-data-pipeline
cd stock-data-pipeline
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and fill in your credentials
```

### 3. Start Docker containers

```bash
make up
# Or: docker-compose up -d
```

| Service | URL |
|---|---|
| pgAdmin | http://localhost:8080 |
| Metabase | http://localhost:3000 |
| Kestra | http://localhost:8090 |

### 4. Initialize the database schema

```bash
make schema
```

<details>
<summary>Manual commands (no make)</summary>

**Windows (PowerShell):**
```powershell
Get-Content load/schema.sql | docker exec -i stock_postgres psql -U admin -d stock_raw
```

**Mac/Linux:**
```bash
docker exec -i stock_postgres psql -U admin -d stock_raw < load/schema.sql
```
</details>

### 5. Install Python dependencies

```bash
make install
# Or: pip install -r requirements.txt
```

### 6. Run the pipeline

```bash
make pipeline
# Or: python main.py
```

### 7. Run dbt transformations

```bash
make dbt-run
make dbt-test
# Or:
cd stock_transform && dbt run && dbt test
```

### 8. View data in pgAdmin

Open `http://localhost:8080` and login with credentials from `.env`.

### 9. View dbt documentation

```bash
make dbt-docs
# Or: cd stock_transform && dbt docs generate && dbt docs serve --port 8081
```

Open `http://localhost:8081` to explore the data lineage graph.

---

## Running Tests

```bash
# Run all unit tests
make test

# Run with coverage report
make test-cov
```

Tests use mocking — no real database or API connection needed.

| File | Tests | Module |
|---|---|---|
| test_companies.py | 9 | extract/companies.py |
| test_ohlc.py | 13 | extract/vnstock_ohlc.py |
| test_news_scraper.py | 13 | extract/news_scraper.py |
| test_postgres_loader.py | 14 | load/postgres_loader.py |
| **Total** | **49** | |

---

## Orchestration (Kestra)

The pipeline runs automatically every day at **08:00 ICT** via Kestra.

To import the flow:
1. Open Kestra at `http://localhost:8090`
2. Go to **Flows → Create**
3. Paste contents of `orchestration/daily_flow.yaml`
4. Add secrets: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`

---

## Author

**Le Van Minh** — Information Systems @ FPT University HCM  
GitHub: [@minnobug](https://github.com/minnobug) · LinkedIn: [in/lvm205s](https://linkedin.com/in/lvm205s)