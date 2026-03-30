from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Dashboards por rol
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('counselor_dashboard/', views.counselor_dashboard, name='counselor_dashboard'),
    path('tutor_dashboard/', views.tutor_dashboard, name='tutor_dashboard'),
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    
    # Gestión de usuarios
    path('user/<int:pk>/deactivate/', views.user_deactivate, name='user_deactivate'),
    
    path('', views.dashboard, name='home'),
]