"""
Business logic services for student management.
"""
from django.db.models import QuerySet
from django.core.exceptions import ValidationError
from .models import Student, SATScore


class StudentService:
    """
    Servicio para gestionar operaciones relacionadas con estudiantes.
    """

    @staticmethod
    def create_student(student_data: dict) -> Student:
        """
        Crea un nuevo estudiante con validación.

        Args:
            student_data: Diccionario con los datos del estudiante

        Returns:
            Student: Instancia del estudiante creado

        Raises:
            ValidationError: Si los datos no son válidos
        """
        student = Student(**student_data)
        student.full_clean()  # Ejecuta todas las validaciones
        student.save()
        return student

    @staticmethod
    def update_student(student_id: int, data: dict) -> Student:
        """
        Actualiza los datos de un estudiante existente.

        Args:
            student_id: ID del estudiante a actualizar
            data: Diccionario con los datos a actualizar

        Returns:
            Student: Instancia del estudiante actualizado

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
            ValidationError: Si los datos no son válidos
        """
        student = Student.objects.get(id=student_id)

        for field, value in data.items():
            setattr(student, field, value)

        student.full_clean()
        student.save()
        return student

    @staticmethod
    def get_student_history(student_id: int) -> dict:
        """
        Obtiene el historial completo de un estudiante.

        Args:
            student_id: ID del estudiante

        Returns:
            dict: Diccionario con información del estudiante, puntajes y tutorías

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
        """
        student = Student.objects.get(id=student_id)

        return {
            'student': student,
            'sat_scores': student.sat_scores.all().order_by('-exam_date'),
            'tutoring_assignments': student.tutoring_assignments.all().order_by(
                '-created_at'
            ),
        }

    @staticmethod
    def get_students_at_risk(risk_levels: list = None) -> QuerySet:
        """
        Obtiene estudiantes con niveles de riesgo específicos.

        Args:
            risk_levels: Lista de niveles de riesgo ('HIGH', 'MEDIUM', 'LOW')
                        Si es None, retorna estudiantes con HIGH o MEDIUM

        Returns:
            QuerySet: Estudiantes que cumplen con los criterios
        """
        if risk_levels is None:
            risk_levels = ['HIGH', 'MEDIUM']

        # Obtener el último puntaje de cada estudiante
        students_with_risk = []
        for student in Student.objects.filter(is_active=True):
            latest_score = student.sat_scores.first()  # Ya está ordenado por -exam_date
            if latest_score and latest_score.risk_level in risk_levels:
                students_with_risk.append(student.id)

        return Student.objects.filter(id__in=students_with_risk)

    @staticmethod
    def search_students(query: str) -> QuerySet:
        """
        Busca estudiantes por nombre o ID.

        Args:
            query: Término de búsqueda

        Returns:
            QuerySet: Estudiantes que coinciden con la búsqueda
        """
        from django.db.models import Q

        return Student.objects.filter(
            Q(student_id__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )



class SATScoreService:
    """
    Servicio para gestionar operaciones relacionadas con puntajes SAT.
    """

    @staticmethod
    def register_score(student_id: int, scores: dict) -> SATScore:
        """
        Registra un nuevo puntaje SAT con cálculo automático de riesgo.

        Args:
            student_id: ID del estudiante
            scores: Diccionario con reading_score, writing_score, math_score, exam_date

        Returns:
            SATScore: Instancia del puntaje creado

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
            ValidationError: Si los datos no son válidos
        """
        student = Student.objects.get(id=student_id)

        sat_score = SATScore(student=student, **scores)
        sat_score.full_clean()
        sat_score.save()  # El save() calcula automáticamente total_score y risk_level

        return sat_score

    @staticmethod
    def get_latest_score(student_id: int) -> SATScore:
        """
        Obtiene el puntaje más reciente de un estudiante.

        Args:
            student_id: ID del estudiante

        Returns:
            SATScore: Puntaje más reciente o None si no tiene puntajes

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
        """
        student = Student.objects.get(id=student_id)
        return student.sat_scores.first()  # Ya está ordenado por -exam_date

    @staticmethod
    def get_score_history(student_id: int) -> QuerySet:
        """
        Obtiene el historial de puntajes ordenado cronológicamente.

        Args:
            student_id: ID del estudiante

        Returns:
            QuerySet: Puntajes ordenados por fecha descendente

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
        """
        student = Student.objects.get(id=student_id)
        return student.sat_scores.all().order_by('-exam_date')

    @staticmethod
    def calculate_score_statistics(student_id: int) -> dict:
        """
        Calcula estadísticas de puntajes para un estudiante.

        Args:
            student_id: ID del estudiante

        Returns:
            dict: Diccionario con latest_score, average_score, first_score

        Raises:
            Student.DoesNotExist: Si el estudiante no existe
        """
        from django.db.models import Avg

        student = Student.objects.get(id=student_id)
        scores = student.sat_scores.all()

        if not scores.exists():
            return {
                'latest_score': None,
                'average_score': None,
                'first_score': None,
                'score_count': 0,
            }

        latest = scores.first()  # Más reciente
        first = scores.last()  # Más antiguo
        average = scores.aggregate(Avg('total_score'))['total_score__avg']

        return {
            'latest_score': latest,
            'average_score': round(average, 2) if average else None,
            'first_score': first,
            'score_count': scores.count(),
        }
