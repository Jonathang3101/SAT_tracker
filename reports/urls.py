"""
URL patterns for reports app.
"""
from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('risk/', views.RiskReportView.as_view(), name='risk_report'),
    path('risk/export/', views.RiskReportExportView.as_view(), name='risk_export'),
    path('tutoring/', views.TutoringReportView.as_view(), name='tutoring_report'),
    path(
        'tutoring/export/',
        views.TutoringReportExportView.as_view(),
        name='tutoring_export',
    ),
]
