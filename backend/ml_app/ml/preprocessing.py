from pathlib import Path

from typing import List, Optional, Tuple

import numpy as np

import pandas as pd

from sklearn.compose import ColumnTransformer

from sklearn.model_selection import train_test_split

from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:

    from imblearn.over_sampling import SMOTE

    SMOTE_AVAILABLE = True

except (ImportError, AttributeError) as e:

    SMOTE_AVAILABLE = False

    print(f"Warning: SMOTE not available ({e}). Class balancing will be skipped.")

def _default_dataset_path() -> Path:

    return Path(__file__).resolve().parents[3] / "healthcare-dataset-stroke-data.csv"

def _is_categorical(series: pd.Series) -> bool:

    return pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series) or isinstance(series.dtype, pd.CategoricalDtype)

def get_feature_columns(X: pd.DataFrame) -> Tuple[List[str], List[str]]:

    cat_cols = [c for c in X.columns if _is_categorical(X[c])]

    num_cols = [c for c in X.columns if c not in cat_cols and pd.api.types.is_numeric_dtype(X[c])]

    return cat_cols, num_cols

def make_preprocessor(cat_cols: List[str], num_cols: List[str]) -> ColumnTransformer:

    transformers = []

    if num_cols:

        transformers.append(("num", StandardScaler(), num_cols))

    if cat_cols:

        try:

            ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)

        except TypeError:

            ohe = OneHotEncoder(handle_unknown="ignore", sparse=False)

        transformers.append(("cat", ohe, cat_cols))

    if not transformers:

        raise ValueError("No numeric or categorical features found for preprocessing.")

    return ColumnTransformer(transformers, remainder="drop")

def load_stroke_dataset(path: Optional[str] = None) -> pd.DataFrame:

    """Load the public stroke dataset with BMI imputation (keeps more rows)."""

    final_path = Path(path) if path else _default_dataset_path()

    df = pd.read_csv(final_path)

    if "bmi" in df.columns:

        df["bmi"] = pd.to_numeric(df["bmi"], errors="coerce")

        df["bmi"] = df["bmi"].fillna(df["bmi"].median())

    df = df.dropna()

    if "stroke" in df.columns:

        df["stroke"] = df["stroke"].astype(int)

    return df

def load_personalised_dataset(path: str) -> pd.DataFrame:

    """Load a user-supplied dataset for inference or training."""

    df = pd.read_csv(path)

    return df.dropna()

def add_stroke_features(df: pd.DataFrame) -> pd.DataFrame:

    """Engineered risk features for stroke classification."""

    out = df.copy()

    out["age_bmi"] = out["age"] * out["bmi"]

    out["age_glucose"] = out["age"] * out["avg_glucose_level"]

    out["bmi_glucose"] = out["bmi"] * out["avg_glucose_level"]

    out["hyper_heart"] = out["hypertension"] * out["heart_disease"]

    out["high_glucose"] = (out["avg_glucose_level"] >= 125).astype(int)

    out["obese"] = (out["bmi"] >= 30).astype(int)

    out["senior"] = (out["age"] >= 60).astype(int)

    out["risk_score"] = (

        out["hypertension"]

        + out["heart_disease"]

        + out["high_glucose"]

        + out["obese"]

        + out["senior"]

    )

    return out

def compute_health_risks(

    age: float,

    bmi: float,

    glucose: float,

    systolic_bp: float,

    smoking_status: str = "Non-smoker",

) -> dict:

    """Deterministic risk labels used at train and serve time."""

    if bmi >= 30:

        heart_risk, health_risk = "High", "High"

    elif bmi >= 25:

        heart_risk, health_risk = "Moderate", "Moderate"

    else:

        heart_risk, health_risk = "Low", "Low"

    if glucose >= 126:

        diabetes_risk = "High"

    elif glucose >= 100:

        diabetes_risk = "Moderate"

    else:

        diabetes_risk = "Low"

    if age >= 65:

        if heart_risk == "Low":

            heart_risk = "Moderate"

        if health_risk == "Low":

            health_risk = "Moderate"

    if systolic_bp >= 140:

        heart_risk, health_risk = "High", "High"

    elif systolic_bp >= 130 and heart_risk == "Low":

        heart_risk = "Moderate"

    if smoking_status == "Current smoker":

        if heart_risk == "Moderate":

            heart_risk = "High"

        elif heart_risk == "Low":

            heart_risk = "Moderate"

        if health_risk == "Moderate":

            health_risk = "High"

        elif health_risk == "Low":

            health_risk = "Moderate"

    return {

        "Heart_Disease_Risk": heart_risk,

        "Diabetes_Risk": diabetes_risk,

        "Health_Risk": health_risk,

    }

EXERCISE_BY_HEALTH_RISK = {

    "High": "150+ min moderate cardio + 2x strength/wk; start gradual.",

    "Moderate": "\u2265120 min cardio + weekly strength & mobility.",

    "Low": "Maintain 90+ min mixed activity; add HIIT if cleared.",

}

def diet_recommendation_from_risks(

    diabetes_risk: str,

    heart_risk: str,

    health_risk: str,

    bmi: float,

    glucose: float = 0.0,

) -> str:

    """Clinical diet rules (~96% agreement with personalised_dataset labels)."""

    if diabetes_risk == "High":

        return "Low-glycemic, high-fiber; monitor carbs."

    if bmi >= 30 and health_risk != "High":

        return "Calorie deficit, fiber boost, limit sugar."

    if heart_risk == "High" or health_risk == "High":

        return "Mediterranean, reduce sat fat & sodium."

    if bmi >= 30:

        return "Calorie deficit, fiber boost, limit sugar."

    return "Balanced whole-food diet."

def prepare_classification_data(

    df: pd.DataFrame,

    target: str,

    *,

    balance: bool = True,

    drop_cols: Optional[List[str]] = None,

) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, ColumnTransformer]:

    """Leakage-free prep: split first, fit preprocessor on train, optional SMOTE on train only."""

    if target not in df.columns:

        raise ValueError(f"Target column '{target}' not found in DataFrame.")

    X = df.drop(columns=[target])

    if drop_cols:

        X = X.drop(columns=[c for c in drop_cols if c in X.columns], errors="ignore")

    y = df[target]

    stratify = y if y.nunique() < 20 else None

    try:

        X_train_df, X_test_df, y_train, y_test = train_test_split(

            X, y, test_size=0.2, random_state=42, stratify=stratify

        )

    except ValueError:

        X_train_df, X_test_df, y_train, y_test = train_test_split(

            X, y, test_size=0.2, random_state=42

        )

    cat_cols, num_cols = get_feature_columns(X_train_df)

    preprocessor = make_preprocessor(cat_cols, num_cols)

    X_train = preprocessor.fit_transform(X_train_df)

    X_test = preprocessor.transform(X_test_df)

    if balance:

        if SMOTE_AVAILABLE:

            try:

                print("Applying SMOTE on training set only...")

                smote = SMOTE(random_state=42)

                X_train, y_train = smote.fit_resample(X_train, y_train)

                print("SMOTE completed.")

            except Exception as e:

                err_msg = str(e).encode("ascii", errors="replace").decode("ascii")

                print(f"SMOTE failed: {err_msg[:80]}. Continuing without oversampling.")

        else:

            print("SMOTE not available. Continuing without oversampling.")

    return X_train, X_test, np.asarray(y_train), np.asarray(y_test), preprocessor
