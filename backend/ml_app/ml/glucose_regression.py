"""Glucose level regression on the personalised health dataset."""

from pathlib import Path

from typing import Optional

import joblib

import numpy as np

import pandas as pd

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from sklearn.model_selection import train_test_split

from sklearn.pipeline import Pipeline

from xgboost import XGBRegressor

from .preprocessing import get_feature_columns, load_personalised_dataset, make_preprocessor

GLUCOSE_FEATURES = [

    "Age",

    "Gender",

    "BMI",

    "Smoking_Status",

    "Physical_Activity_Level",

    "Diet_Type",

    "HbA1c",

]

def engineer_glucose_features(df: pd.DataFrame) -> pd.DataFrame:

    """Build model features from form-compatible columns."""

    out = df.copy()

    for col in GLUCOSE_FEATURES:

        if col not in out.columns:

            raise ValueError(f"Missing required column for glucose model: {col}")

    out = out[GLUCOSE_FEATURES].copy()

    out["waist_est"] = np.where(out["Gender"] == "Male", 80.0, 75.0) + (out["BMI"] - 25.0) * 1.5

    out["bmi_age"] = out["BMI"] * out["Age"] / 100.0

    activity_map = {

        "Sedentary": 0,

        "Lightly Active": 1,

        "Moderately Active": 2,

        "Highly Active": 3,

    }

    smoke_map = {"Non-smoker": 0, "Former smoker": 1, "Current smoker": 2}

    out["activity_ord"] = out["Physical_Activity_Level"].map(activity_map).fillna(1)

    out["smoke_ord"] = out["Smoking_Status"].map(smoke_map).fillna(0)

    out["obese"] = (out["BMI"] >= 30).astype(int)

    out["senior"] = (out["Age"] >= 60).astype(int)

    return out

def train_glucose_model(df: Optional[pd.DataFrame] = None, dataset_path: Optional[str] = None):

    """Train XGBoost regressor for Glucose_Level on personalised_dataset.csv."""

    if df is None:

        if dataset_path is None:

            repo_root = Path(__file__).resolve().parents[3]

            dataset_path = str(repo_root / "personalised_dataset.csv")

        df = load_personalised_dataset(dataset_path)

    if "Glucose_Level" not in df.columns:

        raise ValueError("Target column 'Glucose_Level' not found in DataFrame.")

    X = engineer_glucose_features(df)

    y = df["Glucose_Level"].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(

        X, y, test_size=0.2, random_state=42

    )

    cat_cols, num_cols = get_feature_columns(X_train)

    preprocessor = make_preprocessor(cat_cols, num_cols)

    model = Pipeline(

        [

            ("preprocessor", preprocessor),

            (

                "regressor",

                XGBRegressor(

                    n_estimators=500,

                    max_depth=5,

                    learning_rate=0.03,

                    subsample=0.9,

                    colsample_bytree=0.9,

                    min_child_weight=2,

                    reg_lambda=1.5,

                    random_state=42,

                    objective="reg:squarederror",

                ),

            ),

        ]

    )

    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    rmse = mean_squared_error(y_test, preds) ** 0.5

    mae = mean_absolute_error(y_test, preds)

    r2 = r2_score(y_test, preds)

    baseline_rmse = mean_squared_error(y_test, np.full_like(y_test, y_train.mean(), dtype=float)) ** 0.5

    print(f"RMSE: {rmse:.2f} (baseline mean RMSE: {baseline_rmse:.2f})")

    print(f"MAE: {mae:.2f}")

    print(f"R2: {r2:.4f}")

    print(f"Target mean={y.mean():.2f}, std={y.std():.2f}")

    joblib.dump(model, "glucose_poly5.pkl")

    joblib.dump({"features": list(X.columns), "r2": float(r2), "rmse": float(rmse)}, "glucose_meta.pkl")

    print("Saved glucose_poly5.pkl, glucose_meta.pkl")

    return model
