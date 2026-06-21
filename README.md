# NYC Green Taxi Data Platform

An end-to-end batch data pipeline that generates, cleans, aggregates, and forecasts NYC green taxi trip demand — built to demonstrate handling realistic data quality problems (schema drift, invalid records) rather than working against a clean fixture.

---

## What It Does

```
Synthetic Generator (with injected schema drift)
        │
        ▼
   RAW         data/raw/green_taxi_synthetic.parquet
        │
        ▼
 TRANSFORM     drift detection → type enforcement → quality filtering → feature engineering
        │
        ▼
  STAGING      data/staging/green_taxi_cleaned.parquet
        │
        ▼
   LOAD        aggregation into 3 curated tables
        │
        ▼
 CURATED       daily_metrics · hourly_demand · zone_performance
        │
        ▼
    ML         linear regression demand forecast (trained on hourly_demand)
        │
        ▼
DASHBOARD      Streamlit app — historical charts + live prediction
```

---

## A Deliberate Twist: Simulated Schema Drift

Every time the generator runs, it randomly injects 1-3 unexpected columns into the raw dataset (e.g. `driver_name`, `sensor_temp`, `debug_flag`, `legacy_code`) on top of the standard NYC TLC green taxi schema. The transform stage doesn't know in advance which columns will show up — it diffs incoming columns against an expected schema (`config/schema.py`), logs and drops anything unrecognized, and fails loudly if a required column is missing. This is meant to mirror a real problem data engineers deal with constantly: upstream sources changing shape without warning.

---

## Getting Started

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3a. Run the full pipeline once, stage by stage
python pipelines/extract/generate_green_taxi_data.py
python pipelines/transform/transform_green_taxi_data.py
python pipelines/load/load_curated_tables.py
python ml/train_demand_model.py

# 3b. Or run it continuously via the orchestrator
python main.py
```

`main.py` runs the entire pipeline (generate → transform → load → retrain) in a loop, sleeping `RUN_INTERVAL_SECONDS` between cycles. This defaults to 1 second for fast local demoing of the full cycle — for a more realistic batch cadence (this is daily trip data, not a live stream), bump `RUN_INTERVAL_SECONDS` up or trigger it via a scheduler instead of the built-in loop.

```bash
# 4. Launch the dashboard (after at least one pipeline run)
streamlit run dashboard/app.py
```

---

## Data Quality Rules

Applied in the transform stage before any data reaches staging:

- Schema drift columns are detected and dropped; missing required columns raise an error
- Records are dropped if `passenger_count <= 0`, `trip_distance <= 0`, `total_amount < 0`, or the dropoff timestamp precedes the pickup timestamp
- Removed-row counts are logged on every run for traceability

---

## Feature Engineering

- `trip_duration_min` — derived from pickup/dropoff timestamps
- `pickup_hour`, `pickup_day` — calendar features for demand patterns
- `is_peak_hour` — flags morning (7-10) and evening (16-19) rush windows

---

## Machine Learning

A `scikit-learn` `LinearRegression` model predicts hourly trip volume from `pickup_hour` and `avg_fare`, trained on the curated `hourly_demand` table with an 80/20 train/test split, evaluated via mean absolute error, and serialized with `joblib`. The Streamlit dashboard loads this model directly and exposes a live slider to predict demand for any hour of the day.

---

## Curated Tables

| Table | Grain | Key Metrics |
|---|---|---|
| `daily_metrics` | date | total trips, total revenue, avg trip distance, avg trip duration |
| `hourly_demand` | pickup hour | trip count, avg fare |
| `zone_performance` | pickup location ID | trip count, revenue, avg distance |

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3 |
| Data processing | Pandas, NumPy |
| Synthetic data | Faker |
| Storage format | Parquet |
| ML | scikit-learn, joblib |
| Dashboard | Streamlit, Matplotlib |
| Logging | Loguru |

---

## Project Structure

```
nyc-green-taxi-data-platform/
├── pipelines/
│   ├── extract/        # synthetic data generation with injected schema drift
│   ├── transform/        # drift detection, validation, feature engineering
│   └── load/              # aggregation into curated tables
├── ml/
│   ├── train_demand_model.py
│   └── models/            # serialized trained model
├── config/
│   └── schema.py          # expected schema definition used for drift detection
├── dashboard/
│   └── app.py              # Streamlit app
├── data/
│   ├── raw/                 # generator output (gitignore recommended)
│   ├── staging/              # cleaned, validated data
│   └── curated/                # gold-layer aggregated tables
└── main.py                      # continuous pipeline orchestrator
```

---

## Author

**Ahamed Rilwan M**
Data Engineering · [GitHub](https://github.com/ahamril2265) · [LinkedIn](https://linkedin.com/in/ahamril2265)
