"""
Business logic services for report generation.
"""
import csv
from datetime import date
from django.http import HttpResponse
from django.db.models import Count, Q
from students.models import Student, SATScore
from tutoring.models import TutoringSession, TutoringAssignment


class ReportService:
    """
    Servicio para generar reportes académicos.
    """

    @staticmethod
    def generate_risk_report(start_date: date = None, end_date: date = None) -> dict:
        """
        Genera reporte de estudiantes en riesgo.

        Args:
            start_date: Fecha inicial del filtro (opcional)
            end_date: Fecha final del filtro (opcional)

        Returns:
            dict: Diccionario con estudiantes en riesgo y sus datos
        """
        # Obtener estudiantes activos
        students_data = []

        for student in Student.objects.filter(is_active=True):
            # Obtener el puntaje más reciente
            latest_score = student.sat_scores.first()

            if not latest_score:
                continue

            # Filtrar por fecha si se especifica
            if start_date and latest_score.exam_date < start_date:
                continue
            if end_date and latest_score.exam_date > end_date:
                continue

            # Solo incluir estudiantes con riesgo HIGH o MEDIUM
            if latest_score.risk_level in ['HIGH', 'MEDIUM']:
                students_data.append(
                    {
                        'student': student,
                        'latest_score': latest_score,
                        'risk_level': latest_score.risk_level,
                        'total_score': latest_score.total_score,
                        'exam_date': latest_score.exam_date,
                    }
                )

        return {
            'students': students_data,
            'total_count': len(students_data),
            'high_risk_count': sum(
                1 for s in students_data if s['risk_level'] == 'HIGH'
            ),
            'medium_risk_count': sum(
                1 for s in students_data if s['risk_level'] == 'MEDIUM'
            ),
        }

    @staticmethod
    def generate_tutoring_report(start_date: date = None, end_date: date = None) -> dict:
        """
        Genera reporte de sesiones de tutoría por tutor.

        Args:
            start_date: Fecha inicial del filtro (opcional)
            end_date: Fecha final del filtro (opcional)

        Returns:
            dict: Diccionario con estadísticas por tutor
        """
        from tutoring.models import Tutor

        tutors_data = []

        for tutor in Tutor.objects.filter(is_active=True):
            # Filtrar sesiones por fecha
            sessions = TutoringSession.objects.filter(assignment__tutor=tutor)

            if start_date:
                sessions = sessions.filter(session_date__gte=start_date)
            if end_date:
                sessions = sessions.filter(session_date__lte=end_date)

            # Contar estudiantes únicos
            student_count = (
                sessions.values('assignment__student').distinct().count()
            )

            tutors_data.append(
                {
                    'tutor': tutor,
                    'session_count': sessions.count(),
                    'student_count': student_count,
                    'total_minutes': sum(s.duration_minutes for s in sessions),
                }
            )

        return {
            'tutors': tutors_data,
            'total_sessions': sum(t['session_count'] for t in tutors_data),
            'total_tutors': len(tutors_data),
        }

    @staticmethod
    def filter_by_date_range(queryset, start_date: date = None, end_date: date = None, date_field: str = 'created_at'):
        """
        Filtra un queryset por rango de fechas.

        Args:
            queryset: QuerySet a filtrar
            start_date: Fecha inicial (opcional)
            end_date: Fecha final (opcional)
            date_field: Nombre del campo de fecha

        Returns:
            QuerySet: QuerySet filtrado
        """
        if start_date:
            filter_kwargs = {f'{date_field}__gte': start_date}
            queryset = queryset.filter(**filter_kwargs)

        if end_date:
            filter_kwargs = {f'{date_field}__lte': end_date}
            queryset = queryset.filter(**filter_kwargs)

        return queryset

    @staticmethod
    def export_to_csv(report_data: dict, report_type: str) -> HttpResponse:
        """
        Exporta datos de reporte a formato CSV.

        Args:
            report_data: Datos del reporte
            report_type: Tipo de reporte ('risk' o 'tutoring')

        Returns:
            HttpResponse: Respuesta HTTP con archivo CSV
        """
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = (
            f'attachment; filename="{report_type}_report_{date.today()}.csv"'
        )

        writer = csv.writer(response)

        if report_type == 'risk':
            # Encabezados para reporte de riesgo
            writer.writerow(
                [
                    'ID Estudiante',
                    'Nombre',
                    'Apellido',
                    'Email',
                    'Puntaje Total',
                    'Nivel de Riesgo',
                    'Fecha Examen',
                ]
            )

            # Datos
            for item in report_data.get('students', []):
                student = item['student']
                writer.writerow(
                    [
                        student.student_id,
                        student.first_name,
                        student.last_name,
                        student.email,
                        item['total_score'],
                        item['latest_score'].get_risk_level_display(),
                        item['exam_date'],
                    ]
                )

        elif report_type == 'tutoring':
            # Encabezados para reporte de tutorías
            writer.writerow(
                [
                    'Tutor',
                    'Especialización',
                    'Número de Estudiantes',
                    'Número de Sesiones',
                    'Total Minutos',
                ]
            )

            # Datos
            for item in report_data.get('tutors', []):
                tutor = item['tutor']
                writer.writerow(
                    [
                        tutor.user.get_full_name(),
                        tutor.specialization,
                        item['student_count'],
                        item['session_count'],
                        item['total_minutes'],
                    ]
                )

        return response
