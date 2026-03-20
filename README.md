#  Pet-anomaly-detection

AI-powered pet health monitoring system that detects behavioral anomalies using Isolation Forest and explainable SHAP values, deployed as a REST API.

## Overview

Monitoring a pet's health through daily behavioral patterns (eating, drinking, activity, sleep, interaction) can help detect early signs of illness. This project builds an anomaly detection pipeline that flags abnormal behavior and explains *why* it was flagged — helping pet owners decide when to visit a vet.

## Dataset

Since no public dataset exists for this specific problem, a **synthetic dataset was generated using AI** with veterinary-accurate rules based on:
- Merck Veterinary Manual
- AAHA guidelines
- Cornell Feline Health Center references

The generation prompt enforces biological plausibility in every row — realistic weight ranges, species-specific drinking/eating norms, age-correlated activity levels, and clinically coherent anomaly patterns (e.g., weight drop + skipped meals + vomiting clustering together).

| Split | Rows | Description |
|-------|------|-------------|
| Normal | ~10,000 | Healthy baseline behavior |
| Abnormal | ~500 | Injected realistic anomaly patterns |

**Features:** `Weight_kg`, `Morning_Eating`, `Noon_Eating`, `Evening_Eating`, `Drinking`, `Activity`, `Sleep`, `Interaction_Level`

## Approach

- **Anomaly Detection:** Isolation Forest (unsupervised) — no labeled data required for training
- **Explainability:** SHAP TreeExplainer to surface top contributing features per prediction
- **Rule-based layers:**
  - *Habit Shift Detection* — flags persistent behavioral change over ≥3 consecutive days
  - *Weight Shift Detection* — flags clinically significant weight change (>5% loss, >10% gain)
- **Alert System:** 3-level output — `0` Normal / `1` Yellow Alert / `2` Red Alert

## API

Built with **FastAPI**, accepting 7-day behavioral history and returning a structured health report.

**Endpoint:** `POST /analyze`

**Request:**
```json
{
  "history": [
    {
      "date": "Day 1",
      "Weight_kg": 10.0,
      "Morning_Eating": 2,
      "Noon_Eating": 2,
      "Evening_Eating": 2,
      "Drinking": 1,
      "Activity": 2,
      "Sleep": 1,
      "Interaction_Level": 2
    }
  ]
}
```

**Response:**
```json
{
  "overall_status": 1,
  "ai_trend": [],
  "habit_shift": [
    {
      "level": 1,
      "feature": "Morning_Eating",
      "diff": 2,
      "days": 3
    }
  ],
  "weight_shift": []
}
```

## Project Structure
```
├── Notebooks/
│   ├── clean_data.ipynb                 # Data cleaning & preprocessing
│   ├── packing_model.ipynb              # Model packaging with SHAP
│   ├── statistic_AD.ipynb               # Dataset statistics & EDA
│   ├── train_model.ipynb                # Model training
│   ├── use_model.ipynb                  # Model inference & SHAP explanation
│   ├── iforest_pet_health.pkl           # Trained Isolation Forest model
│   └── pet_health_predictor_with_shap.pkl
├── PetPredict_API/
│   ├── Model_predict/
│   │   └── iForest_analyzer.py          # Prediction pipeline
│   ├── main.py                          # FastAPI application
│   ├── api_test.py                      # API test script
│   └── pet_health_predictor_with_shap.pkl
├── pet_data/
│   ├── normal_pet_health_data.csv       # Synthetic normal dataset (~10,000 rows)
│   ├── abnormal_pet_health_data.csv     # Synthetic abnormal dataset (~500 rows)
│   ├── pet_health_dataset.csv           # Combined dataset
│   └── get_gen_data_promt.txt           # Prompt used to generate synthetic data
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```
## Installation
```bash
git clone https://github.com/<username>/pet-health-monitor.git
cd pet-health-monitor
pip install -r requirements.txt
```

## Requirements
```
fastapi
uvicorn
scikit-learn
shap
pandas
joblib
pydantic
```

## Run
```bash
uvicorn main:app --reload
```

API docs available at `http://127.0.0.1:8000/docs`
