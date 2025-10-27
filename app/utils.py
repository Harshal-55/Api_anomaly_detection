import pandas as pd

def preprocess_log(df: pd.DataFrame):
    # Example preprocessing — modify according to your dataset
    df = pd.get_dummies(df, drop_first=True)
    return df
