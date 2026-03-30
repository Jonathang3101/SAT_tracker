from django.db import models
from django.conf import settings
from students.models import Student
from core.validators import validate_positive_duration


class Tutor(models.Model):
    """
    Modelo que representa a un tutor en el sistema.
    Tiene una relación uno-a-uno con el modelo User.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tutor_profile',
        verbose_name='Usuario'
    )
    specialization = models.CharField(
        max_length=100,
        verbose_name='Especialización',
        help_text='Área de especialización del tutor'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo',
        help_text='Indica si el tutor está activo'
    )

    class Meta:
        verbose_name = 'Tutor'
        verbose_name_plural = 'Tutores'

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.specialization}"

    def get_active_assignments(self):
        """Retorna las asignaciones activas del tutor."""
        return self.assignments.filter(is_active=True)



class TutoringAssignment(models.Model):
    """
    Modelo que representa la asignación de un tutor a un estudiante.
    """
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='tutoring_assignments',
        verbose_name='Estudiante'
    )
    tutor = models.ForeignKey(
        Tutor,
        on_delete=models.CASCADE,
        related_name='assignments',
        verbose_name='Tutor'
    )
    start_date = models.DateField(
        verbose_name='Fecha de Inicio',
        help_text='Fecha en que inicia la tutoría'
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha de Finalización',
        help_text='Fecha en que finaliza la tutoría'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activa',
        help_text='Indica si la asignación está activa'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )

    class Meta:
        verbose_name = 'Asignación de Tutoría'
        verbose_name_plural = 'Asignaciones de Tutoría'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'is_active']),
            models.Index(fields=['tutor', 'is_active']),
        ]
        # Evitar asignaciones duplicadas activas
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'tutor'],
                condition=models.Q(is_active=True),
                name='unique_active_assignment'
            )
        ]

    def __str__(self):
        return f"{self.tutor.user.get_full_name()} -> {self.student.get_full_name()}"

    def end_assignment(self):
        """Finaliza la asignación de tutoría."""
        from datetime import date
        self.end_date = date.today()
        self.is_active = False
        self.save()

    def get_session_count(self):
        """Retorna el número de sesiones realizadas."""
        return self.sessions.count()



class TutoringSession(models.Model):
    """
    Modelo que representa una sesión de tutoría.
    """
    assignment = models.ForeignKey(
        TutoringAssignment,
        on_delete=models.CASCADE,
        related_name='sessions',
        verbose_name='Asignación'
    )
    session_date = models.DateField(
        verbose_name='Fecha de la Sesión'
    )
    duration_minutes = models.IntegerField(
        validators=[validate_positive_duration],
        verbose_name='Duración (minutos)',
        help_text='Duración de la sesión en minutos'
    )
    topic = models.CharField(
        max_length=200,
        verbose_name='Tema',
        help_text='Tema tratado en la sesión'
    )
    notes = models.TextField(
        blank=True,
        verbose_name='Notas',
        help_text='Observaciones adicionales sobre la sesión'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Registro'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )

    class Meta:
        verbose_name = 'Sesión de Tutoría'
        verbose_name_plural = 'Sesiones de Tutoría'
        ordering = ['-session_date']
        indexes = [
            models.Index(fields=['assignment', 'session_date']),
        ]

    def __str__(self):
        return f"{self.assignment.student.get_full_name()} - {self.topic} ({self.session_date})"

    def clean(self):
        """Validación adicional del modelo."""
        super().clean()
        from django.core.exceptions import ValidationError
        
        # Validar que la duración sea positiva
        if self.duration_minutes is not None and self.duration_minutes <= 0:
            raise ValidationError({
                'duration_minutes': 'La duración debe ser mayor a 0 minutos'
            })
