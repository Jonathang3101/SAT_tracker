from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q
from core.permissions import CounselorOrAdminMixin, AdminRequiredMixin
from .models import Student, SATScore
from .services import StudentService, SATScoreService


class StudentListView(CounselorOrAdminMixin, ListView):
    """
    Vista para listar estudiantes con búsqueda y filtros.
    """

    model = Student
    template_name = 'students/student_list.html'
    context_object_name = 'students'
    paginate_by = 25

    def get_queryset(self):
        queryset = Student.objects.filter(is_active=True)

        # Búsqueda
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = StudentService.search_students(search_query)

        # Filtro por nivel de riesgo
        risk_level = self.request.GET.get('risk_level', '')
        if risk_level:
            # Obtener estudiantes con ese nivel de riesgo
            students_with_risk = []
            for student in queryset:
                latest_score = student.sat_scores.first()
                if latest_score and latest_score.risk_level == risk_level:
                    students_with_risk.append(student.id)
            queryset = queryset.filter(id__in=students_with_risk)

        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['risk_level'] = self.request.GET.get('risk_level', '')
        return context



class StudentDetailView(CounselorOrAdminMixin, DetailView):
    """
    Vista para mostrar el detalle y historial completo de un estudiante.
    """

    model = Student
    template_name = 'students/student_detail.html'
    context_object_name = 'student'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.object

        # Obtener historial completo
        history = StudentService.get_student_history(student.id)
        context['sat_scores'] = history['sat_scores']
        context['tutoring_assignments'] = history['tutoring_assignments']

        # Obtener estadísticas de puntajes
        stats = SATScoreService.calculate_score_statistics(student.id)
        context['score_stats'] = stats

        # Obtener puntaje más reciente
        context['latest_score'] = stats.get('latest_score')

        return context



class StudentCreateView(AdminRequiredMixin, CreateView):
    """
    Vista para crear un nuevo estudiante.
    """

    model = Student
    template_name = 'students/student_form.html'
    fields = ['student_id', 'first_name', 'last_name', 'email', 'enrollment_date']
    success_url = reverse_lazy('students:student_list')

    def form_valid(self, form):
        try:
            student_data = form.cleaned_data
            student = StudentService.create_student(student_data)
            messages.success(
                self.request,
                f'Estudiante {student.get_full_name()} creado exitosamente.',
            )
            return redirect('students:student_detail', pk=student.id)
        except Exception as e:
            messages.error(self.request, f'Error al crear estudiante: {str(e)}')
            return self.form_invalid(form)


class StudentUpdateView(AdminRequiredMixin, UpdateView):
    """
    Vista para actualizar datos de un estudiante.
    """

    model = Student
    template_name = 'students/student_form.html'
    fields = ['first_name', 'last_name', 'email', 'enrollment_date', 'is_active']

    def get_success_url(self):
        return reverse_lazy('students:student_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        try:
            student = form.save()
            messages.success(
                self.request,
                f'Estudiante {student.get_full_name()} actualizado exitosamente.',
            )
            return redirect(self.get_success_url())
        except Exception as e:
            messages.error(self.request, f'Error al actualizar estudiante: {str(e)}')
            return self.form_invalid(form)



class SATScoreCreateView(CounselorOrAdminMixin, CreateView):
    """
    Vista para registrar un nuevo puntaje SAT.
    """

    model = SATScore
    template_name = 'students/score_form.html'
    fields = ['reading_score', 'writing_score', 'math_score', 'exam_date']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student_id = self.kwargs.get('student_id')
        context['student'] = get_object_or_404(Student, id=student_id)
        return context

    def form_valid(self, form):
        try:
            student_id = self.kwargs.get('student_id')
            scores = {
                'reading_score': form.cleaned_data['reading_score'],
                'writing_score': form.cleaned_data['writing_score'],
                'math_score': form.cleaned_data['math_score'],
                'exam_date': form.cleaned_data['exam_date'],
            }

            sat_score = SATScoreService.register_score(student_id, scores)

            messages.success(
                self.request,
                f'Puntaje SAT registrado exitosamente. '
                f'Total: {sat_score.total_score}, '
                f'Nivel de Riesgo: {sat_score.get_risk_level_display()}',
            )
            return redirect('students:student_detail', pk=student_id)
        except Exception as e:
            messages.error(self.request, f'Error al registrar puntaje: {str(e)}')
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy(
            'students:student_detail', kwargs={'pk': self.kwargs.get('student_id')}
        )


class StudentDeleteView(AdminRequiredMixin, DeleteView):
    """
    Vista para eliminar un estudiante.
    """

    model = Student
    template_name = 'students/student_confirm_delete.html'
    success_url = reverse_lazy('students:student_list')

    def form_valid(self, form):
        student_name = self.object.get_full_name()
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                f'Estudiante {student_name} eliminado exitosamente.',
            )
            return response
        except Exception as e:
            messages.error(self.request, f'Error al eliminar estudiante: {str(e)}')
            return redirect('students:student_list')


class SATScoreDeleteView(AdminRequiredMixin, DeleteView):
    """
    Vista para eliminar un puntaje SAT.
    """

    model = SATScore
    template_name = 'students/score_confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy(
            'students:student_detail', kwargs={'pk': self.object.student.pk}
        )

    def form_valid(self, form):
        student_name = self.object.student.get_full_name()
        try:
            response = super().form_valid(form)
            messages.success(
                self.request,
                f'Puntaje SAT de {student_name} eliminado exitosamente.',
            )
            return response
        except Exception as e:
            messages.error(self.request, f'Error al eliminar puntaje: {str(e)}')
            return redirect('students:student_list')

