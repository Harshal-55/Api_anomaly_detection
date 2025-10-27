from joblib import load

def load_model():
    model = load("model/isolation_forest_model.joblib")
    imputer = load("model/imputer.joblib")
    scaler = load("model/scaler.joblib")
    feature_cols = load("model/feature_columns.joblib")
    return model, imputer, scaler, feature_cols
