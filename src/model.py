"""
model.py
========
WaterDemand Mini Project — Data Science
-----------------------------------------
Machine Learning Pipeline:
  1. Load processed dataset
  2. Prepare features and target
  3. Train/test split
  4. Train:
       - Linear Regression
       - Random Forest Regressor
       - Gradient Boosting Regressor
  5. Evaluate each model (R², MAE, RMSE)
  6. Select best model
  7. Save results → outputs/results/
  8. Save trained model → outputs/results/best_model.joblib
  9. Feature importance plot
"""

import warnings
warnings.filterwarnings("ignore")

import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import joblib
from pathlib import Path

from sklearn.linear_model    import LinearRegression
from sklearn.ensemble        import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics         import r2_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing   import StandardScaler

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent.parent
PROC_FILE   = BASE_DIR / "dataset" / "processed_data" / "water_demand_processed.csv"
RESULTS_DIR = BASE_DIR / "outputs" / "results"
GRAPHS_DIR  = BASE_DIR / "outputs" / "graphs"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

# ─── Features & Target ───────────────────────────────────────────────────────
FEATURE_COLS = [
    "Population",
    "Urban_Percentage",
    "Rainfall",
    "Temperature",
    "Reservoir_Level",
    "Groundwater_Level",
    "Years_Since_1990",
    "Population_Urban",
    "Total_Supply",
    "Per_Capita_Demand",
]
TARGET_COL = "Total_Water_Demand"

BG_COLOR = "#f8fafc"

def _setup_style():
    plt.rcParams.update({
        "figure.facecolor": BG_COLOR,
        "axes.facecolor":   BG_COLOR,
        "axes.edgecolor":   "#cbd5e1",
        "grid.color":       "#e2e8f0",
        "grid.linestyle":   "--",
        "grid.alpha":       0.7,
        "font.size":        11,
        "axes.titlesize":   14,
        "axes.labelsize":   12,
    })


# ══════════════════════════════════════════════════════════════════════════════
# 1. LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════

def load_processed_data() -> pd.DataFrame:
    if not PROC_FILE.exists():
        raise FileNotFoundError(
            f"Processed data not found at {PROC_FILE}. "
            "Run src/preprocessing.py first."
        )
    df = pd.read_csv(PROC_FILE)
    print(f"[INFO] Loaded processed data → shape={df.shape}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# 2. PREPARE FEATURES
# ══════════════════════════════════════════════════════════════════════════════

def prepare_features(df: pd.DataFrame):
    available_features = [c for c in FEATURE_COLS if c in df.columns]
    print(f"[INFO] Using features: {available_features}")

    X = df[available_features].copy()
    y = df[TARGET_COL].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc  = scaler.transform(X_test)

    print(f"[INFO] Train size={len(X_train)}  Test size={len(X_test)}")
    return X_train, X_test, y_train, y_test, X_train_sc, X_test_sc, scaler, available_features


# ══════════════════════════════════════════════════════════════════════════════
# 3. DEFINE MODELS
# ══════════════════════════════════════════════════════════════════════════════

def get_models() -> dict:
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=200, max_depth=12,
            min_samples_split=3, random_state=42, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=200, learning_rate=0.08,
            max_depth=5, subsample=0.85, random_state=42
        ),
    }


# ══════════════════════════════════════════════════════════════════════════════
# 4. TRAIN & EVALUATE
# ══════════════════════════════════════════════════════════════════════════════

def train_and_evaluate(models, X_train, X_test, y_train, y_test,
                       X_train_sc, X_test_sc) -> pd.DataFrame:
    results = []

    for name, model in models.items():
        print(f"\n[TRAINING] {name}...")

        # Linear Regression uses scaled data; tree models use raw
        if "Linear" in name:
            model.fit(X_train_sc, y_train)
            y_pred = model.predict(X_test_sc)
            cv_scores = cross_val_score(model, X_train_sc, y_train, cv=5,
                                        scoring="r2", n_jobs=-1)
        else:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            cv_scores = cross_val_score(model, X_train, y_train, cv=5,
                                        scoring="r2", n_jobs=-1)

        r2   = r2_score(y_test, y_pred)
        mae  = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        cv_mean = cv_scores.mean()

        print(f"   R²={r2:.4f}  MAE={mae:.4f}  RMSE={rmse:.4f}  CV-R²={cv_mean:.4f}")
        results.append({
            "Model":  name,
            "R2":     round(r2,   4),
            "MAE":    round(mae,  4),
            "RMSE":   round(rmse, 4),
            "CV_R2":  round(cv_mean, 4),
        })

    return pd.DataFrame(results)


