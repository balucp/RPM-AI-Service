from django.contrib import admin
from django.urls import path, include

from apps.ai_prediction import views

urlpatterns = [
    path("save_vitals_data", views.AddUserVitalSignView.as_view(), name='save_vitals_data'),
    path("prediction_scores", views.PredictOutcomeView.as_view(), name='prediction_scores'),
    path("run_prediction", views.RunPredictionView.as_view(), name='run_prediction'),
]
