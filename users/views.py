from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.db.models import Count, Avg, Q
from django.views.generic import DeleteView
from .models import User
from students.models import Student, SATScore
from tutoring.models import TutoringAssignment, TutoringSession, Tutor


def custom_login(request):
    """Vista personalizada de inicio de sesión."""
    if request.user.is_authenticated:
        return redirect('users:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenido, {user.get_full_name()}')

            if user.role == 'ADMIN':
                return redirect('users:admin_dashboard')
            elif user.role == 'COUNSELOR':
                return redirect('users:counselor_dashboard')
            elif user.role == 'TUTOR':
                return redirect('users:tutor_dashboard')
            elif user.role == 'STUDENT':
                return redirect('users:student_dashboard')
            else:
                return redirect('users:dashboard')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')

    return render(request, 'registration/login.html')


def custom_logout(request):
    """Vista personalizada de cierre de sesión."""
    logout(request)
    messages.success(request, 'Has cerrado sesión exitosamente')
    return redirect('users:login')


@login_required
def dashboard(request):
    """Redirige al dashboard apropiado según el rol del usuario."""
    user = request.user
    if user.role == 'ADMIN':
        return redirect('users:admin_dashboard')
    elif user.role == 'COUNSELOR':
        return redirect('users:counselor_dashboard')
    elif user.role == 'TUTOR':
        return redirect('users:tutor_dashboard')
    elif user.role == 'STUDENT':
        return redirect('users:student_dashboard')

    return render(request, 'registration/login.html')


@login_required
def admin_dashboard(request):
    """
    Dashboard para administradores.
    
    Explicación:
    - Muestra estadísticas generales del sistema
    - Total de usuarios por rol
    - Total de estudiantes y sus niveles de riesgo
    - Estadísticas de tutorías activas
    - Puntajes SAT promedio
    """
    # Verify if the user is admin
    if not request.user.has_admin_access():
        messages.error(request, 'No tienes permisos para acceder a esta página.')
        return redirect('users:dashboard')
    
    # users stats 
    total_users = User.objects.filter(is_active=True).count()
    users_by_role = User.objects.filter(is_active=True).values('role').annotate(count=Count('id'))
    
    # students stats 
    total_students = Student.objects.filter(is_active=True).count()
    students_by_risk = SATScore.objects.values('risk_level').annotate(count=Count('id'))
    
    # tutoring stats 
    active_assignments = TutoringAssignment.objects.filter(is_active=True).count()
    total_sessions = TutoringSession.objects.count()
    
    # avg score
    avg_scores = SATScore.objects.aggregate(
        avg_reading=Avg('reading_score'),
        avg_writing=Avg('writing_score'),
        avg_math=Avg('math_score'),
        avg_total=Avg('total_score')
    )
    
    #  recent students
    recent_students = Student.objects.filter(is_active=True).order_by('-created_at')[:5]
    
    # recent tutoring sessions
    recent_sessions = TutoringSession.objects.select_related(
        'assignment__student',
        'assignment__tutor__user'
    ).order_by('-session_date')[:10]
    
    context = {
        'total_users': total_users,
        'users_by_role': users_by_role,
        'total_students': total_students,
        'students_by_risk': students_by_risk,
        'active_assignments': active_assignments,
        'total_sessions': total_sessions,
        'avg_scores': avg_scores,
        'recent_students': recent_students,
        'recent_sessions': recent_sessions,
    }
    
    return render(request, 'dashboards/admin_dashboard.html', context)


@login_required
def counselor_dashboard(request):
    """
    Dashboard para orientadores.
    
    Explicación:
    - Muestra estudiantes en riesgo que necesitan atención
    - Estadísticas de asignaciones de tutoría
    - Estudiantes sin tutor asignado
    - Puntajes recientes registrados
    """
    # Verificar que el usuario sea orientador o admin
    if not request.user.has_counselor_access():
        messages.error(request, 'No tienes permisos para acceder a esta página.')
        return redirect('users:dashboard')
    
    #  students in high risk
    high_risk_students = Student.objects.filter(
        is_active=True,
        sat_scores__risk_level='HIGH'
    ).distinct().order_by('last_name')[:10]
    
    # stundets mid risk
    medium_risk_students = Student.objects.filter(
        is_active=True,
        sat_scores__risk_level='MEDIUM'
    ).distinct().order_by('last_name')[:10]
    
    # students with an unassigned tutor
    students_without_tutor = Student.objects.filter(
        is_active=True,
        sat_scores__risk_level__in=['HIGH', 'MEDIUM']
    ).exclude(
        tutoring_assignments__is_active=True
    ).distinct()[:10]
    
    # actives assignments
    active_assignments = TutoringAssignment.objects.filter(
        is_active=True
    ).select_related('student', 'tutor__user').order_by('-created_at')[:10]
    
    # recents scores
    recent_scores = SATScore.objects.select_related('student').order_by('-created_at')[:10]
    
    context = {
        'high_risk_students': high_risk_students,
        'medium_risk_students': medium_risk_students,
        'students_without_tutor': students_without_tutor,
        'active_assignments': active_assignments,
        'recent_scores': recent_scores,
    }
    
    return render(request, 'dashboards/counselor_dashboard.html', context)


