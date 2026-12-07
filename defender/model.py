"""L2 (supervised) and L3 (anomaly) models.

L2: logistic regression (baseline) and XGBoost (main, used in the decision).
    Trained on invoices of the training economy in P05-P08, labels from
    record_labels (suspicious = 1). Earlier quarters only feed the clues.
L3: Isolation Forest, trained without labels on the same invoices.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

SEED = 0


def train(X, y) -> dict:
    pos = max(int(y.sum()), 1)
    lr = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=5000, C=0.5))
    lr.fit(X, y)
    xgb = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                        min_child_weight=2, scale_pos_weight=(len(y) - pos) / pos, eval_metric="aucpr",
                        random_state=SEED, n_jobs=1)
    xgb.fit(X, y)
    iso = IsolationForest(n_estimators=300, random_state=SEED).fit(X)
    return {"lr": lr, "xgb": xgb, "iso": iso, "columns": list(X.columns)}


def score(models, X) -> dict[str, np.ndarray]:
    X = X[models["columns"]]
    return {"l2": models["xgb"].predict_proba(X)[:, 1],
            "l2_lr": models["lr"].predict_proba(X)[:, 1],
            "l3": -models["iso"].score_samples(X)}       # higher = more unusual
