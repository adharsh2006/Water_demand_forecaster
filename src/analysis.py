"""
analysis.py
===========
WaterDemand Mini Project — Data Science
-----------------------------------------
Exploratory Data Analysis (EDA):
  1. Summary statistics
  2. Correlation heatmap
  3. Population vs Total Water Demand
  4. Rainfall vs Total Water Demand
  5. Water Demand Trend over Years
  6. Forecast trend graph
  7. Feature distribution plots

All graphs saved to outputs/graphs/
"""

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parent.parent
PROC_FILE     = BASE_DIR / "dataset" / "processed_data" / "water_demand_processed.csv"
RAW_FILE      = BASE_DIR / "dataset" / "raw_data"       / "water_demand_raw.csv"
GRAPHS_DIR    = BASE_DIR / "outputs" / "graphs"
GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

# ─── Plot style ───────────────────────────────────────────────────────────────
PALETTE   = "#1a73e8"
BG_COLOR  = "#f8fafc"
GRID_CLR  = "#e2e8f0"

def _setup_style():
    plt.rcParams.update({
        "figure.facecolor":  BG_COLOR,
        "axes.facecolor":    BG_COLOR,
        "axes.edgecolor":    "#cbd5e1",
        "axes.labelcolor":   "#1e293b",
        "axes.titlecolor":   "#1e293b",
        "xtick.color":       "#64748b",
        "ytick.color":       "#64748b",
        "grid.color":        GRID_CLR,
        "grid.linestyle":    "--",
        "grid.alpha":        0.7,
        "font.family":       "DejaVu Sans",
        "font.size":         11,
        "axes.titlesize":    14,
        "axes.labelsize":    12,
    })


def _save(fig: plt.Figure, filename: str):
    path = GRAPHS_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[SAVED] {path}")


# ══════════════════════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════

def load_data() -> pd.DataFrame:
    """Load processed data; fall back to raw if processed doesn't exist."""
    if PROC_FILE.exists():
        df = pd.read_csv(PROC_FILE)
        print(f"[INFO] Loaded processed data → shape={df.shape}")
    elif RAW_FILE.exists():
        df = pd.read_csv(RAW_FILE)
        print(f"[INFO] Loaded raw data (processed not found) → shape={df.shape}")
    else:
        raise FileNotFoundError(
            "No dataset found. Run src/preprocessing.py first."
        )
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 1. SUMMARY STATISTICS
# ══════════════════════════════════════════════════════════════════════════════

def print_summary(df: pd.DataFrame):
    print("\n─── Dataset Info ───────────────────────────────────────")
    print(df.info())
    print("\n─── Summary Statistics ─────────────────────────────────")
    print(df.describe().round(2).to_string())
    print("\n─── Missing Values ─────────────────────────────────────")
    print(df.isnull().sum())


# ══════════════════════════════════════════════════════════════════════════════
# 2. CORRELATION HEATMAP
# ══════════════════════════════════════════════════════════════════════════════

def plot_correlation_heatmap(df: pd.DataFrame):
    _setup_style()
    numeric_df = df.select_dtypes(include=[np.number])
    corr = numeric_df.corr()

    fig, ax = plt.subplots(figsize=(14, 10))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(
        corr, mask=mask, annot=True, fmt=".2f",
        cmap="RdYlGn", center=0,
        linewidths=0.5, linecolor="#e2e8f0",
        ax=ax, annot_kws={"size": 9}
    )
    ax.set_title("Feature Correlation Heatmap", fontweight="bold", pad=14)
    fig.tight_layout()
    _save(fig, "correlation_heatmap.png")


# ══════════════════════════════════════════════════════════════════════════════
# 3. POPULATION VS WATER DEMAND
# ══════════════════════════════════════════════════════════════════════════════

