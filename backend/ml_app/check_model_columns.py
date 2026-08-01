"""Script to check what columns the models expect."""

import joblib

from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent

try:

    preprocessor = joblib.load(MODEL_DIR / 'stroke_preprocessor.pkl')

    print("Stroke Preprocessor:")

    print(f"  Type: {type(preprocessor)}")

    if hasattr(preprocessor, 'feature_names_in_'):

        print(f"  Expected columns: {preprocessor.feature_names_in_}")

    elif hasattr(preprocessor, 'transformers'):

        print(f"  Transformers: {[name for name, _, _ in preprocessor.transformers]}")

    print()

except Exception as e:

    print(f"Error loading stroke preprocessor: {e}")

try:

    diet_preprocessor = joblib.load(MODEL_DIR / 'diet_recommendation_preprocessor.pkl')

    print("Diet Recommendation Preprocessor:")

    print(f"  Type: {type(diet_preprocessor)}")

    if hasattr(diet_preprocessor, 'feature_names_in_'):

        print(f"  Expected columns: {list(diet_preprocessor.feature_names_in_)}")

    elif hasattr(diet_preprocessor, 'transformers'):

        print(f"  Transformers: {[name for name, _, _ in diet_preprocessor.transformers]}")

    print()

except Exception as e:

    print(f"Error loading diet preprocessor: {e}")