# ══════════════════════════════════════════════════════════════════════════════
# 5. SELECT BEST MODEL
# ══════════════════════════════════════════════════════════════════════════════

def select_best_model(results_df: pd.DataFrame, models: dict,
                      X_train, X_test, y_train, y_test,
                      X_train_sc, X_test_sc):
    best_row   = results_df.loc[results_df["R2"].idxmax()]
    best_name  = best_row["Model"]
    best_model = models[best_name]

    print(f"\n[BEST MODEL] {best_name}  R²={best_row['R2']}")

    # Re-fit to ensure clean state
    if "Linear" in best_name:
        best_model.fit(X_train_sc, y_train)
        y_pred = best_model.predict(X_test_sc)
    else:
        best_model.fit(X_train, y_train)
        y_pred = best_model.predict(X_test)

    return best_name, best_model, y_pred


# ══════════════════════════════════════════════════════════════════════════════
# 6. SAVE RESULTS
# ══════════════════════════════════════════════════════════════════════════════

def save_results(results_df: pd.DataFrame, best_name: str,
                 y_test, y_pred, feature_cols: list):
    # ── Model comparison CSV ──────────────────────────────────────────────────
    csv_path = RESULTS_DIR / "model_results.csv"
    results_df.to_csv(csv_path, index=False)
    print(f"[SAVED] {csv_path}")

    # ── Evaluation metrics text ───────────────────────────────────────────────
    best = results_df[results_df["Model"] == best_name].iloc[0]
    txt_path = RESULTS_DIR / "evaluation_metrics.txt"
    with open(txt_path, "w") as f:
        f.write("=" * 55 + "\n")
        f.write("  WaterDemand — Model Evaluation Metrics\n")
        f.write("=" * 55 + "\n\n")
        f.write(results_df.to_string(index=False))
        f.write("\n\n")
        f.write(f"BEST MODEL : {best_name}\n")
        f.write(f"R² Score   : {best['R2']}\n")
        f.write(f"MAE        : {best['MAE']} million L/day\n")
        f.write(f"RMSE       : {best['RMSE']} million L/day\n")
    print(f"[SAVED] {txt_path}")

    # ── Predicted vs Actual CSV ───────────────────────────────────────────────
    pred_df = pd.DataFrame({"Actual": y_test.values, "Predicted": y_pred})
    pred_path = RESULTS_DIR / "predictions.csv"
    pred_df.to_csv(pred_path, index=False)
    print(f"[SAVED] {pred_path}")

    return best


# ══════════════════════════════════════════════════════════════════════════════
# 7. PLOTS
# ══════════════════════════════════════════════════════════════════════════════

def plot_model_comparison(results_df: pd.DataFrame):
    _setup_style()
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    metrics   = ["R2", "MAE", "RMSE"]
    colors    = ["#22c55e", "#ef4444", "#f97316"]
    labels    = ["R² Score (higher = better)", "MAE (lower = better)", "RMSE (lower = better)"]

    for ax, metric, color, label in zip(axes, metrics, colors, labels):
        bars = ax.bar(results_df["Model"], results_df[metric],
                      color=color, alpha=0.85, edgecolor="white")
        ax.set_title(label, fontweight="bold")
        ax.set_ylabel(metric)
        ax.grid(True, axis="y")
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + h * 0.01,
                    f"{h:.3f}", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.tick_params(axis="x", rotation=15)

    fig.suptitle("Model Performance Comparison", fontsize=15, fontweight="bold")
    fig.tight_layout()
    path = GRAPHS_DIR / "model_comparison.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[SAVED] {path}")


def plot_actual_vs_predicted(y_test, y_pred, best_name: str):
    _setup_style()
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(y_test, y_pred, color="#3b82f6", alpha=0.65,
               edgecolors="white", linewidths=0.3, s=55)
    mn = min(y_test.min(), y_pred.min())
    mx = max(y_test.max(), y_pred.max())
    ax.plot([mn, mx], [mn, mx], color="#ef4444", linewidth=2, label="Perfect Fit")
    ax.set_xlabel("Actual Water Demand (million L/day)")
    ax.set_ylabel("Predicted Water Demand (million L/day)")
    ax.set_title(f"Actual vs Predicted — {best_name}", fontweight="bold")
    ax.legend()
    ax.grid(True)
    r2 = r2_score(y_test, y_pred)
    ax.text(0.05, 0.95, f"R² = {r2:.4f}", transform=ax.transAxes,
            fontsize=12, verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))
    fig.tight_layout()
    path = RESULTS_DIR / "actual_vs_predicted.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[SAVED] {path}")