@login_required
def tutor_dashboard(request):
    """
    Dashboard para tutores.
    
    Explicación:
    - Muestra los estudiantes asignados al tutor
    - Sesiones de tutoría recientes y próximas
    - Estadísticas de sus sesiones
    - Progreso de sus estudiantes
    """
    # verify if the user is a tutor
    if not request.user.has_tutor_access():
        messages.error(request, 'No tienes permisos para acceder a esta página.')
        return redirect('users:dashboard')
    
    # get tutor profile
    try:
        tutor = Tutor.objects.get(user=request.user)
    except Tutor.DoesNotExist:
        messages.warning(request, 'No tienes un perfil de tutor configurado.')
        return render(request, 'dashboards/tutor_dashboard.html', {'tutor': None})
    
    # assigned students
    my_assignments = TutoringAssignment.objects.filter(
        tutor=tutor,
        is_active=True
    ).select_related('student').order_by('student__last_name')
    
    # ricent sections
    recent_sessions = TutoringSession.objects.filter(
        assignment__tutor=tutor
    ).select_related('assignment__student').order_by('-session_date')[:10]
    
    # tutor stats
    total_sessions = TutoringSession.objects.filter(assignment__tutor=tutor).count()
    total_hours = TutoringSession.objects.filter(
        assignment__tutor=tutor
    ).aggregate(total=Count('duration_minutes'))['total'] or 0
    
    
    total_hours_formatted = round(total_hours / 60, 1) if total_hours else 0
    
    context = {
        'tutor': tutor,
        'my_assignments': my_assignments,
        'recent_sessions': recent_sessions,
        'total_sessions': total_sessions,
        'total_hours': total_hours_formatted,
    }
    
    return render(request, 'dashboards/tutor_dashboard.html', context)


@login_required
def student_dashboard(request):
    """
    Dashboard para estudiantes.
    
    Explicación:
    - Muestra sus puntajes SAT
    - Su tutor asignado (si tiene)
    - Sesiones de tutoría recibidas
    - Progreso a lo largo del tiempo
    """
    # verify user is student
    if not request.user.is_student():
        messages.error(request, 'No tienes permisos para acceder a esta página.')
        return redirect('users:dashboard')
    
    # search user associated to the student email
    try:
        student = Student.objects.get(email=request.user.email, is_active=True)
    except Student.DoesNotExist:
        messages.warning(request, 'No tienes un perfil de estudiante configurado.')
        return render(request, 'dashboards/student_dashboard.html', {'student': None})
    
    # Sat student scores
    sat_scores = SATScore.objects.filter(student=student).order_by('-exam_date')
    
    # last score
    latest_score = sat_scores.first()
    
    # assigned tutor
    active_assignment = TutoringAssignment.objects.filter(
        student=student,
        is_active=True
    ).select_related('tutor__user').first()
    
    # tutoring session
    tutoring_sessions = TutoringSession.objects.filter(
        assignment__student=student
    ).select_related('assignment__tutor__user').order_by('-session_date')[:10]
    
    context = {
        'student': student,
        'sat_scores': sat_scores,
        'latest_score': latest_score,
        'active_assignment': active_assignment,
        'tutoring_sessions': tutoring_sessions,
    }
    
    return render(request, 'dashboards/student_dashboard.html', context)



@login_required
def user_deactivate(request, pk):
    """
    Vista para desactivar un usuario (soft delete).
    
    Explicación:
    - No elimina físicamente el usuario de la base de datos
    - Solo marca el usuario como inactivo (is_active=False)
    - Preserva el historial y relaciones del usuario
    - Solo admins pueden desactivar usuarios
    """
    # Verificar permisos de admin
    if not request.user.has_admin_access():
        messages.error(request, 'No tienes permisos para realizar esta acción.')
        return redirect('users:dashboard')
    
    # Obtener el usuario a desactivar
    user_to_deactivate = get_object_or_404(User, pk=pk)
    
    # Prevenir que un admin se desactive a sí mismo
    if user_to_deactivate.id == request.user.id:
        messages.error(request, 'No puedes desactivar tu propia cuenta.')
        return redirect('users:admin_dashboard')
    
    if request.method == 'POST':
        user_to_deactivate.is_active = False
        user_to_deactivate.save()
        messages.success(
            request,
            f'Usuario {user_to_deactivate.get_full_name()} desactivado exitosamente.'
        )
        return redirect('users:admin_dashboard')
    
    context = {
        'user_to_deactivate': user_to_deactivate
    }
    return render(request, 'users/user_confirm_deactivate.html', context)
