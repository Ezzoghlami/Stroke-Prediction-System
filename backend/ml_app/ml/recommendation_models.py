"""Diet / exercise recommendations: ML risk models + clinical rules."""

from pathlib import Path

from typing import Dict, Optional

import joblib

import pandas as pd

from sklearn.metrics import accuracy_score, classification_report

from sklearn.pipeline import Pipeline

from sklearn.preprocessing import LabelEncoder

from xgboost import XGBClassifier

from .preprocessing import (

    EXERCISE_BY_HEALTH_RISK,

    diet_recommendation_from_risks,

    get_feature_columns,

    load_personalised_dataset,

    make_preprocessor,

)

RISK_FORM_FEATURES = [

    "Age",

    "Gender",

    "BMI",

    "Smoking_Status",

    "Physical_Activity_Level",

    "Diet_Type",

    "Glucose_Level",

    "Systolic_BP",

    "Diastolic_BP",

]

RISK_TARGETS = ["Health_Risk", "Diabetes_Risk", "Heart_Disease_Risk"]

def _train_risk_model(df: pd.DataFrame, target: str):

    X = df[RISK_FORM_FEATURES]

    y = df[target]

    cat_cols, num_cols = get_feature_columns(X)

    preprocessor = make_preprocessor(cat_cols, num_cols)

    label_encoder = LabelEncoder()

    y_enc = label_encoder.fit_transform(y)

    model = Pipeline(

        [

            ("preprocessor", preprocessor),

            (

                "clf",

                XGBClassifier(

                    n_estimators=400,

                    max_depth=5,

                    learning_rate=0.05,

                    subsample=0.9,

                    colsample_bytree=0.9,

                    random_state=42,

                    eval_metric="mlogloss",

                ),

            ),

        ]

    )

    from sklearn.model_selection import train_test_split

    X_tr, X_te, y_tr, y_te = train_test_split(

        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc

    )

    model.fit(X_tr, y_tr)

    pred = model.predict(X_te)

    acc = accuracy_score(y_te, pred)

    print(f"{target} risk-model accuracy: {acc:.4f}")

    model.fit(X, y_enc)

    return model, label_encoder, acc

