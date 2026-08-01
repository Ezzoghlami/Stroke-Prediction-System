import joblib

import pandas as pd

from django.shortcuts import render

from django.views.decorators.csrf import csrf_exempt

from rest_framework.decorators import api_view

from rest_framework.response import Response

from rest_framework import status

from pathlib import Path

from .ml.preprocessing import (

    EXERCISE_BY_HEALTH_RISK,

    add_stroke_features,

    compute_health_risks,

    diet_recommendation_from_risks,

)

from .ml.glucose_regression import engineer_glucose_features

MODEL_DIR = Path(__file__).resolve().parent

def home(request):

    return render(request, "index.html")

def prepare_stroke_data(data):

    return {

        "gender": data.get("Gender", data.get("gender", "Male")),

        "age": float(data.get("Age", data.get("age", 0))),

        "hypertension": int(data.get("hypertension", 0)),

        "heart_disease": int(data.get("heart_disease", 0)),

        "ever_married": data.get("ever_married", "No"),

        "work_type": data.get("work_type", "Private"),

        "Residence_type": data.get("Residence_type", data.get("residence_type", "Urban")),

        "avg_glucose_level": float(data.get("avg_glucose_level", 0)),

        "bmi": float(data.get("bmi", data.get("BMI", 0))),

        "smoking_status": data.get("smoking_status", "never smoked"),

    }

def prepare_glucose_data(data):

    bmi_value = data.get("BMI", data.get("bmi", 25))

    try:

        bmi = float(bmi_value) if bmi_value != "N/A" else 25.0

    except (ValueError, TypeError):

        bmi = 25.0

    try:

        hba1c = float(data.get("HbA1c", data.get("hba1c", 5.5)))

    except (ValueError, TypeError):

        hba1c = 5.5

    return {

        "Age": float(data.get("Age", data.get("age", 0))),

        "Gender": data.get("Gender", data.get("gender", "Male")),

        "BMI": bmi,

        "Smoking_Status": data.get("Smoking_Status", data.get("smoking_status", "Non-smoker")),

        "Physical_Activity_Level": data.get("Physical_Activity_Level", "Sedentary"),

        "Diet_Type": data.get("Diet_Type", "Balanced"),

        "HbA1c": hba1c,

    }

def prepare_recommendation_data(data):

    prepared = {

        "Age": float(data.get("Age", 0)),

        "Gender": data.get("Gender", "Male"),

        "BMI": float(data.get("BMI", 0)),

        "Smoking_Status": data.get("Smoking_Status", "Non-smoker"),

        "Physical_Activity_Level": data.get("Physical_Activity_Level", "Sedentary"),

        "Diet_Type": data.get("Diet_Type", "Balanced"),

        "Glucose_Level": float(data.get("Glucose_Level", 0)),

    }

    bp = data.get("Blood_Pressure", "120/80")

    if "/" in str(bp):

        systolic, diastolic = str(bp).split("/", 1)

        prepared["Systolic_BP"] = float(systolic.strip())

        prepared["Diastolic_BP"] = float(diastolic.strip())

    else:

        prepared["Systolic_BP"] = 120.0

        prepared["Diastolic_BP"] = 80.0

    risks = compute_health_risks(

        age=prepared["Age"],

        bmi=prepared["BMI"],

        glucose=prepared["Glucose_Level"],

        systolic_bp=prepared["Systolic_BP"],

        smoking_status=prepared["Smoking_Status"],

    )

    prepared.update(risks)

    return prepared

@csrf_exempt

@api_view(["POST"])

def predict_stroke(request):

    try:

        data = add_stroke_features(pd.DataFrame([prepare_stroke_data(request.data)]))

        model_path = MODEL_DIR / "stroke_xgb.pkl"

        preprocessor_path = MODEL_DIR / "stroke_preprocessor.pkl"

        meta_path = MODEL_DIR / "stroke_meta.pkl"

        if not model_path.exists() or not preprocessor_path.exists():

            return Response(

                {"error": "Model files not found. Please train the model first."},

                status=status.HTTP_500_INTERNAL_SERVER_ERROR,

            )

        model = joblib.load(model_path)

        preprocessor = joblib.load(preprocessor_path)

        threshold = 0.25

        if meta_path.exists():

            threshold = float(joblib.load(meta_path).get("threshold", threshold))

        proba = model.predict_proba(preprocessor.transform(data))[0]

        stroke_probability = float(proba[1]) if len(proba) > 1 else float(proba[0])

        return Response(

            {

                "stroke_prediction": int(stroke_probability >= threshold),

                "stroke_probability": stroke_probability,

                "threshold_used": threshold,

            }

        )

    except Exception as e:

        return Response({"error": f"Prediction failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt

@api_view(["POST"])

def predict_glucose(request):

    try:

        prepared = prepare_glucose_data(request.data)

        features = engineer_glucose_features(pd.DataFrame([prepared]))

        model_path = MODEL_DIR / "glucose_poly5.pkl"

        if not model_path.exists():

            return Response(

                {"error": "Model file not found. Please train the model first."},

                status=status.HTTP_500_INTERNAL_SERVER_ERROR,

            )

        model = joblib.load(model_path)

        pred = float(model.predict(features)[0])

        pred_clamped = max(50.0, min(200.0, pred))

        response_data = {"avg_glucose_prediction": pred_clamped}

        if pred != pred_clamped:

            response_data["note"] = (

                f"Prédiction ajustée de {pred:.2f} à {pred_clamped:.2f} mg/dL "

                f"(plage raisonnable: 50-200 mg/dL)"

            )

        return Response(response_data)

    except Exception as e:

        return Response({"error": f"Prediction failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt

@api_view(["POST"])

def recommend(request):

    try:

        prepared = prepare_recommendation_data(request.data)

        diet_path = MODEL_DIR / "diet_recommendation_model.pkl"

        ex_path = MODEL_DIR / "exercise_recommendation_model.pkl"

        if not diet_path.exists() or not ex_path.exists():

            return Response(

                {"error": "Model files not found. Please train the models first."},

                status=status.HTTP_500_INTERNAL_SERVER_ERROR,

            )

        diet_pred = diet_recommendation_from_risks(

            prepared["Diabetes_Risk"],

            prepared["Heart_Disease_Risk"],

            prepared["Health_Risk"],

            prepared["BMI"],

        )

        ex_artifact = joblib.load(ex_path)

        if isinstance(ex_artifact, dict) and "mapping" in ex_artifact:

            exercise_pred = ex_artifact["mapping"][prepared["Health_Risk"]]

        else:

            exercise_pred = EXERCISE_BY_HEALTH_RISK[prepared["Health_Risk"]]

        return Response(

            {

                "diet_recommendation": str(diet_pred),

                "exercise_recommendation": str(exercise_pred),

                "risk_profile": {

                    "Health_Risk": prepared["Health_Risk"],

                    "Diabetes_Risk": prepared["Diabetes_Risk"],

                    "Heart_Disease_Risk": prepared["Heart_Disease_Risk"],

                },

            }

        )

    except Exception as e:

        import traceback

        return Response(

            {"error": f"Recommendation failed: {str(e)}", "details": traceback.format_exc()},

            status=status.HTTP_400_BAD_REQUEST,

        )
