from django.db import models
from django.core.validators import EmailValidator
from core.validators import (
    validate_no_whitespace_only,
    validate_sat_score_range,
    validate_future_date
)


class Student(models.Model):
    """
    Modelo que representa a un estudiante en el sistema SAT Tracker.
    """
    student_id = models.CharField(
        max_length=20,
        unique=True,
        validators=[validate_no_whitespace_only],
        verbose_name='ID de Estudiante',
        help_text='Identificación única del estudiante'
    )
    first_name = models.CharField(
        max_length=100,
        validators=[validate_no_whitespace_only],
        verbose_name='Nombre'
    )
    last_name = models.CharField(
        max_length=100,
        validators=[validate_no_whitespace_only],
        verbose_name='Apellido'
    )
    email = models.EmailField(
        unique=True,
        validators=[EmailValidator()],
        verbose_name='Correo Electrónico'
    )
    enrollment_date = models.DateField(
        verbose_name='Fecha de Inscripción',
        help_text='Fecha en que el estudiante se inscribió en el programa'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo',
        help_text='Indica si el estudiante está activo en el sistema'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )

    class Meta:
        verbose_name = 'Estudiante'
        verbose_name_plural = 'Estudiantes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student_id']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"

    def get_full_name(self):
        """Retorna el nombre completo del estudiante."""
        return f"{self.first_name} {self.last_name}"

    def clean(self):
        """Validación adicional del modelo."""
        super().clean()
        # Validar que los campos no sean solo espacios
        if self.first_name and not self.first_name.strip():
            from django.core.exceptions import ValidationError
            raise ValidationError({
                'first_name': 'El nombre no puede contener solo espacios'
            })
        if self.last_name and not self.last_name.strip():
            from django.core.exceptions import ValidationError
            raise ValidationError({
                'last_name': 'El apellido no puede contener solo espacios'
            })



class SATScore(models.Model):
    """
    Modelo que representa un puntaje SAT de un estudiante.
    Calcula automáticamente el puntaje total y el nivel de riesgo.
    """
    RISK_LEVEL_CHOICES = [
        ('LOW', 'Bajo'),
        ('MEDIUM', 'Medio'),
        ('HIGH', 'Alto'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='sat_scores',
        verbose_name='Estudiante'
    )
    reading_score = models.IntegerField(
        validators=[validate_sat_score_range],
        verbose_name='Puntaje de Lectura',
        help_text='Puntaje entre 200 y 800'
    )
    writing_score = models.IntegerField(
        validators=[validate_sat_score_range],
        verbose_name='Puntaje de Escritura',
        help_text='Puntaje entre 200 y 800'
    )
    math_score = models.IntegerField(
        validators=[validate_sat_score_range],
        verbose_name='Puntaje de Matemáticas',
        help_text='Puntaje entre 200 y 800'
    )
    total_score = models.IntegerField(
        editable=False,
        verbose_name='Puntaje Total',
        help_text='Suma de los tres puntajes'
    )
    risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVEL_CHOICES,
        editable=False,
        verbose_name='Nivel de Riesgo'
    )
    exam_date = models.DateField(
        validators=[validate_future_date],
        verbose_name='Fecha del Examen'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Registro'
    )

    class Meta:
        verbose_name = 'Puntaje SAT'
        verbose_name_plural = 'Puntajes SAT'
        ordering = ['-exam_date']
        indexes = [
            models.Index(fields=['student', 'exam_date']),
            models.Index(fields=['risk_level']),
        ]

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.total_score} ({self.exam_date})"

    def calculate_total_score(self):
        """Calcula el puntaje total sumando las tres secciones."""
        return self.reading_score + self.writing_score + self.math_score

    def calculate_risk_level(self):
        """Calcula el nivel de riesgo basado en el puntaje total."""
        total = self.total_score
        if total < 1000:
            return 'HIGH'
        elif 1000 <= total <= 1200:
            return 'MEDIUM'
        else:
            return 'LOW'

    def save(self, *args, **kwargs):
        """Override save para calcular automáticamente total_score y risk_level."""
        # Calcular puntaje total
        self.total_score = self.calculate_total_score()
        # Calcular nivel de riesgo
        self.risk_level = self.calculate_risk_level()
        super().save(*args, **kwargs)

    def clean(self):
        """Validación adicional del modelo."""
        super().clean()
        from django.core.exceptions import ValidationError
        
        # Validar rangos de puntajes
        for field_name, score in [
            ('reading_score', self.reading_score),
            ('writing_score', self.writing_score),
            ('math_score', self.math_score)
        ]:
            if score is not None and not (200 <= score <= 800):
                raise ValidationError({
                    field_name: f'El puntaje debe estar entre 200 y 800'
                })
