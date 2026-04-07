"""
dashboard.py
============
WaterDemand Mini Project — Interactive Streamlit Dashboard
----------------------------------------------------------
Allows users to dynamically manipulate input features (Population, Climate)
and see real-time forecasts of Total Water Demand using the trained
Gradient Boosting Regressor model.
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ─── Configuration ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WaterDemand Forecaster",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).resolve().parent
PROC_FILE = BASE_DIR / "dataset" / "processed_data" / "water_demand_processed.csv"
MODEL_FILE = BASE_DIR / "outputs" / "results" / "best_model.joblib"

# ─── Load Resources ───────────────────────────────────────────────────────────
@st.cache_resource
def load_assets():
    try:
        model_data = joblib.load(MODEL_FILE)
        model = model_data["model"]
        scaler = model_data.get("scaler", None)
        feat_cols = model_data.get("feature_cols", [])
        df_proc = pd.read_csv(PROC_FILE)
        return model, scaler, feat_cols, df_proc
    except Exception as e:
        return None, None, None, None

model, scaler, feature_cols, df_proc = load_assets()

# ─── UI Layout ────────────────────────────────────────────────────────────────
st.title("💧 Urban Water Demand Forecaster")
st.markdown("""
This interactive system uses the **Gradient Boosting** Machine Learning model trained on 
historical World Bank data to forecast structural water demand. 
""")

if model is None or df_proc is None:
    st.error("Model or Processed Data missing. Run `python src/model.py` first.")
    st.stop()


# ─── Sidebar Controls ─────────────────────────────────────────────────────────
st.sidebar.header("⚙️ Forecast Parameters")
st.sidebar.markdown("Adjust these sliders to simulate different city profiles & climates:")

# Extract realistic ranges from processed data
pop_min, pop_max = float(df_proc["Population"].min()), float(df_proc["Population"].max())
pop_mean = float(df_proc["Population"].median())

urb_min, urb_max = float(df_proc["Urban_Percentage"].min()), float(df_proc["Urban_Percentage"].max())
urb_mean = float(df_proc["Urban_Percentage"].median())

rain_min, rain_max = float(df_proc["Rainfall"].min()), float(df_proc["Rainfall"].max())
rain_mean = float(df_proc["Rainfall"].median())

temp_min, temp_max = float(df_proc["Temperature"].min()), float(df_proc["Temperature"].max())
temp_mean = float(df_proc["Temperature"].median())

# Sliders
in_pop   = st.sidebar.slider("Total Population", pop_min, pop_max, pop_mean, step=100000.0, format="%d")
in_urb   = st.sidebar.slider("Urbanization (%)", urb_min, urb_max, urb_mean, step=1.0)
in_rain  = st.sidebar.slider("Annual Rainfall (mm)", rain_min, rain_max, rain_mean, step=10.0)
in_temp  = st.sidebar.slider("Average Temp (°C)", temp_min, temp_max, temp_mean, step=0.1)

# Default derived metrics
in_year = 2030  # Forecasting target year
in_hh   = in_pop * 200 / 1e6 * 0.20
in_ind  = in_pop * 200 / 1e6 * 0.20
in_agr  = in_pop * 200 / 1e6 * 0.60
in_res  = 60.0
in_gw   = 15.0


# ─── Forecasting Logic ────────────────────────────────────────────────────────

input_data = {
    "Year": in_year,
    "Population": in_pop,
    "Urban_Percentage": in_urb,
    "Rainfall": in_rain,
    "Temperature": in_temp,
    "Household_Water_Consumption": in_hh,
    "Industrial_Water_Consumption": in_ind,
    "Agricultural_Water_Consumption": in_agr,
    "Reservoir_Level": in_res,
    "Groundwater_Level": in_gw,
}

# If the model expects engineered features, we need to artificially calculate them
if "Population_Urban" in feature_cols:
    input_data["Population_Urban"] = in_pop * (in_urb / 100.0)
if "Years_Since_1990" in feature_cols:
    input_data["Years_Since_1990"] = in_year - 1990

input_df = pd.DataFrame([input_data])

# Fill any missing columns required by the exact model with their medians
for col in feature_cols:
    if col not in input_df.columns:
        input_df[col] = df_proc[col].median() if col in df_proc.columns else 0.0

# Align columns to exactly what the model expects
input_df = input_df[feature_cols]
# Apply scaling if the model was trained with it
pred_input = input_df.copy()
if scaler is not None:
    pred_input = pd.DataFrame(scaler.transform(pred_input), columns=pred_input.columns)

# Run Prediction
prediction = model.predict(pred_input)[0]

# ─── Results Display ──────────────────────────────────────────────────────────
st.markdown("---")
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📊 Model Forecast")
    st.metric(label="Predicted Daily Urban Water Demand", 
              value=f"{prediction:,.0f} Million L/day",
              delta="Target Year: 2030")
    
    st.info("""
    **How It Is Forecasting:**
    
    1. **Data Capture:** It locks in your chosen global inputs (Population, Urbanization %, Climate).
    2. **Gradient Boosting Inference:** It passes your sliders through an ensemble of hundreds of decision trees (`best_model.joblib`) trained on 20 years of real World Bank historical data.
    3. **Output:** It calculates the statistically accurate water volume required based on non-linear historical correlations.
    """)

with col2:
    target_pop = in_pop
    
    # Simple mathematical projection purely for visualization of scale
    scenarios = [target_pop * 0.5, target_pop * 0.8, target_pop, target_pop * 1.2, target_pop * 1.5]
    scen_labels = ["-50% Pop", "-20% Pop", "Current Input", "+20% Pop", "+50% Pop"]
    scen_preds = []
    
    for p in scenarios:
        row = input_df.copy()
        row["Population"] = p
        
        # Recalculate derived base sectors relative to population, ONLY if expected
        if "Household_Water_Consumption" in feature_cols:
            row["Household_Water_Consumption"] = p * 200 / 1e6 * 0.20
        if "Industrial_Water_Consumption" in feature_cols:
            row["Industrial_Water_Consumption"] = p * 200 / 1e6 * 0.20
        if "Agricultural_Water_Consumption" in feature_cols:
            row["Agricultural_Water_Consumption"] = p * 200 / 1e6 * 0.60
        if "Population_Urban" in feature_cols:
            row["Population_Urban"] = p * (in_urb / 100.0)
            
        row = row[feature_cols] # Strictly enforce feature shape
        
        if scaler is not None:
            row_scaled = pd.DataFrame(scaler.transform(row), columns=row.columns)
            scen_preds.append(model.predict(row_scaled)[0])
        else:
            scen_preds.append(model.predict(row)[0])

    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ['#94a3b8']*2 + ['#3b82f6'] + ['#ef4444']*2
    ax.bar(scen_labels, scen_preds, color=colors, alpha=0.8)
    
    ax.set_ylabel("Predicted Demand (ML/day)")
    ax.set_title("Sensitivity: How Population Shifts the Forecast", fontweight='bold')
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    
    st.pyplot(fig)

st.markdown("---")
st.markdown("### 🔧 Project Technical Pipeline")
st.markdown("""
1. **`fetch_real_data.py`**: Pulled raw, historical data directly from World Bank Open Data via REST API.
2. **`preprocessing.py`**: Cleaned, dropped NaN values, built target proxy metrics, and scaled outputs via Min-Max Normalization.
3. **`model.py`**: Handled Training/Test splits and ran Cross-Validation on Linear Regressor, Random Forest, and Gradient Boosting algorithms to find the perfect predictor.
""")