def train_recommendation_models(

    df: Optional[pd.DataFrame] = None,

    dataset_path: Optional[str] = None,

) -> Dict[str, object]:

    """Train risk models and validate clinical recommendation rules."""

    if df is None:

        if dataset_path is None:

            repo_root = Path(__file__).resolve().parents[3]

            dataset_path = str(repo_root / "personalised_dataset.csv")

        df = load_personalised_dataset(dataset_path)

    required = RISK_FORM_FEATURES + RISK_TARGETS + [

        "Diet_Recommendation",

        "Exercise_Recommendation",

    ]

    missing = [c for c in required if c not in df.columns]

    if missing:

        raise ValueError(f"Missing required columns: {missing}")

    print("\n" + "=" * 60)

    print("Training risk models (form features -> risk labels)")

    print("=" * 60)

    risk_bundle = {}

    risk_acc = {}

    for target in RISK_TARGETS:

        model, le, acc = _train_risk_model(df, target)

        risk_bundle[target] = {"model": model, "label_encoder": le}

        risk_acc[target] = acc

        joblib.dump(model, f"{target.lower()}_model.pkl")

        joblib.dump(le, f"{target.lower()}_label_encoder.pkl")

    print("\n" + "=" * 60)

    print("Validating clinical recommendation rules on true risks")

    print("=" * 60)

    diet_true = [

        diet_recommendation_from_risks(

            r.Diabetes_Risk, r.Heart_Disease_Risk, r.Health_Risk, float(r.BMI)

        )

        for _, r in df.iterrows()

    ]

    diet_acc = accuracy_score(df["Diet_Recommendation"], diet_true)

    print(f"Diet rule accuracy (true risks): {diet_acc:.4f}")

    try:

        print(classification_report(df["Diet_Recommendation"], diet_true, digits=3))

    except UnicodeEncodeError:

        print("(Classification report skipped due to encoding issues)")

    ex_true = df["Health_Risk"].map(EXERCISE_BY_HEALTH_RISK)

    ex_acc = accuracy_score(df["Exercise_Recommendation"], ex_true)

    print(f"Exercise rule accuracy (true Health_Risk): {ex_acc:.4f}")

    from sklearn.model_selection import train_test_split

    train_df, te = train_test_split(df, test_size=0.2, random_state=42, stratify=df["Health_Risk"])

    holdout_bundle = {}

    for target in RISK_TARGETS:

        X_tr = train_df[RISK_FORM_FEATURES]

        y_tr = train_df[target]

        cat_cols, num_cols = get_feature_columns(X_tr)

        pre = make_preprocessor(cat_cols, num_cols)

        le = LabelEncoder()

        y_tr_enc = le.fit_transform(y_tr)

        pipe = Pipeline(

            [

                ("preprocessor", pre),

                (

                    "clf",

                    XGBClassifier(

                        n_estimators=400,

                        max_depth=5,

                        learning_rate=0.05,

                        subsample=0.9,

                        colsample_bytree=0.9,

                        random_state=42,

                        eval_metric="mlogloss",

                    ),

                ),

            ]

        )

        pipe.fit(X_tr, y_tr_enc)

        holdout_bundle[target] = {"model": pipe, "label_encoder": le}

    pred_risks = {}

    for target in RISK_TARGETS:

        bundle = holdout_bundle[target]

        pred_enc = bundle["model"].predict(te[RISK_FORM_FEATURES])

        pred_risks[target] = bundle["label_encoder"].inverse_transform(pred_enc)

    diet_e2e = [

        diet_recommendation_from_risks(

            pred_risks["Diabetes_Risk"][i],

            pred_risks["Heart_Disease_Risk"][i],

            pred_risks["Health_Risk"][i],

            float(te.iloc[i]["BMI"]),

        )

        for i in range(len(te))

    ]

    ex_e2e = [EXERCISE_BY_HEALTH_RISK[h] for h in pred_risks["Health_Risk"]]

    diet_e2e_acc = accuracy_score(te["Diet_Recommendation"], diet_e2e)

    ex_e2e_acc = accuracy_score(te["Exercise_Recommendation"], ex_e2e)

    print(f"End-to-end diet accuracy (predicted risks, honest holdout): {diet_e2e_acc:.4f}")

    print(f"End-to-end exercise accuracy (predicted risks, honest holdout): {ex_e2e_acc:.4f}")

    joblib.dump({"type": "clinical_rules", "accuracy": float(diet_acc)}, "diet_recommendation_model.pkl")

    joblib.dump({"mode": "rules"}, "diet_recommendation_preprocessor.pkl")

    joblib.dump({"mode": "rules"}, "diet_recommendation_label_encoder.pkl")

    joblib.dump(

        {"type": "health_risk_rule", "mapping": EXERCISE_BY_HEALTH_RISK, "accuracy": float(ex_acc)},

        "exercise_recommendation_model.pkl",

    )

    joblib.dump({"mode": "rule"}, "exercise_recommendation_preprocessor.pkl")

    joblib.dump({"mode": "rule"}, "exercise_recommendation_label_encoder.pkl")

    joblib.dump(

        {

            "diet_rule_accuracy": float(diet_acc),

            "exercise_rule_accuracy": float(ex_acc),

            "diet_e2e_accuracy": float(diet_e2e_acc),

            "exercise_e2e_accuracy": float(ex_e2e_acc),

            "risk_accuracies": risk_acc,

        },

        "recommendation_meta.pkl",

    )

    print("Saved recommendation rule + risk model artifacts")

    return risk_bundle

def predict_recommendations(

    patient_data: pd.DataFrame,

    model_dir: Optional[str] = None,

) -> Dict[str, str]:

    """Predict recommendations via risk models + clinical rules."""

    if model_dir is None:

        model_dir = "."

    row = patient_data.iloc[0]

    feat = pd.DataFrame([{c: row[c] for c in RISK_FORM_FEATURES}])

    risks = {}

    for target in RISK_TARGETS:

        model = joblib.load(f"{model_dir}/{target.lower()}_model.pkl")

        le = joblib.load(f"{model_dir}/{target.lower()}_label_encoder.pkl")

        risks[target] = le.inverse_transform(model.predict(feat))[0]

    diet = diet_recommendation_from_risks(

        risks["Diabetes_Risk"],

        risks["Heart_Disease_Risk"],

        risks["Health_Risk"],

        float(row["BMI"]),

    )

    exercise = EXERCISE_BY_HEALTH_RISK[risks["Health_Risk"]]

    return {

        "Diet_Recommendation": str(diet),

        "Exercise_Recommendation": str(exercise),

    }
