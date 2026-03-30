"""
Vistas compartidas y endpoints JSON para gráficos.
"""
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from core.permissions import counselor_or_admin_required
from .analytics import (
    get_risk_distribution,
    get_score_trends,
    get_tutor_performance,
    get_monthly_registrations,
    get_average_scores_by_risk,
    get_session_frequency
)


@login_required
@counselor_or_admin_required
def analytics_dashboard(request):
    """
    Vista principal del dashboard de analytics.
    
    Explicación:
    - Renderiza la página con todos los gráficos
    - Los datos se cargan dinámicamente via AJAX
    """
    return render(request, 'analytics/dashboard.html')


@login_required
@counselor_or_admin_required
def risk_distribution_data(request):
    """
    Endpoint JSON para distribución de riesgo.
    
    Explicación:
    - Devuelve datos en formato JSON para gráfico de pie/dona
    - Solo accesible para orientadores y admins
    """
    data = get_risk_distribution()
    
    return JsonResponse({
        'labels': ['Riesgo Alto', 'Riesgo Medio', 'Riesgo Bajo'],
        'data': [data['HIGH'], data['MEDIUM'], data['LOW']],
        'backgroundColor': ['#EF4444', '#F59E0B', '#10B981']
    })


@login_required
@counselor_or_admin_required
def score_trends_data(request):
    """
    Endpoint JSON para tendencias de puntajes.
    
    Explicación:
    - Devuelve datos de puntajes a lo largo del tiempo
    - Puede filtrar por estudiante específico
    """
    student_id = request.GET.get('student_id')
    data = get_score_trends(student_id)
    
    return JsonResponse({
        'labels': data['dates'],
        'datasets': [
            {
                'label': 'Lectura',
                'data': data['reading'],
                'borderColor': '#3B82F6',
                'backgroundColor': 'rgba(59, 130, 246, 0.1)'
            },
            {
                'label': 'Escritura',
                'data': data['writing'],
                'borderColor': '#10B981',
                'backgroundColor': 'rgba(16, 185, 129, 0.1)'
            },
            {
                'label': 'Matemáticas',
                'data': data['math'],
                'borderColor': '#8B5CF6',
                'backgroundColor': 'rgba(139, 92, 246, 0.1)'
            },
            {
                'label': 'Total',
                'data': data['total'],
                'borderColor': '#F59E0B',
                'backgroundColor': 'rgba(245, 158, 11, 0.1)'
            }
        ]
    })


@login_required
@counselor_or_admin_required
def tutor_performance_data(request):
    """
    Endpoint JSON para rendimiento de tutores.
    
    Explicación:
    - Devuelve estadísticas de sesiones y horas por tutor
    """
    data = get_tutor_performance()
    
    return JsonResponse({
        'labels': data['tutors'],
        'sessions': data['sessions'],
        'hours': data['hours']
    })


@login_required
@counselor_or_admin_required
def monthly_registrations_data(request):
    """
    Endpoint JSON para registros mensuales.
    
    Explicación:
    - Devuelve número de estudiantes registrados por mes
    """
    data = get_monthly_registrations()
    
    return JsonResponse({
        'labels': data['months'],
        'data': data['counts']
    })


@login_required
@counselor_or_admin_required
def average_scores_by_risk_data(request):
    """
    Endpoint JSON para puntajes promedio por nivel de riesgo.
    
    Explicación:
    - Devuelve puntajes promedio agrupados por nivel de riesgo
    """
    data = get_average_scores_by_risk()
    
    return JsonResponse({
        'labels': data['risk_levels'],
        'data': data['averages'],
        'backgroundColor': ['#EF4444', '#F59E0B', '#10B981']
    })


@login_required
@counselor_or_admin_required
def session_frequency_data(request):
    """
    Endpoint JSON para frecuencia de sesiones.
    
    Explicación:
    - Devuelve número de sesiones de tutoría por mes
    """
    data = get_session_frequency()
    
    return JsonResponse({
        'labels': data['months'],
        'data': data['counts']
    })
