# Stroke-Prediction-System

Django + ML web app for stroke risk prediction, glucose estimation, and personalized diet/exercise recommendations.

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r ../requirements.txt
cd ..
python train_all_models.py
cd backend
python manage.py runserver
```

Open http://127.0.0.1:8000/

## API

- `POST /api/predict/stroke/`
- `POST /api/predict/glucose/`
- `POST /api/predict/recommend/`
