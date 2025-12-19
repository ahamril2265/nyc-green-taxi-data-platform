import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from joblib import dump
from loguru import logger
from pathlib import Path

DATA_PATH = "data/curated/hourly_demand.parquet"
MODEL_PATH = "ml/models/hourly_demand_model.joblib"

def train():
    logger.info("Starting ML training")

    df = pd.read_parquet(DATA_PATH)

    X = df[["pickup_hour", "avg_fare"]]
    y = df["trips"]

    # Simple split (no leakage from future features)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)

    logger.info(f"Model MAE: {mae:.2f}")

    Path("ml/models").mkdir(parents=True, exist_ok=True)
    dump(model, MODEL_PATH)

    logger.info("Model saved successfully")

if __name__ == "__main__":
    train()
