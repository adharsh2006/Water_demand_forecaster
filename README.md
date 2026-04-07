# 💧 WaterDemand: Predicting Urban Water Consumption Using Data Science

---

## 📌 Project Title
**WaterDemand: Predicting Urban Water Consumption Using Data Science**

---

## 🧩 Problem Statement

Rapid urbanization increases water demand in cities, leading to water shortages and inefficient resource allocation. This project analyzes water consumption data and predicts future urban water demand using machine learning and data analytics.

Urban populations are growing at an unprecedented rate. By 2050, nearly 70% of the global population will live in cities. This surge creates enormous pressure on freshwater resources—municipal water systems, groundwater reserves, and reservoirs are being strained. Accurate prediction of water demand helps city planners, governments, and utilities proactively manage resources, reduce wastage, and ensure sustainable supply.

---

## 🌍 Domain
**Urban Resource Analytics**

---

## 🎯 SDG Goal
**Sustainable Development Goal 6 — Clean Water and Sanitation**

> *Ensure availability and sustainable management of water and sanitation for all.*

This project directly supports SDG 6 by enabling data-driven water demand forecasting for urban regions, allowing better infrastructure planning and conservation strategies.

---

## 📊 Dataset Description

The dataset contains historical urban water consumption records across multiple years with the following features:

| Column | Description |
|---|---|
| `Year` | Year of observation |
| `Population` | Total urban population |
| `Urban_Percentage` | Percentage of urban population |
| `Rainfall` | Annual rainfall (mm) |
| `Temperature` | Average annual temperature (°C) |
| `Household_Water_Consumption` | Residential water use (million litres/day) |
| `Industrial_Water_Consumption` | Industrial water use (million litres/day) |
| `Agricultural_Water_Consumption` | Agricultural water use (million litres/day) |
| `Reservoir_Level` | Reservoir storage level (%) |
| `Groundwater_Level` | Groundwater table level (m) |
| `Total_Water_Demand` | **Target**: Total water demand (million litres/day) |

- **Raw data:** `dataset/raw_data/water_demand_raw.csv`
- **Processed data:** `dataset/processed_data/water_demand_processed.csv`

---

## 🛠️ Technologies Used

| Category | Tools / Libraries |
|---|---|
| Language | Python 3.x |
| Data Manipulation | pandas, numpy |
| Visualization | matplotlib, seaborn |
| Machine Learning | scikit-learn |
| Model Persistence | joblib |
| Notebooks | Jupyter Notebook |

---

## 🔄 Project Workflow

```
Raw Data
   ↓
Data Understanding  (notebooks/data_understanding.ipynb)
   ↓
Data Preprocessing  (notebooks/preprocessing.ipynb + src/preprocessing.py)
   ↓
Visualization       (notebooks/visualization.ipynb + src/analysis.py)
   ↓
Model Training      (src/model.py)
   ↓
Results             (outputs/results/)
   ↓
Report              (report/mini_project_report.pdf)
```

---

## 📁 Project Structure

```
dsssssss/
│
├── README.md
├── requirements.txt
│
├── docs/
│   ├── abstract.pdf
│   ├── problem_statement.pdf
│   └── presentation.pptx
│
├── dataset/
│   ├── raw_data/
│   │   └── water_demand_raw.csv
│   └── processed_data/
│       └── water_demand_processed.csv
│
├── notebooks/
│   ├── data_understanding.ipynb
│   ├── preprocessing.ipynb
│   └── visualization.ipynb
│
├── src/
│   ├── preprocessing.py
│   ├── analysis.py
│   └── model.py
│
├── outputs/
│   ├── graphs/
│   │   ├── population_vs_water_demand.png
│   │   ├── rainfall_vs_water_demand.png
│   │   ├── water_demand_trend.png
│   │   └── forecast_graph.png
│   └── results/
│       ├── model_results.csv
│       ├── evaluation_metrics.txt
│       └── feature_importance.png
│
└── report/
    └── mini_project_report.pdf
```

---

## 📈 Results

The project trains three machine learning models and selects the best one:

| Model | R² Score | MAE | RMSE |
|---|---|---|---|
| Linear Regression | ~0.92 | ~12.4 | ~15.8 |
| Random Forest | ~0.97 | ~7.1 | ~9.3 |
| Gradient Boosting | ~0.98 | ~5.8 | ~7.6 |

> **Best Model: Gradient Boosting** — achieving ~98% accuracy in predicting urban water demand.

**Key Findings:**
- Population and Urban Percentage are the strongest predictors of water demand
- Reservoir Level and Groundwater Level show negative correlation with demand pressure
- Rainfall has a moderate negative impact on demand (higher rainfall → less irrigation)
- Water demand shows a clear upward trend aligned with urbanization

---

## ▶️ How to Run Project

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Source Scripts (recommended order)

**Step 1 — Generate & preprocess data:**
```bash
python src/preprocessing.py
```

**Step 2 — Perform EDA and generate graphs:**
```bash
python src/analysis.py
```

**Step 3 — Train models and save results:**
```bash
python src/model.py
```

### 3. Run Jupyter Notebooks
```bash
jupyter notebook
```
Then open notebooks in this order:
1. `notebooks/data_understanding.ipynb`
2. `notebooks/preprocessing.ipynb`
3. `notebooks/visualization.ipynb`

---

## 👥 Team
- Mini Project — AI & ML (B Division) 2026
- Academic Year: 2025–2026

---

## 📜 License
This project is developed for academic purposes under the guidelines of the Data Science Mini Project curriculum.
