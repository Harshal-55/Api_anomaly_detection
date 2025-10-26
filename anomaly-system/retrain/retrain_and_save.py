# retrain/retrain_and_save.py
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from joblib import dump
import xgboost as xgb
import os
import yaml

CONFIG_PATH = "sample_retrain_config.yaml"

def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r") as f:
            return yaml.safe_load(f)
    return {}

def main():
    cfg = load_config()
    df_path = cfg.get("training_csv", "../data/login_labels.csv")
    df = pd.read_csv(df_path)
    # Example: assume df contains columns matching FEATURE_ORDER + "is_anomalous"
    X = df.drop(columns=["is_anomalous"])
    y = df["is_anomalous"].astype(int)

    # Example preprocessor (scale numeric features). Replace with your original pipeline!
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # IsolationForest is unsupervised but we can train on majority-class samples:
    iso = IsolationForest(n_estimators=200, contamination=0.01, random_state=42)
    iso.fit(X_scaled)

    # XGBoost classifier
    xgb_clf = xgb.XGBClassifier(n_estimators=100, use_label_encoder=False, eval_metric="logloss")
    xgb_clf.fit(X_scaled, y)

    # Save preprocessor and models
    os.makedirs("../models", exist_ok=True)
    # dump(scaler, "../models/preprocessor.joblib")
    dump(iso, "../models/model_isolationforest.joblib")
    dump(xgb_clf, "../models/model_xgboost.json")

    print("Models and preprocessor saved to ../models/")

if __name__ == "__main__":
    main()
