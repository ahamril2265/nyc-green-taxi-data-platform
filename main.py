import time
from loguru import logger

from pipelines.extract.generate_green_taxi_data import generate_data
from pipelines.transform.transform_green_taxi_data import transform
from pipelines.load.load_curated_tables import load
from ml.train_demand_model import train

RUN_INTERVAL_SECONDS = 1  # change as needed

def run_pipeline():
    logger.info("🚀 Starting automated data pipeline")

    try:
        while True:
            logger.info("🔄 Pipeline cycle started")

            generate_data()
            transform()
            load()

            # Optional: retrain model every cycle
            train()

            logger.info("✅ Pipeline cycle completed")
            logger.info(f"⏳ Sleeping for {RUN_INTERVAL_SECONDS} seconds\n")

            time.sleep(RUN_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        logger.warning("🛑 Pipeline stopped by user (Ctrl + C)")

if __name__ == "__main__":
    run_pipeline()
