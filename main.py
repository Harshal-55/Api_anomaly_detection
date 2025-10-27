from fastapi import FastAPI, Request
import pandas as pd
from joblib import load
import numpy as np
from database import insert_log, init_db
from database import fetch_logs

# Initialize DB when app starts
init_db()


# ===================== LOAD MODEL & PIPELINE =====================

# Load saved preprocessing and model components
model = load("model/isolationforest_model.joblib")
imputer = load("model/imputer.joblib")
scaler = load("model/scaler.joblib")
feature_cols = load("model/feature_columns.joblib")

# Initialize FastAPI app
app = FastAPI(title="API Anomaly Detection Service", version="1.0")

# ===================== HELPER: PREPROCESS NEW LOG =====================

def preprocess_log(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocess incoming API log to match training data format.
    Handles encoding, missing values, scaling, and column alignment.
    """
    # One-hot encode categorical columns
    df_encoded = pd.get_dummies(df, drop_first=True)

    # Align columns with training feature set (fill missing columns)
    for col in feature_cols:
        if col not in df_encoded.columns:
            df_encoded[col] = 0  # add missing cols with 0

    # Drop any extra columns not in training data
    df_encoded = df_encoded[feature_cols]

    # Handle missing values
    df_imputed = imputer.transform(df_encoded)

    # Scale features
    df_scaled = scaler.transform(df_imputed)

    return pd.DataFrame(df_scaled, columns=feature_cols)

# ===================== API ROUTE =====================

@app.post("/api/access")
async def detect_anomaly(request: Request):
    """
    Receives an API access log (JSON), preprocesses it,
    predicts anomaly using Isolation Forest, and stores the result in DB.
    """
    try:
        data = await request.json()  # incoming log data
        df = pd.DataFrame([data])

        # Preprocess log to match training
        df_processed = preprocess_log(df)

        # Predict
        pred = model.predict(df_processed)[0]  # -1 = anomaly, 1 = normal
        result = "Anomalous" if pred == -1 else "Normal"

        # Save to DB
        insert_log(data, result)

        return {"status": "success", "prediction": result}

    except Exception as e:
        return {"status": "error", "detail": str(e)}

# ===================== ROOT ENDPOINT =====================

@app.get("/")
def home():
    return {"message": "API Anomaly Detection is running 🚀"}

@app.get("/logs")
def get_logs(limit: int = 50):
    logs = fetch_logs(limit)
    return {"count": len(logs), "logs": logs}
