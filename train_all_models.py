"""
Script to train all ML models for the stroke prediction system.

This script trains:
1. Stroke classification model (XGBoost)
2. Glucose regression model (Polynomial Regression)
3. Diet and Exercise recommendation models (XGBoost)

Run this script from the project root:
    python train_all_models.py
"""

import os

import sys

from pathlib import Path

project_root = Path(__file__).resolve().parent

backend_dir = project_root / "backend"

sys.path.insert(0, str(backend_dir))

ml_app_dir = backend_dir / "ml_app"

os.chdir(ml_app_dir)

from ml_app.ml.preprocessing import load_stroke_dataset, load_personalised_dataset

from ml_app.ml.stroke_classification import train_stroke_model

from ml_app.ml.glucose_regression import train_glucose_model

from ml_app.ml.recommendation_models import train_recommendation_models

def main():

    """Train all models."""

    print("=" * 60)

    print("Starting model training...")

    print("=" * 60)

    

    print("\n[1/4] Loading datasets...")

    try:

        stroke_df = load_stroke_dataset()

        print(f"[OK] Stroke dataset loaded: {len(stroke_df)} rows")

        

        personal_dataset_path = project_root / "personalised_dataset.csv"

        personal_df = load_personalised_dataset(str(personal_dataset_path))

        print(f"[OK] Personalised dataset loaded: {len(personal_df)} rows")

    except Exception as e:

        print(f"[ERROR] Error loading datasets: {e}")

        import traceback

        traceback.print_exc()

        return

    

    print("\n[2/4] Training stroke classification model...")

    try:

        train_stroke_model(stroke_df)

        print("[OK] Stroke model trained successfully")

    except Exception as e:

        print(f"[ERROR] Error training stroke model: {e}")

        import traceback

        traceback.print_exc()

        return

    

    print("\n[3/4] Training glucose regression model...")

    try:

        train_glucose_model(personal_df)

        print("[OK] Glucose model trained successfully")

    except Exception as e:

        print(f"[ERROR] Error training glucose model: {e}")

        import traceback

        traceback.print_exc()

        return

    

    print("\n[4/4] Training recommendation models...")

    try:

        train_recommendation_models(personal_df)

        print("[OK] Recommendation models trained successfully")

    except Exception as e:

        print(f"[ERROR] Error training recommendation models: {e}")

        import traceback

        traceback.print_exc()

        return

    

    print("\n" + "=" * 60)

    print("ALL MODELS TRAINED SUCCESSFULLY!")

    print("=" * 60)

    print("\nTrained models saved in: backend/ml_app/")

    print("  - stroke_xgb.pkl")

    print("  - stroke_preprocessor.pkl")

    print("  - glucose_poly5.pkl")

    print("  - diet_recommendation_model.pkl")

    print("  - diet_recommendation_preprocessor.pkl")

    print("  - exercise_recommendation_model.pkl")

    print("  - exercise_recommendation_preprocessor.pkl")

if __name__ == "__main__":

    main()
