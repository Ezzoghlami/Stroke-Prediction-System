from django.urls import path

from .views import home, predict_stroke, predict_glucose, recommend

urlpatterns = [

    path('', home, name='home'),

    path('api/predict/stroke/', predict_stroke, name='predict_stroke'),

    path('api/predict/glucose/', predict_glucose, name='predict_glucose'),

    path('api/predict/recommend/', recommend, name='recommend'),

]
