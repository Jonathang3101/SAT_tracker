"""
Funciones de análisis y métricas para el sistema SAT Tracker.
"""
from django.db.models import Count, Avg, Q
from students.models import Student, SATScore
from tutoring.models import TutoringAssignment, TutoringSession
from users.models import User


def get_risk_distribution():
    """
    Obtiene la distribución de estudiantes por nivel de riesgo.
    
    Returns:
        dict: Diccionario con conteos por nivel de riesgo
    """
    risk_data = SATScore.objects.values('risk_level').annotate(count=Count('id'))
    
    distribution = {
        'HIGH': 0,
        'MEDIUM': 0,
        'LOW': 0
    }
    
    for item in risk_data:
        distribution[item['risk_level']] = item['count']
    
    return distribution


def get_score_trends(student_id=None):
    """
    Obtiene las tendencias de puntajes SAT a lo largo del tiempo.
    
    Args:
        student_id: ID del estudiante (opcional, si no se proporciona devuelve promedios generales)
    
    Returns:
        dict: Datos de tendencias con fechas y puntajes
    """
    if student_id:
        scores = SATScore.objects.filter(student_id=student_id).order_by('exam_date')
    else:
        scores = SATScore.objects.all().order_by('exam_date')
    
    dates = []
    reading_scores = []
    writing_scores = []
    math_scores = []
    total_scores = []
    
    for score in scores:
        dates.append(score.exam_date.strftime('%Y-%m-%d'))
        reading_scores.append(score.reading_score)
        writing_scores.append(score.writing_score)
        math_scores.append(score.math_score)
        total_scores.append(score.total_score)
    
    return {
        'dates': dates,
        'reading': reading_scores,
        'writing': writing_scores,
        'math': math_scores,
        'total': total_scores
    }


def get_tutor_performance():
    """
    Obtiene estadísticas de rendimiento de tutores.
    
    Returns:
        dict: Datos de rendimiento por tutor
    """
    from tutoring.models import Tutor
    
    tutors = Tutor.objects.filter(is_active=True)
    
    tutor_names = []
    session_counts = []
    total_hours = []
    
    for tutor in tutors:
        sessions = TutoringSession.objects.filter(assignment__tutor=tutor)
        session_count = sessions.count()
        
        if session_count > 0:
            tutor_names.append(tutor.user.get_full_name())
            session_counts.append(session_count)
            
            # Calcular horas totales
            total_minutes = sum([s.duration_minutes for s in sessions])
            total_hours.append(round(total_minutes / 60, 1))
    
    return {
        'tutors': tutor_names,
        'sessions': session_counts,
        'hours': total_hours
    }


def get_monthly_registrations():
    """
    Obtiene el número de estudiantes registrados por mes.
    
    Returns:
        dict: Datos de registros mensuales
    """
    from django.db.models.functions import TruncMonth
    from datetime import datetime, timedelta
    
    # Últimos 6 meses
    six_months_ago = datetime.now() - timedelta(days=180)
    
    registrations = Student.objects.filter(
        created_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    months = []
    counts = []
    
    for reg in registrations:
        months.append(reg['month'].strftime('%B %Y'))
        counts.append(reg['count'])
    
    return {
        'months': months,
        'counts': counts
    }


def get_average_scores_by_risk():
    """
    Obtiene los puntajes promedio por nivel de riesgo.
    
    Returns:
        dict: Puntajes promedio por nivel de riesgo
    """
    risk_levels = ['HIGH', 'MEDIUM', 'LOW']
    avg_scores = []
    
    for level in risk_levels:
        avg = SATScore.objects.filter(risk_level=level).aggregate(
            avg_total=Avg('total_score')
        )['avg_total']
        avg_scores.append(round(avg, 0) if avg else 0)
    
    return {
        'risk_levels': ['Alto', 'Medio', 'Bajo'],
        'averages': avg_scores
    }


def get_session_frequency():
    """
    Obtiene la frecuencia de sesiones de tutoría por mes.
    
    Returns:
        dict: Datos de frecuencia de sesiones
    """
    from django.db.models.functions import TruncMonth
    from datetime import datetime, timedelta
    
    # Últimos 6 meses
    six_months_ago = datetime.now() - timedelta(days=180)
    
    sessions = TutoringSession.objects.filter(
        session_date__gte=six_months_ago
    ).annotate(
        month=TruncMonth('session_date')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    months = []
    counts = []
    
    for session in sessions:
        months.append(session['month'].strftime('%B %Y'))
        counts.append(session['count'])
    
    return {
        'months': months,
        'counts': counts
    }
