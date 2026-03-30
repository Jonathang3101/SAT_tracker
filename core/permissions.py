"""
Permission mixins and decorators for SAT Tracker application.
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from functools import wraps


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin que requiere que el usuario sea administrador.
    """

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin()

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied('Solo los administradores pueden acceder a esta página')


class CounselorOrAdminMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin que requiere que el usuario sea orientador o administrador.
    """

    def test_func(self):
        return (
            self.request.user.is_authenticated
            and self.request.user.has_counselor_access()
        )

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied(
            'Solo los orientadores y administradores pueden acceder a esta página'
        )


class TutorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin que requiere que el usuario sea tutor.
    """

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_tutor()

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied('Solo los tutores pueden acceder a esta página')


class StudentOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Mixin que permite acceso solo al estudiante propietario o staff.
    """

    def test_func(self):
        if not self.request.user.is_authenticated:
            return False

        # Admin y orientadores pueden ver todo
        if self.request.user.has_counselor_access():
            return True

        # Estudiantes solo pueden ver su propia información
        if self.request.user.is_student():
            from students.models import Student
            student_id = self.kwargs.get('pk') or self.kwargs.get('student_id')
            try:
                student = Student.objects.get(id=student_id)
                return student.email == self.request.user.email
            except Student.DoesNotExist:
                return False

        return False

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied('No tienes permiso para acceder a esta información')


# Decoradores para vistas basadas en funciones


def admin_required(view_func):
    """
    Decorador que requiere que el usuario sea administrador.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied('Debes iniciar sesión')

        if not request.user.is_admin():
            raise PermissionDenied('Solo los administradores pueden acceder')

        return view_func(request, *args, **kwargs)

    return wrapper


def counselor_or_admin_required(view_func):
    """
    Decorador que requiere que el usuario sea orientador o administrador.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied('Debes iniciar sesión')

        if not request.user.has_counselor_access():
            raise PermissionDenied(
                'Solo los orientadores y administradores pueden acceder'
            )

        return view_func(request, *args, **kwargs)

    return wrapper


def tutor_required(view_func):
    """
    Decorador que requiere que el usuario sea tutor.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied('Debes iniciar sesión')

        if not request.user.is_tutor():
            raise PermissionDenied('Solo los tutores pueden acceder')

        return view_func(request, *args, **kwargs)

    return wrapper
