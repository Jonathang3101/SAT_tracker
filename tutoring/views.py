from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, DetailView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from core.permissions import CounselorOrAdminMixin, TutorRequiredMixin
from .models import Tutor, TutoringAssignment, TutoringSession
from .services import TutoringService
from students.models import Student


class TutoringAssignmentCreateView(CounselorOrAdminMixin, CreateView):
    """
    Vista para asignar un tutor a un estudiante.
    """

    model = TutoringAssignment
    template_name = 'tutoring/assignment_form.html'
    fields = ['student', 'tutor']
    success_url = reverse_lazy('students:student_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Obtener estudiantes elegibles (con riesgo HIGH o MEDIUM)
        from students.services import StudentService

        eligible_students = StudentService.get_students_at_risk(['HIGH', 'MEDIUM'])
        context['eligible_students'] = eligible_students
        context['tutors'] = Tutor.objects.filter(is_active=True)
        return context

    def form_valid(self, form):
        try:
            student_id = form.cleaned_data['student'].id
            tutor_id = form.cleaned_data['tutor'].id

            assignment = TutoringService.assign_tutor(student_id, tutor_id)

            messages.success(
                self.request,
                f'Tutor {assignment.tutor.user.get_full_name()} asignado exitosamente '
                f'a {assignment.student.get_full_name()}',
            )
            return redirect('students:student_detail', pk=student_id)
        except Exception as e:
            messages.error(self.request, f'Error al asignar tutor: {str(e)}')
            return self.form_invalid(form)



class TutoringSessionCreateView(TutorRequiredMixin, CreateView):
    """
    Vista para registrar una sesión de tutoría.
    """

    model = TutoringSession
    template_name = 'tutoring/session_form.html'
    fields = ['session_date', 'duration_minutes', 'topic', 'notes']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        assignment_id = self.kwargs.get('assignment_id')
        context['assignment'] = get_object_or_404(TutoringAssignment, id=assignment_id)
        return context

    def form_valid(self, form):
        try:
            assignment_id = self.kwargs.get('assignment_id')
            session_data = {
                'session_date': form.cleaned_data['session_date'],
                'duration_minutes': form.cleaned_data['duration_minutes'],
                'topic': form.cleaned_data['topic'],
                'notes': form.cleaned_data.get('notes', ''),
            }

            session = TutoringService.register_session(assignment_id, session_data)

            messages.success(
                self.request, f'Sesión de tutoría registrada exitosamente.'
            )
            return redirect('tutoring:tutor_dashboard')
        except Exception as e:
            messages.error(self.request, f'Error al registrar sesión: {str(e)}')
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy('tutoring:tutor_dashboard')



class TutorDashboardView(TutorRequiredMixin, ListView):
    """
    Vista del dashboard para tutores mostrando sus estudiantes asignados.
    """

    model = TutoringAssignment
    template_name = 'tutoring/tutor_dashboard.html'
    context_object_name = 'assignments'

    def get_queryset(self):
        # Obtener el perfil de tutor del usuario actual
        try:
            tutor = Tutor.objects.get(user=self.request.user)
            return TutoringService.get_tutor_students(tutor.id)
        except Tutor.DoesNotExist:
            return TutoringAssignment.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtener sesiones recientes del tutor
        try:
            tutor = Tutor.objects.get(user=self.request.user)
            recent_sessions = TutoringSession.objects.filter(
                assignment__tutor=tutor
            ).order_by('-session_date')[:10]
            context['recent_sessions'] = recent_sessions
        except Tutor.DoesNotExist:
            context['recent_sessions'] = []

        return context


class TutoringAssignmentDeleteView(CounselorOrAdminMixin, DeleteView):
    """
    Vista para eliminar una asignación de tutoría.
    """

    model = TutoringAssignment
    template_name = 'tutoring/assignment_confirm_delete.html'
    success_url = reverse_lazy('students:student_list')

    def form_valid(self, form):
        assignment_info = str(self.object)
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                f'Asignación de tutoría "{assignment_info}" eliminada exitosamente.',
            )
            return response
        except Exception as e:
            messages.error(self.request, f'Error al eliminar asignación: {str(e)}')
            return redirect('students:student_list')


