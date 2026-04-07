"""
preprocessing.py
================
WaterDemand Mini Project — Data Science
-----------------------------------------
Handles:
  1. Loading REAL dataset (from World Bank API via fetch_real_data.py)
  2. Handling missing values
  3. Feature engineering
  4. Normalization
  5. Saving cleaned dataset to processed_data/

NOTE: Real data must be fetched first by running:
      python src/fetch_real_data.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR       = Path(__file__).resolve().parent.parent
RAW_DATA_DIR   = BASE_DIR / "dataset" / "raw_data"
PROC_DATA_DIR  = BASE_DIR / "dataset" / "processed_data"
RAW_FILE       = RAW_DATA_DIR  / "water_demand_raw.csv"
PROC_FILE      = PROC_DATA_DIR / "water_demand_processed.csv"

# ─── Ensure directories exist ─────────────────────────────────────────────────
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROC_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Required columns
REQUIRED_COLS = [
    "Year", "Population", "Urban_Percentage", "Rainfall", "Temperature",
    "Household_Water_Consumption", "Industrial_Water_Consumption",
    "Agricultural_Water_Consumption", "Reservoir_Level", "Groundwater_Level",
    "Total_Water_Demand",
]


# ══════════════════════════════════════════════════════════════════════════════
# 1. LOAD REAL RAW DATA
# ══════════════════════════════════════════════════════════════════════════════

def load_raw_data() -> pd.DataFrame:
    """
    Load the REAL dataset downloaded from World Bank API.
    Raises FileNotFoundError if not present — run fetch_real_data.py first.
    """
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"\n[ERROR] Real dataset not found at:\n  {RAW_FILE}\n\n"
            "Please run first:\n  python src/fetch_real_data.py\n"
        )
    df = pd.read_csv(RAW_FILE)
    print(f"[INFO] Real dataset loaded → {RAW_FILE}  shape={df.shape}")

    # Ensure all required columns exist
    missing_cols = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing_cols:
        print(f"[WARN] Missing required columns: {missing_cols}")
        for col in missing_cols:
            df[col] = np.nan

    return df


# ══════════════════════════════════════════════════════════════════════════════
# 3. HANDLE MISSING VALUES
# ══════════════════════════════════════════════════════════════════════════════

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values using column median (robust to outliers)."""
    missing_before = df.isnull().sum().sum()
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
    missing_after = df.isnull().sum().sum()
    print(f"[INFO] Missing values: {missing_before} → {missing_after}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 4. FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════════════════════

def feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    """Create derived features that improve model performance."""
    df = df.copy()

    # Population density proxy
    df["Population_Urban"] = df["Population"] * df["Urban_Percentage"] / 100

    # Water stress index (demand vs reservoir availability)
    df["Water_Stress_Index"] = df["Total_Water_Demand"] / (df["Reservoir_Level"] + 1)

    # Total supply proxy
    df["Total_Supply"] = df["Reservoir_Level"] + df["Groundwater_Level"] * 3

    # Demand per capita (litres/day/person)
    df["Per_Capita_Demand"] = (df["Total_Water_Demand"] * 1_000_000) / df["Population"]

    # Year relative to 1990 baseline
    df["Years_Since_1990"] = df["Year"] - 1990

    print(f"[INFO] Feature engineering complete. Columns: {list(df.columns)}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 5. NORMALIZE FEATURES
# ══════════════════════════════════════════════════════════════════════════════

def normalize_features(df: pd.DataFrame, exclude_cols=None) -> pd.DataFrame:
    """Min-Max normalize numerical columns (excluding target and categorical)."""
    if exclude_cols is None:
        exclude_cols = ["Year", "Total_Water_Demand"]

    df_norm = df.copy()
    numeric_cols = df_norm.select_dtypes(include=[np.number]).columns
    cols_to_norm = [c for c in numeric_cols if c not in exclude_cols]

    for col in cols_to_norm:
        col_min = df_norm[col].min()
        col_max = df_norm[col].max()
        rng_val = col_max - col_min
        if rng_val > 0:
            df_norm[col] = (df_norm[col] - col_min) / rng_val

    print(f"[INFO] Normalized {len(cols_to_norm)} feature columns.")
    return df_norm


# ══════════════════════════════════════════════════════════════════════════════
# 6. SAVE PROCESSED DATA
# ══════════════════════════════════════════════════════════════════════════════

def save_processed(df: pd.DataFrame) -> None:
    df.to_csv(PROC_FILE, index=False)
    print(f"[INFO] Processed dataset saved → {PROC_FILE}  shape={df.shape}")


# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def run_preprocessing_pipeline() -> pd.DataFrame:
    """Run the full preprocessing pipeline end-to-end."""
    print("\n" + "="*60)
    print("  WaterDemand — Data Preprocessing Pipeline")
    print("="*60)

    df = load_raw_data()
    df = handle_missing_values(df)
    df = feature_engineering(df)
    save_processed(df)

    print("\n[DONE] Preprocessing pipeline complete.")
    print(f"       Output → {PROC_FILE}")
    return df


if __name__ == "__main__":
    run_preprocessing_pipeline()
