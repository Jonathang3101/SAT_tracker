"""
URL patterns for tutoring app.
"""
from django.urls import path
from . import views

app_name = 'tutoring'

urlpatterns = [
    path('tutors/', views.TutorListView.as_view(), name='tutor_list'),
    path('dashboard/', views.TutorDashboardView.as_view(), name='tutor_dashboard'),
    path(
        'assignment/create/',
        views.TutoringAssignmentCreateView.as_view(),
        name='assignment_create',
    ),
    path(
        'assignment/<int:pk>/delete/',
        views.TutoringAssignmentDeleteView.as_view(),
        name='assignment_delete',
    ),
    path(
        'assignment/<int:assignment_id>/session/create/',
        views.TutoringSessionCreateView.as_view(),
        name='session_create',
    ),
    path(
        'session/<int:pk>/delete/',
        views.TutoringSessionDeleteView.as_view(),
        name='session_delete',
    ),
    path(
        'tutor/<int:pk>/delete/',
        views.TutorDeleteView.as_view(),
        name='tutor_delete',
    ),
]
