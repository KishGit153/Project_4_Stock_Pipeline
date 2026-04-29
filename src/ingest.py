import os
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf
from azure.storage.blob import BlobServiceClient

STORAGE_ACCOUNT = os.environ["AZURE_STORAGE_ACCOUNT"]
STORAGE_KEY = os.environ["AZURE_STORAGE_KEY"]
CONTAINER = "raw"

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"]
PERIOD = "1y"


def fetch(ticker: str) -> pd.DataFrame:
    df = yf.Ticker(ticker).history(period=PERIOD).reset_index()
    df["Ticker"] = ticker
    return df[["Date", "Ticker", "Open", "High", "Low", "Close", "Volume"]]


def upload(df: pd.DataFrame, ticker: str) -> None:
    connection_string = (
        f"DefaultEndpointsProtocol=https;"
        f"AccountName={STORAGE_ACCOUNT};"
        f"AccountKey={STORAGE_KEY};"
        f"EndpointSuffix=core.windows.net"
    )
    client = BlobServiceClient.from_connection_string(connection_string)
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    blob_name = f"{ticker}/{date_str}.csv"
    blob_client = client.get_blob_client(container=CONTAINER, blob=blob_name)
    blob_client.upload_blob(df.to_csv(index=False), overwrite=True)
    print(f"Uploaded {ticker} → {blob_name}")


def main():
    for ticker in TICKERS:
        print(f"Fetching {ticker}...")
        upload(fetch(ticker), ticker)
    print("Ingestion complete.")


if __name__ == "__main__":
    main()