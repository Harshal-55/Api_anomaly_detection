# app/server.py
from fastapi import FastAPI, Request, HTTPException
from joblib import load
import numpy as np
import traceback
import os
from feature_utils import extract_features

app = FastAPI(title="MCP Anomaly Server")

MODEL_PATH_ISO = "../models/model_isolationforest.joblib"
MODEL_PATH_XGB = "../models/model_xgboost.joblib"

# Globals for loaded models
iso_model = None
xgb_model = None


def load_models():
    global iso_model, xgb_model
    if not os.path.exists(MODEL_PATH_ISO) or not os.path.exists(MODEL_PATH_XGB):
        raise FileNotFoundError("Model files not found in ../models/")
    iso_model = load(MODEL_PATH_ISO)
    xgb_model = load(MODEL_PATH_XGB)
    print("Models loaded successfully.")


@app.on_event("startup")
def startup_event():
    try:
        load_models()
    except Exception as e:
        print("Failed to load models at startup:", e)
        # don't raise so server still runs; /health will show model status


@app.get("/health")
def health():
    loaded = (iso_model is not None) and (xgb_model is not None)
    return {"status": "ok" if loaded else "degraded", "models_loaded": loaded}


@app.post("/predict")
async def predict(request: Request):
    """
    Expects JSON with the raw login fields required by feature_utils.extract_features.
    Returns both model decisions and a combined verdict.
    """
    try:
        raw = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    try:
        features = extract_features(raw)  # shape (1, N)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Feature extraction error: {e}")

    if iso_model is None or xgb_model is None:
        raise HTTPException(status_code=503, detail="Models not loaded")

    # IsolationForest: sklearn's IsolationForest.predict -> 1 for normal, -1 for anomaly
    iso_pred = iso_model.predict(features)[0]
    # For scoring you can use decision_function (higher means more normal for IsolationForest)
    iso_score = float(iso_model.decision_function(features)[0])

    # XGBoost: depends on how you trained: if classifier predicting 1 for anomaly:
    try:
        xgb_pred_raw = xgb_model.predict(features)
        xgb_pred = int(xgb_pred_raw[0])
        # if model has predict_proba
        if hasattr(xgb_model, "predict_proba"):
            prob = xgb_model.predict_proba(features)[0].tolist()
        else:
            prob = None
    except Exception as e:
        # If XGBoost Booster saved via native API, adapt accordingly
        # We try to handle both sklearn API and native Booster saved with joblib
        try:
            # If model is xgboost.core.Booster
            import xgboost as xgb
            booster = xgb_model
            dmat = xgb.DMatrix(features)
            score = booster.predict(dmat)[0]
            xgb_pred = int((score) > 0.5)
            prob = [1 - float(score), float(score)]
        except Exception as ee:
            raise HTTPException(status_code=500, detail=f"XGBoost predict failed: {e} / {ee}")

    result = {
        "isolation_forest": {"label": "anomalous" if iso_pred == -1 else "normal", "score": iso_score},
        "xgboost": {"label": "anomalous" if xgb_pred == 1 else "normal", "probabilities": prob},
    }

    # Combine: simple rule (you can make ensemble logic more sophisticated):
    anomalous_votes = 0
    if iso_pred == -1:
        anomalous_votes += 1
    if xgb_pred == 1:
        anomalous_votes += 1

    final = "anomalous" if anomalous_votes >= 1 else "normal"  # flag if any model says anomaly
    result["final_verdict"] = final
    result["raw_input_features_shape"] = features.shape

    return result


@app.post("/reload-models")
def reload_models():
    try:
        load_models()
        return {"reloaded": True}
    except Exception as e:
        return {"reloaded": False, "error": str(e)}
