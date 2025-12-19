import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
from loguru import logger
from pathlib import Path
import random
import string

fake = Faker()
np.random.seed(None)  # allow randomness across runs

ROWS = 50_000

# Possible unwanted columns
UNWANTED_COLUMNS_POOL = {
    "driver_name": lambda n: [fake.name() for _ in range(n)],
    "vehicle_color": lambda n: np.random.choice(
        ["yellow", "green", "black", "white"], n
    ),
    "debug_flag": lambda n: np.random.choice([True, False], n),
    "random_notes": lambda n: [fake.sentence() for _ in range(n)],
    "legacy_code": lambda n: [
        "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        for _ in range(n)
    ],
    "sensor_temp": lambda n: np.round(np.random.uniform(15, 90, n), 2),
}

def generate_data():
    logger.info("Starting synthetic data generation")

    start_date = datetime(2023, 1, 1)

    pickup_times = [
        start_date + timedelta(minutes=np.random.randint(0, 60 * 24 * 30))
        for _ in range(ROWS)
    ]

    dropoff_times = [
        t + timedelta(minutes=np.random.randint(-5, 60))  # includes bad data
        for t in pickup_times
    ]

    df = pd.DataFrame({
        "VendorID": np.random.choice([1, 2], ROWS),
        "lpep_pickup_datetime": pickup_times,
        "lpep_dropoff_datetime": dropoff_times,
        "store_and_fwd_flag": np.random.choice(["Y", "N"], ROWS),
        "RatecodeID": np.random.randint(1, 6, ROWS),
        "PULocationID": np.random.randint(1, 265, ROWS),
        "DOLocationID": np.random.randint(1, 265, ROWS),
        "passenger_count": np.random.randint(0, 6, ROWS),
        "trip_distance": np.round(np.random.exponential(2.5, ROWS), 2),
        "fare_amount": np.round(np.random.uniform(3, 50, ROWS), 2),
        "extra": np.round(np.random.uniform(0, 3, ROWS), 2),
        "mta_tax": 0.5,
        "tip_amount": np.round(np.random.uniform(0, 15, ROWS), 2),
        "tolls_amount": np.round(np.random.uniform(0, 10, ROWS), 2),
        "ehail_fee": np.nan,
        "improvement_surcharge": 0.3,
        "congestion_surcharge": np.round(np.random.choice([0, 2.75], ROWS), 2),
        "payment_type": np.random.randint(1, 6, ROWS),
        "trip_type": np.random.choice([1, 2], ROWS),
    })

    df["total_amount"] = (
        df["fare_amount"]
        + df["extra"]
        + df["mta_tax"]
        + df["tip_amount"]
        + df["tolls_amount"]
        + df["improvement_surcharge"]
        + df["congestion_surcharge"]
    ).round(2)

    # -------------------------------
    # RANDOM SCHEMA DRIFT INJECTION
    # -------------------------------
    inject_count = np.random.randint(1, 4)  # inject 1–3 unwanted columns
    unwanted_cols = random.sample(
        list(UNWANTED_COLUMNS_POOL.keys()), inject_count
    )

    for col in unwanted_cols:
        df[col] = UNWANTED_COLUMNS_POOL[col](ROWS)

    logger.warning(
        f"Injected unwanted columns: {unwanted_cols}"
    )

    Path("data/raw").mkdir(parents=True, exist_ok=True)
    df.to_parquet("data/raw/green_taxi_synthetic.parquet", index=False)

    logger.info("Synthetic data written to data/raw")

if __name__ == "__main__":
    generate_data()
