from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Modelo de usuario personalizado con roles para el sistema SAT Tracker.
    Extiende AbstractUser de Django para agregar roles específicos.
    """
    ROLE_CHOICES = [
        ('ADMIN', 'Administrador'),
        ('COUNSELOR', 'Orientador'),
        ('TUTOR', 'Tutor'),
        ('STUDENT', 'Estudiante'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        verbose_name='Rol',
        help_text='Rol del usuario en el sistema'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo',
        help_text='Indica si el usuario puede acceder al sistema'
    )

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        indexes = [
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    def is_admin(self):
        """Verifica si el usuario es administrador."""
        return self.role == 'ADMIN'

    def is_counselor(self):
        """Verifica si el usuario es orientador."""
        return self.role == 'COUNSELOR'

    def is_tutor(self):
        """Verifica si el usuario es tutor."""
        return self.role == 'TUTOR'

    def is_student(self):
        """Verifica si el usuario es estudiante."""
        return self.role == 'STUDENT'

    def has_admin_access(self):
        """Verifica si el usuario tiene acceso de administrador."""
        return self.role == 'ADMIN'

    def has_counselor_access(self):
        """Verifica si el usuario tiene acceso de orientador o superior."""
        return self.role in ['ADMIN', 'COUNSELOR']

    def has_tutor_access(self):
        """Verifica si el usuario tiene acceso de tutor o superior."""
        return self.role in ['ADMIN', 'COUNSELOR', 'TUTOR']
