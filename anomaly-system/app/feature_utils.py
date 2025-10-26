# app/feature_utils.py
import numpy as np
from joblib import load
from typing import Dict, Any

# Define the expected feature order used at model training
FEATURE_ORDER = [
    "asn",           # numeric
    "country_code",  # numeric (or encoded)
    "hour",          # 0-23
    "failed_attempts",
    "is_new_device"  # 0/1
]

# if you saved a preprocessor (scaler/onehot), load it; else set to None
try:
    PREPROCESSOR = load("../models/preprocessor.joblib")
except Exception:
    PREPROCESSOR = None


def extract_features(raw: Dict[str, Any]) -> np.ndarray:
    """
    Convert raw login JSON to numeric feature array in the training order.
    Modify this to match how you created features during model training.
    """
    # Example feature extraction with fallbacks:
    asn = int(raw.get("asn", -1))
    country_code = int(raw.get("country_code", 0))
    ts = raw.get("timestamp", None)
    hour = 0
    if ts:
        # if timestamp is epoch seconds
        try:
            import datetime
            hour = datetime.datetime.fromtimestamp(int(ts)).hour
        except Exception:
            hour = int(raw.get("hour", 0))
    failed_attempts = int(raw.get("failed_attempts", 0))
    is_new_device = 1 if raw.get("is_new_device", False) else 0

    feat = np.array([[asn, country_code, hour, failed_attempts, is_new_device]], dtype=float)

    if PREPROCESSOR is not None:
        feat = PREPROCESSOR.transform(feat)

    return feat