def plot_feature_importance(best_model, feature_cols: list, best_name: str):
    if not hasattr(best_model, "feature_importances_"):
        print("[INFO] Feature importance not available for this model type.")
        return

    _setup_style()
    importances = best_model.feature_importances_
    fi_df = pd.DataFrame({"Feature": feature_cols, "Importance": importances})
    fi_df = fi_df.sort_values("Importance", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 7))
    colors = plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(fi_df)))
    bars = ax.barh(fi_df["Feature"], fi_df["Importance"],
                   color=colors, edgecolor="white")
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.002, bar.get_y() + bar.get_height() / 2,
                f"{w:.3f}", va="center", fontsize=10)
    ax.set_xlabel("Feature Importance Score")
    ax.set_title(f"Feature Importance — {best_name}", fontweight="bold")
    ax.grid(True, axis="x")
    fig.tight_layout()
    path = RESULTS_DIR / "feature_importance.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[SAVED] {path}")

    # Save CSV too
    fi_df.sort_values("Importance", ascending=False).to_csv(
        RESULTS_DIR / "feature_importance.csv", index=False
    )
    print(f"[SAVED] {RESULTS_DIR / 'feature_importance.csv'}")


def plot_residuals(y_test, y_pred, best_name: str):
    _setup_style()
    residuals = y_test.values - y_pred

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    axes[0].scatter(y_pred, residuals, color="#8b5cf6", alpha=0.65,
                    edgecolors="white", linewidths=0.3, s=45)
    axes[0].axhline(0, color="#ef4444", linewidth=1.5, linestyle="--")
    axes[0].set_xlabel("Predicted Values")
    axes[0].set_ylabel("Residuals")
    axes[0].set_title("Residuals vs Predicted", fontweight="bold")
    axes[0].grid(True)

    axes[1].hist(residuals, bins=30, color="#8b5cf6", edgecolor="white",
                 linewidth=0.5, alpha=0.85)
    axes[1].axvline(0, color="#ef4444", linewidth=1.5, linestyle="--")
    axes[1].set_xlabel("Residual Value")
    axes[1].set_ylabel("Count")
    axes[1].set_title("Residuals Distribution", fontweight="bold")
    axes[1].grid(True)

    fig.suptitle(f"Residual Analysis — {best_name}", fontsize=14, fontweight="bold")
    fig.tight_layout()
    path = RESULTS_DIR / "residual_analysis.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[SAVED] {path}")


# ══════════════════════════════════════════════════════════════════════════════
# 8. SAVE MODEL
# ══════════════════════════════════════════════════════════════════════════════

def save_model(best_model, scaler, feature_cols: list, best_name: str):
    bundle = {
        "model":        best_model,
        "scaler":       scaler,
        "feature_cols": feature_cols,
        "model_name":   best_name,
    }
    path = RESULTS_DIR / "best_model.joblib"
    joblib.dump(bundle, path)
    print(f"[SAVED] Model bundle → {path}")


# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def run_model_pipeline():
    print("\n" + "="*60)
    print("  WaterDemand — Machine Learning Pipeline")
    print("="*60)

    df = load_processed_data()
    (X_train, X_test, y_train, y_test,
     X_train_sc, X_test_sc, scaler, feat_cols) = prepare_features(df)

    models     = get_models()
    results_df = train_and_evaluate(models, X_train, X_test, y_train, y_test,
                                    X_train_sc, X_test_sc)

    best_name, best_model, y_pred = select_best_model(
        results_df, models, X_train, X_test, y_train, y_test, X_train_sc, X_test_sc
    )

    save_results(results_df, best_name, y_test, y_pred, feat_cols)
    plot_model_comparison(results_df)
    plot_actual_vs_predicted(y_test, y_pred, best_name)
    plot_feature_importance(best_model, feat_cols, best_name)
    plot_residuals(y_test, y_pred, best_name)
    save_model(best_model, scaler, feat_cols, best_name)

    print("\n" + "="*60)
    print("  FINAL MODEL RESULTS")
    print("="*60)
    print(results_df.to_string(index=False))
    print(f"\n  Best Model : {best_name}")
    print(f"  Results    → {RESULTS_DIR}")
    print("="*60)


if __name__ == "__main__":
    run_model_pipeline()
