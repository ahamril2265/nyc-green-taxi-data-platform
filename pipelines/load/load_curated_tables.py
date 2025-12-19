import pandas as pd
from loguru import logger
from pathlib import Path

STAGING_PATH = "data/staging/green_taxi_cleaned.parquet"
CURATED_DIR = "data/curated"

def load():
    logger.info("Starting loading phase")

    df = pd.read_parquet(STAGING_PATH)

    # -------------------------
    # DAILY METRICS
    # -------------------------
    daily_metrics = (
        df
        .groupby(df["lpep_pickup_datetime"].dt.date)
        .agg(
            total_trips=("VendorID", "count"),
            total_revenue=("total_amount", "sum"),
            avg_trip_distance=("trip_distance", "mean"),
            avg_trip_duration=("trip_duration_min", "mean")
        )
        .reset_index()
        .rename(columns={"lpep_pickup_datetime": "date"})
    )

    # -------------------------
    # HOURLY DEMAND
    # -------------------------
    hourly_demand = (
        df
        .groupby(["pickup_hour"])
        .agg(
            trips=("VendorID", "count"),
            avg_fare=("fare_amount", "mean")
        )
        .reset_index()
    )

    # -------------------------
    # ZONE PERFORMANCE
    # -------------------------
    zone_performance = (
        df
        .groupby(["PULocationID"])
        .agg(
            trips=("VendorID", "count"),
            revenue=("total_amount", "sum"),
            avg_distance=("trip_distance", "mean")
        )
        .reset_index()
    )

    # -------------------------
    # WRITE CURATED TABLES
    # -------------------------
    Path(CURATED_DIR).mkdir(parents=True, exist_ok=True)

    daily_metrics.to_parquet(f"{CURATED_DIR}/daily_metrics.parquet", index=False)
    hourly_demand.to_parquet(f"{CURATED_DIR}/hourly_demand.parquet", index=False)
    zone_performance.to_parquet(f"{CURATED_DIR}/zone_performance.parquet", index=False)

    logger.info("Curated tables written successfully")

if __name__ == "__main__":
    load()
