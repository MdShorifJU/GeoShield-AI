# FloodGuard AI — Bangladesh Flood Prediction & Response Demo

Educational portfolio project. Uses **synthetic sample data** to demonstrate the workflow:
dataset -> ML model -> estimated risk -> map -> dashboard -> preparedness suggestions.

> **Safety note:** The data, model output, probability, and map markers are synthetic. This is not a real flood forecast or warning service. Do not use it for emergency decisions.

## Features
- Sample dataset for 8 Bangladesh districts
- Random Forest classifier (scikit-learn)
- Demo probability and LOW / MODERATE / HIGH / CRITICAL categories
- Folium map with sample location markers
- Plotly charts for rainfall and demo risk
- Sidebar flood risk simulator
- Rule-based preparedness suggestions
- Model training script and sample evaluation output

## Requirements
Python 3.10+ recommended.

## Run in VS Code terminal (Windows)
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/train_model.py
streamlit run app.py
```

If you skip `python src/train_model.py`, the app automatically trains and saves a model when first run.

## Project structure
```
FloodGuard-AI-Bangladesh/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_flood_data.csv
├── models/
│   └── flood_model.joblib  (created on training/run)
└── src/
    └── train_model.py
```

## Sample dataset columns
- district
- rainfall_1d, rainfall_3d, rainfall_7d (mm)
- temperature (C)
- humidity (%)
- river_level (m)
- danger_level (m)
- flood (0/1) — synthetic label

## Important limitation
The sample labels are generated using an artificial rule with noise. Any accuracy metric only measures this synthetic dataset and must not be presented as real-world flood prediction performance. For real use, replace the data and labels with verified historical observations, validate chronologically, calibrate probabilities, and get domain review.