class TutorListView(CounselorOrAdminMixin, ListView):
    """
    Vista para listar tutores.
    """
    model = Tutor
    template_name = 'tutoring/tutor_list.html'
    context_object_name = 'tutors'

    def get_queryset(self):
        return Tutor.objects.select_related('user').filter(is_active=True)


class TutoringSessionDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    Vista para eliminar una sesión de tutoría.
    
    Explicación:
    - Permite a los admins y orientadores eliminar cualquier sesión
    - Los tutores pueden eliminar sus propias sesiones
    - Verifica permisos según el rol del usuario
    """
    model = TutoringSession
    template_name = 'tutoring/session_confirm_delete.html'
    
    def test_func(self):
        """
        Verifica permisos personalizados:
        - Admins y orientadores: pueden eliminar cualquier sesión
        - Tutores: solo sus propias sesiones
        """
        # Admins y orientadores tienen acceso completo
        if self.request.user.has_counselor_access():
            return True
        
        # Tutores solo pueden eliminar sus propias sesiones
        if self.request.user.is_tutor():
            try:
                session = self.get_object()
                tutor = Tutor.objects.get(user=self.request.user)
                return session.assignment.tutor == tutor
            except (Tutor.DoesNotExist, TutoringSession.DoesNotExist):
                return False
        
        return False
    
    def get_success_url(self):
        """Redirige según el rol del usuario."""
        if self.request.user.has_counselor_access():
            return reverse_lazy('users:admin_dashboard')
        return reverse_lazy('tutoring:tutor_dashboard')
    
    def form_valid(self, form):
        """Muestra mensaje de confirmación al eliminar."""
        session_info = f"{self.object.assignment.student.get_full_name()} - {self.object.session_date}"
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                f'Sesión de tutoría "{session_info}" eliminada exitosamente.'
            )
            return response
        except Exception as e:
            messages.error(self.request, f'Error al eliminar sesión: {str(e)}')
            if self.request.user.has_counselor_access():
                return redirect('users:admin_dashboard')
            return redirect('tutoring:tutor_dashboard')


class TutorDeleteView(CounselorOrAdminMixin, DeleteView):
    """
    Vista para eliminar un tutor.
    
    Explicación:
    - Verifica que el tutor no tenga asignaciones activas
    - Solo admins y orientadores pueden eliminar tutores
    - Marca el tutor como inactivo en lugar de eliminarlo físicamente
    """
    model = Tutor
    template_name = 'tutoring/tutor_confirm_delete.html'
    success_url = reverse_lazy('tutoring:tutor_list')
    
    def get_context_data(self, **kwargs):
        """Agrega información sobre asignaciones activas."""
        context = super().get_context_data(**kwargs)
        tutor = self.object
        active_assignments = TutoringAssignment.objects.filter(
            tutor=tutor,
            is_active=True
        ).count()
        context['active_assignments'] = active_assignments
        return context
    
    def form_valid(self, form):
        """
        Verifica que no tenga asignaciones activas antes de eliminar.
        Si tiene asignaciones, solo lo marca como inactivo.
        """
        tutor = self.object
        tutor_name = tutor.user.get_full_name()
        
        # Verificar si tiene asignaciones activas
        active_assignments = TutoringAssignment.objects.filter(
            tutor=tutor,
            is_active=True
        ).count()
        
        if active_assignments > 0:
            # Si tiene asignaciones activas, solo desactivar
            tutor.is_active = False
            tutor.save()
            messages.warning(
                self.request,
                f'El tutor {tutor_name} tiene {active_assignments} asignación(es) activa(s). '
                f'Se ha marcado como inactivo en lugar de eliminarlo.'
            )
            return redirect(self.success_url)
        
        # Si no tiene asignaciones activas, eliminar
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                f'Tutor {tutor_name} eliminado exitosamente.'
            )
            return response
        except Exception as e:
            messages.error(self.request, f'Error al eliminar tutor: {str(e)}')
            return redirect(self.success_url)
