# Stock Market ETL Pipeline on Azure

An end-to-end data engineering pipeline that ingests real stock market data, processes it with distributed computing, and makes it queryable with SQL — all on Azure, provisioned with Terraform.

## Architecture

```
Yahoo Finance API
      │
      ▼
 ingest.py (Python)
      │  pulls 1 year of OHLCV data for AAPL, MSFT, GOOGL, AMZN, NVDA
      ▼
Azure Blob Storage (raw/)
      │  CSV files partitioned by ticker and date
      ▼
Azure Databricks (PySpark)
      │  calculates daily return, 7-day moving average, 30-day volatility
      ▼
Azure Blob Storage (processed/)
      │  Parquet files partitioned by Ticker
      ▼
Azure Synapse Analytics
      │  serverless SQL queries via OPENROWSET
      ▼
    Results
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Infrastructure | Terraform |
| Ingestion | Python, yfinance, azure-storage-blob |
| Storage | Azure Blob Storage (ADLS Gen2) |
| Processing | Azure Databricks, PySpark |
| Querying | Azure Synapse Analytics (serverless SQL) |

## Financial Metrics Calculated

| Metric | Definition |
|--------|-----------|
| `daily_return_pct` | `(today's close - yesterday's close) / yesterday's close × 100` |
| `moving_avg_7d` | 7-day rolling average of closing price |
| `volatility_30d` | Standard deviation of daily returns over trailing 30 days |

## Project Structure

```
├── terraform/
│   ├── main.tf          # Azure resources: storage, Databricks, Synapse
│   ├── variables.tf     # Input variables
│   ├── outputs.tf       # Workspace URLs and storage details
│   └── iam.tf           # Role assignments for storage access
├── src/
│   ├── ingest.py        # Pulls stock data from Yahoo Finance → blob storage
│   └── transform.py     # PySpark job run on Databricks
└── .gitignore
```

## Infrastructure

Provisioned with Terraform (`terraform apply`):

- **Resource group** — `rg-stock-pipeline`
- **Storage account** — ADLS Gen2, `raw` and `processed` containers
- **Azure Databricks** — Premium SKU workspace
- **Azure Synapse Analytics** — Serverless SQL pool
- **IAM** — Storage Blob Data Contributor for Synapse managed identity and current user

## How to Run

### Prerequisites
- Azure CLI (`az login`)
- Terraform
- Python 3.x with a virtual environment

### 1. Provision infrastructure

```bash
cd terraform
terraform init
terraform apply
```

### 2. Install Python dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install yfinance azure-storage-blob pandas
```

### 3. Run ingestion

```bash
AZURE_STORAGE_ACCOUNT="<storage_account_name>" \
AZURE_STORAGE_KEY="<storage_account_key>" \
python src/ingest.py
```

### 4. Run transformation

Upload `src/transform.py` to a Databricks notebook, set `AZURE_STORAGE_KEY` as a cluster environment variable, and run.

### 5. Query results

In Azure Synapse Studio, run against the serverless SQL pool:

```sql
SELECT
    data.filepath(1) AS Ticker,
    [Date],
    [Close],
    daily_return_pct,
    moving_avg_7d,
    volatility_30d
FROM
    OPENROWSET(
        BULK 'https://<storage_account>.blob.core.windows.net/processed/stock_metrics/Ticker=*/*.parquet',
        FORMAT = 'PARQUET'
    ) AS data
ORDER BY Ticker, [Date] DESC;
```

### 6. Tear down

```bash
cd terraform
terraform destroy
```