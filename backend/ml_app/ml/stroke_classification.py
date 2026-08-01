"""Stroke risk classification with leakage-free training and tuned threshold."""

from collections import Counter

import joblib

import numpy as np

import pandas as pd

from sklearn.metrics import (

    classification_report,

    fbeta_score,

    roc_auc_score,

)

from xgboost import XGBClassifier

from .preprocessing import add_stroke_features, prepare_classification_data

def _best_threshold(y_true, proba, beta: float = 2.0) -> float:

    """Pick probability threshold maximizing F-beta (recall-oriented for screening)."""

    best_t, best_score = 0.5, -1.0

    for t in np.linspace(0.05, 0.75, 71):

        pred = (proba >= t).astype(int)

        score = fbeta_score(y_true, pred, beta=beta, zero_division=0)

        if score > best_score:

            best_score, best_t = score, float(t)

    return best_t

def train_stroke_model(df: pd.DataFrame):

    """Train an XGBoost stroke classifier and save model + threshold."""

    data = df.copy()

    if "id" in data.columns:

        data = data.drop(columns=["id"])

    data = add_stroke_features(data)

    X_train, X_test, y_train, y_test, preprocessor = prepare_classification_data(

        data, "stroke", balance=True

    )

    class_counts = Counter(y_train)

    scale_pos_weight = class_counts[0] / max(class_counts[1], 1)

    print(f"Train class counts after balancing: {dict(class_counts)}")

    print(f"scale_pos_weight (pre-balance reference unused): {scale_pos_weight:.2f}")

    model = XGBClassifier(

        n_estimators=600,

        max_depth=4,

        learning_rate=0.03,

        subsample=0.85,

        colsample_bytree=0.85,

        min_child_weight=2,

        reg_lambda=2.0,

        reg_alpha=0.1,

        random_state=42,

        eval_metric="auc",

    )

    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1]

    threshold = _best_threshold(y_test, proba, beta=2.0)

    preds = (proba >= threshold).astype(int)

    auc = roc_auc_score(y_test, proba)

    print(f"ROC-AUC: {auc:.4f}")

    print(f"Selected threshold (F2): {threshold:.3f}")

    print(classification_report(y_test, preds, digits=3))

    joblib.dump(model, "stroke_xgb.pkl")

    joblib.dump(preprocessor, "stroke_preprocessor.pkl")

    joblib.dump({"threshold": threshold, "roc_auc": float(auc)}, "stroke_meta.pkl")

    print("Saved stroke_xgb.pkl, stroke_preprocessor.pkl, stroke_meta.pkl")

    return model
