import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from joblib import load
from datetime import datetime

DATA_PATH = "data/curated/hourly_demand.parquet"
MODEL_PATH = "ml/models/hourly_demand_model.joblib"

st.set_page_config(page_title="NYC Green Taxi Analytics", layout="wide")

st.title("🚕 NYC Green Taxi – Demand Analytics & ML Forecast")

# -------------------------
# LOAD DATA
# -------------------------
@st.cache_data
def load_data():
    return pd.read_parquet(DATA_PATH)

@st.cache_resource
def load_model():
    return load(MODEL_PATH)

df = load_data()
model = load_model()

# -------------------------
# HISTORICAL ANALYSIS
# -------------------------
st.header("📊 Historical Hourly Demand")

fig, ax = plt.subplots()
ax.plot(df["pickup_hour"], df["trips"], marker="o")
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Number of Trips")
ax.set_title("Trips per Hour")
st.pyplot(fig)

# -------------------------
# ML PREDICTION
# -------------------------
st.header("🤖 ML Demand Prediction")

selected_hour = st.slider("Select hour", 0, 23, 12)

avg_fare = df["avg_fare"].mean()

prediction = model.predict([[selected_hour, avg_fare]])[0]

st.metric(
    label="Predicted Trips",
    value=f"{int(prediction)} trips"
)

# -------------------------
# TRANSPARENCY
# -------------------------
st.header("ℹ️ Model & Data Info")

st.write(f"Data rows: {len(df)}")
st.write(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.write("Model: Linear Regression")
