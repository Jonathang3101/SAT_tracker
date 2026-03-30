"""
Business logic services for tutoring management.
"""
from datetime import date
from django.db.models import QuerySet
from django.core.exceptions import ValidationError
from .models import Tutor, TutoringAssignment, TutoringSession
from students.models import Student


class TutoringService:
    """
    Servicio para gestionar operaciones relacionadas con tutorías.
    """

    @staticmethod
    def assign_tutor(student_id: int, tutor_id: int) -> TutoringAssignment:
        """
        Asigna un tutor a un estudiante con validación de nivel de riesgo.

        Args:
            student_id: ID del estudiante
            tutor_id: ID del tutor

        Returns:
            TutoringAssignment: Asignación creada

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
            Tutor.DoesNotExist: Si el tutor no existe
            ValidationError: Si el estudiante no es elegible o ya tiene asignación activa
        """
        student = Student.objects.get(id=student_id)
        tutor = Tutor.objects.get(id=tutor_id)

        # Verificar nivel de riesgo
        latest_score = student.sat_scores.first()
        if not latest_score:
            raise ValidationError(
                'El estudiante debe tener al menos un puntaje SAT registrado'
            )

        if latest_score.risk_level not in ['HIGH', 'MEDIUM']:
            raise ValidationError(
                f'El estudiante tiene nivel de riesgo {latest_score.get_risk_level_display()}. '
                'Solo estudiantes con riesgo Alto o Medio pueden recibir tutorías.'
            )

        # Verificar si ya existe una asignación activa
        existing = TutoringAssignment.objects.filter(
            student=student, tutor=tutor, is_active=True
        ).exists()

        if existing:
            raise ValidationError(
                'Ya existe una asignación activa entre este estudiante y tutor'
            )

        # Crear asignación
        assignment = TutoringAssignment(
            student=student, tutor=tutor, start_date=date.today(), is_active=True
        )
        assignment.full_clean()
        assignment.save()

        return assignment

    @staticmethod
    def end_tutoring(assignment_id: int) -> TutoringAssignment:
        """
        Finaliza una asignación de tutoría.

        Args:
            assignment_id: ID de la asignación

        Returns:
            TutoringAssignment: Asignación finalizada

        Raises:
            TutoringAssignment.DoesNotExist: Si la asignación no existe
        """
        assignment = TutoringAssignment.objects.get(id=assignment_id)
        assignment.end_assignment()
        return assignment

    @staticmethod
    def register_session(assignment_id: int, session_data: dict) -> TutoringSession:
        """
        Registra una sesión de tutoría.

        Args:
            assignment_id: ID de la asignación
            session_data: Diccionario con session_date, duration_minutes, topic, notes

        Returns:
            TutoringSession: Sesión creada

        Raises:
            TutoringAssignment.DoesNotExist: Si la asignación no existe
            ValidationError: Si los datos no son válidos o la asignación no está activa
        """
        assignment = TutoringAssignment.objects.get(id=assignment_id)

        if not assignment.is_active:
            raise ValidationError('La asignación de tutoría no está activa')

        session = TutoringSession(assignment=assignment, **session_data)
        session.full_clean()
        session.save()

        return session

    @staticmethod
    def get_tutor_students(tutor_id: int) -> QuerySet:
        """
        Obtiene los estudiantes asignados a un tutor.

        Args:
            tutor_id: ID del tutor

        Returns:
            QuerySet: Asignaciones activas del tutor

        Raises:
            Tutor.DoesNotExist: Si el tutor no existe
        """
        tutor = Tutor.objects.get(id=tutor_id)
        return tutor.assignments.filter(is_active=True).select_related('student')

    @staticmethod
    def update_session_notes(session_id: int, notes: str) -> TutoringSession:
        """
        Actualiza las notas de una sesión de tutoría.

        Args:
            session_id: ID de la sesión
            notes: Nuevas notas

        Returns:
            TutoringSession: Sesión actualizada

        Raises:
            TutoringSession.DoesNotExist: Si la sesión no existe
        """
        session = TutoringSession.objects.get(id=session_id)
        session.notes = notes
        session.save()  # Actualiza automáticamente updated_at
        return session

    @staticmethod
    def check_tutor_student_access(tutor_id: int, student_id: int) -> bool:
        """
        Verifica si un tutor tiene acceso a un estudiante.

        Args:
            tutor_id: ID del tutor
            student_id: ID del estudiante

        Returns:
            bool: True si el tutor tiene una asignación activa con el estudiante
        """
        return TutoringAssignment.objects.filter(
            tutor_id=tutor_id, student_id=student_id, is_active=True
        ).exists()