def plot_population_vs_demand(df: pd.DataFrame):
    _setup_style()
    fig, ax = plt.subplots(figsize=(10, 6))

    sc = ax.scatter(
        df["Population"], df["Total_Water_Demand"],
        c=df["Year"], cmap="viridis", alpha=0.75,
        edgecolors="white", linewidths=0.4, s=60
    )
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("Year", color="#1e293b")

    # Trend line
    z = np.polyfit(df["Population"], df["Total_Water_Demand"], 1)
    p = np.poly1d(z)
    xs = np.linspace(df["Population"].min(), df["Population"].max(), 200)
    ax.plot(xs, p(xs), color="#ef4444", linewidth=2, linestyle="--", label="Trend Line")

    ax.set_xlabel("Population")
    ax.set_ylabel("Total Water Demand (million L/day)")
    ax.set_title("Population vs Total Water Demand", fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    _save(fig, "population_vs_water_demand.png")


# ══════════════════════════════════════════════════════════════════════════════
# 4. RAINFALL VS WATER DEMAND
# ══════════════════════════════════════════════════════════════════════════════

def plot_rainfall_vs_demand(df: pd.DataFrame):
    _setup_style()
    fig, ax = plt.subplots(figsize=(10, 6))

    ax.scatter(
        df["Rainfall"], df["Total_Water_Demand"],
        color="#3b82f6", alpha=0.65,
        edgecolors="white", linewidths=0.4, s=55
    )

    z = np.polyfit(df["Rainfall"], df["Total_Water_Demand"], 1)
    p = np.poly1d(z)
    xs = np.linspace(df["Rainfall"].min(), df["Rainfall"].max(), 200)
    ax.plot(xs, p(xs), color="#f97316", linewidth=2, linestyle="--", label="Trend Line")

    ax.set_xlabel("Annual Rainfall (mm)")
    ax.set_ylabel("Total Water Demand (million L/day)")
    ax.set_title("Rainfall vs Total Water Demand", fontweight="bold")
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    _save(fig, "rainfall_vs_water_demand.png")


# ══════════════════════════════════════════════════════════════════════════════
# 5. WATER DEMAND TREND (Year vs Demand)
# ══════════════════════════════════════════════════════════════════════════════

def plot_demand_trend(df: pd.DataFrame):
    _setup_style()
    yearly = df.groupby("Year")["Total_Water_Demand"].mean().reset_index()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.fill_between(yearly["Year"], yearly["Total_Water_Demand"],
                    alpha=0.18, color="#1a73e8")
    ax.plot(yearly["Year"], yearly["Total_Water_Demand"],
            color="#1a73e8", linewidth=2.5, marker="o", markersize=5, label="Avg Demand")

    # Rolling average
    yearly["Rolling"] = yearly["Total_Water_Demand"].rolling(3, center=True).mean()
    ax.plot(yearly["Year"], yearly["Rolling"],
            color="#ef4444", linewidth=2, linestyle="--", label="3-yr Rolling Avg")

    ax.set_xlabel("Year")
    ax.set_ylabel("Avg Total Water Demand (million L/day)")
    ax.set_title("Urban Water Demand Trend Over Years", fontweight="bold")
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    _save(fig, "water_demand_trend.png")


# ══════════════════════════════════════════════════════════════════════════════
# 6. FORECAST GRAPH (simple linear extrapolation)
# ══════════════════════════════════════════════════════════════════════════════

def plot_forecast(df: pd.DataFrame, forecast_years: int = 10):
    _setup_style()
    yearly = df.groupby("Year")["Total_Water_Demand"].mean().reset_index()
    years  = yearly["Year"].values
    demand = yearly["Total_Water_Demand"].values

    # Fit linear trend
    z = np.polyfit(years, demand, 1)
    p = np.poly1d(z)

    future_years  = np.arange(years.max() + 1, years.max() + forecast_years + 1)
    all_years     = np.concatenate([years, future_years])
    forecast_vals = p(future_years)
    hist_fit      = p(years)

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(years, demand, color="#1a73e8", linewidth=2.5,
            marker="o", markersize=5, label="Historical Demand")
    ax.plot(years, hist_fit, color="#9ca3af", linewidth=1.5,
            linestyle="--", label="Historical Trend Fit")
    ax.plot(future_years, forecast_vals, color="#ef4444", linewidth=2.5,
            marker="s", markersize=5, linestyle="--", label=f"Forecast ({forecast_years} yrs)")
    ax.fill_between(future_years,
                    forecast_vals * 0.92, forecast_vals * 1.08,
                    alpha=0.15, color="#ef4444", label="±8% Confidence Band")
    ax.axvline(years.max(), color="#64748b", linewidth=1, linestyle=":")
    ax.set_xlabel("Year")
    ax.set_ylabel("Total Water Demand (million L/day)")
    ax.set_title(f"Water Demand Forecast — Next {forecast_years} Years", fontweight="bold")
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    _save(fig, "forecast_graph.png")


# ══════════════════════════════════════════════════════════════════════════════
# 7. FEATURE DISTRIBUTIONS
# ══════════════════════════════════════════════════════════════════════════════

def plot_feature_distributions(df: pd.DataFrame):
    _setup_style()
    base_cols = [
        "Population", "Urban_Percentage", "Rainfall", "Temperature",
        "Household_Water_Consumption", "Industrial_Water_Consumption",
        "Agricultural_Water_Consumption", "Reservoir_Level",
        "Groundwater_Level", "Total_Water_Demand"
    ]
    cols = [c for c in base_cols if c in df.columns]

    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()
    colors = sns.color_palette("husl", len(cols))

    for i, col in enumerate(cols):
        axes[i].hist(df[col].dropna(), bins=25, color=colors[i],
                     edgecolor="white", linewidth=0.5)
        axes[i].set_title(col.replace("_", " "), fontsize=10, fontweight="bold")
        axes[i].set_xlabel("")
        axes[i].grid(True, alpha=0.5)

    for j in range(len(cols), len(axes)):
        axes[j].set_visible(False)

    fig.suptitle("Feature Distributions — WaterDemand Dataset",
                 fontsize=15, fontweight="bold", y=1.01)
    fig.tight_layout()
    _save(fig, "feature_distributions.png")


# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def run_analysis_pipeline():
    print("\n" + "="*60)
    print("  WaterDemand — Exploratory Data Analysis")
    print("="*60)

    df = load_data()
    print_summary(df)

    print("\n[INFO] Generating graphs...")
    plot_correlation_heatmap(df)
    plot_population_vs_demand(df)
    plot_rainfall_vs_demand(df)
    plot_demand_trend(df)
    plot_forecast(df)
    plot_feature_distributions(df)

    print(f"\n[DONE] All graphs saved to {GRAPHS_DIR}")


if __name__ == "__main__":
    run_analysis_pipeline()
