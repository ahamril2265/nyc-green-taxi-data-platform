import pandas as pd
from loguru import logger
from pathlib import Path

from config.schema import EXPECTED_SCHEMA

RAW_PATH = "data/raw/green_taxi_synthetic.parquet"
STAGING_PATH = "data/staging/green_taxi_cleaned.parquet"

def transform():
    logger.info("Starting transformation phase")

    df = pd.read_parquet(RAW_PATH)

    # -------------------------
    # SCHEMA DRIFT DETECTION
    # -------------------------
    incoming_cols = set(df.columns)
    expected_cols = set(EXPECTED_SCHEMA.keys())

    extra_cols = incoming_cols - expected_cols
    missing_cols = expected_cols - incoming_cols

    if extra_cols:
        logger.warning(f"Unexpected columns detected: {extra_cols}")
        df = df.drop(columns=extra_cols)

    if missing_cols:
        logger.error(f"Missing expected columns: {missing_cols}")
        raise ValueError("Schema validation failed")

    # -------------------------
    # TYPE ENFORCEMENT
    # -------------------------
    for col, dtype in EXPECTED_SCHEMA.items():
        if "datetime" in dtype:
            df[col] = pd.to_datetime(df[col], errors="coerce")
        else:
            df[col] = df[col].astype(dtype, errors="ignore")

    # -------------------------
    # DATA QUALITY RULES
    # -------------------------
    initial_count = len(df)

    df = df[
        (df["passenger_count"] > 0) &
        (df["trip_distance"] > 0) &
        (df["total_amount"] >= 0) &
        (df["lpep_dropoff_datetime"] >= df["lpep_pickup_datetime"])
    ]

    removed = initial_count - len(df)
    logger.info(f"Removed {removed} invalid rows")

    # -------------------------
    # FEATURE ENGINEERING
    # -------------------------
    df["trip_duration_min"] = (
        (df["lpep_dropoff_datetime"] - df["lpep_pickup_datetime"])
        .dt.total_seconds() / 60
    )

    df["pickup_hour"] = df["lpep_pickup_datetime"].dt.hour
    df["pickup_day"] = df["lpep_pickup_datetime"].dt.dayofweek
    df["is_peak_hour"] = df["pickup_hour"].between(7, 10) | df["pickup_hour"].between(16, 19)

    # -------------------------
    # WRITE STAGING DATA
    # -------------------------
    Path("data/staging").mkdir(parents=True, exist_ok=True)
    df.to_parquet(STAGING_PATH, index=False)

    logger.info("Transformation completed successfully")

if __name__ == "__main__":
    transform()
