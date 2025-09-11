# import numpy as np, pandas as pd
# from sklearn.ensemble import IsolationForest

# FEATURES = ["amount","weekend","z_emp_amt"]

# def fit_score(df, contamination=0.02, seed=42):
#   X = df[FEATURES].copy()
#   X["weekend"] = X["weekend"].astype(int)
#   X = X.fillna(0.0)
#   mdl = IsolationForest(random_state=seed, contamination=contamination)
#   mdl.fit(X)
#   scores = -mdl.score_samples(X)  # higher => more anomalous
#   return scores

# Revision to adapt by dataset kind
import numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest

def fit_score(df, dataset_kind: str, contamination=0.02, seed=42):
    feats = ["amount","weekend"]
    if dataset_kind in ("ap","pcard") and "z_merchant_amt" in df.columns:
        feats.append("z_merchant_amt")
    elif "z_emp_amt" in df.columns:
        feats.append("z_emp_amt")

    X = df[feats].copy().fillna(0.0)
    X["weekend"] = X["weekend"].astype(int)

    mdl = IsolationForest(random_state=seed, contamination=contamination)
    mdl.fit(X)
    return -mdl.score_samples(X)
