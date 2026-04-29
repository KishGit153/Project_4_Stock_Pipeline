import os

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

STORAGE_ACCOUNT = "stockpipelinekishan"
STORAGE_KEY = os.environ["AZURE_STORAGE_KEY"]
RAW_PATH = f"wasbs://raw@{STORAGE_ACCOUNT}.blob.core.windows.net/*/*.csv"
PROCESSED_PATH = f"wasbs://processed@{STORAGE_ACCOUNT}.blob.core.windows.net/stock_metrics"

spark = SparkSession.builder.appName("StockTransform").getOrCreate()

spark.conf.set(
    f"fs.azure.account.key.{STORAGE_ACCOUNT}.blob.core.windows.net",
    STORAGE_KEY,
)

df = spark.read.option("header", "true").option("inferSchema", "true").csv(RAW_PATH)

df = (
    df.withColumn("Date", F.to_date("Date"))
      .withColumn("Close", F.col("Close").cast("double"))
      .withColumn("Volume", F.col("Volume").cast("long"))
)

window = Window.partitionBy("Ticker").orderBy("Date")

df_metrics = (
    df
    .withColumn("prev_close", F.lag("Close", 1).over(window))
    .withColumn(
        "daily_return_pct",
        F.round((F.col("Close") - F.col("prev_close")) / F.col("prev_close") * 100, 4),
    )
    .withColumn(
        "moving_avg_7d",
        F.round(F.avg("Close").over(window.rowsBetween(-6, 0)), 4),
    )
    .withColumn(
        "volatility_30d",
        F.round(F.stddev("daily_return_pct").over(window.rowsBetween(-29, 0)), 4),
    )
    .drop("prev_close")
    .filter(F.col("daily_return_pct").isNotNull())
)

df_metrics.write.mode("overwrite").partitionBy("Ticker").parquet(PROCESSED_PATH)

print(f"Transformation complete. Written to {PROCESSED_PATH}")

# Sample Synapse query:
# SELECT Ticker, CAST([Date] AS DATE) AS [Date], ROUND([Close], 2) AS Close_Price,
#        daily_return_pct, moving_avg_7d, volatility_30d
# FROM OPENROWSET(BULK 'https://stockpipelinekishan.blob.core.windows.net/processed/stock_metrics/**',
#      FORMAT = 'PARQUET') AS data
# ORDER BY Ticker, [Date] DESC;