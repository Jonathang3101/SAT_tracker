"""
Custom validators for SAT Tracker application.
"""
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from datetime import date


def validate_sat_score_range(value):
    """Valida que el puntaje esté entre 200 y 800."""
    if not (200 <= value <= 800):
        raise ValidationError(
            f'{value} no está en el rango válido (200-800)',
            code='invalid_sat_score'
        )


def validate_future_date(value):
    """Valida que la fecha no sea futura."""
    if value > date.today():
        raise ValidationError(
            'La fecha no puede ser futura',
            code='future_date'
        )


def validate_positive_duration(value):
    """Valida que la duración sea positiva."""
    if value <= 0:
        raise ValidationError(
            'La duración debe ser mayor a 0 minutos',
            code='invalid_duration'
        )


def validate_no_whitespace_only(value):
    """Valida que el campo no sea solo espacios."""
    if not value or not value.strip():
        raise ValidationError(
            'El campo no puede estar vacío o contener solo espacios',
            code='whitespace_only'
        )


def validate_email_format(value):
    """Valida que el email tenga formato válido."""
    validator = EmailValidator(message='Formato de email inválido')
    validator(value)
