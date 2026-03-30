"""
URLs para la aplicación core (analytics y datos JSON).
"""
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Página principal de analytics
    path('', views.analytics_dashboard, name='analytics_dashboard'),
    
    # Endpoints JSON para gráficos
    path('api/risk-distribution/', views.risk_distribution_data, name='risk_distribution_data'),
    path('api/score-trends/', views.score_trends_data, name='score_trends_data'),
    path('api/tutor-performance/', views.tutor_performance_data, name='tutor_performance_data'),
    path('api/monthly-registrations/', views.monthly_registrations_data, name='monthly_registrations_data'),
    path('api/average-scores-by-risk/', views.average_scores_by_risk_data, name='average_scores_by_risk_data'),
    path('api/session-frequency/', views.session_frequency_data, name='session_frequency_data'),
]
