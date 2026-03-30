"""
Script para generar datos de prueba para SAT Tracker.

Ejecutar con:
    docker-compose exec web python generate_test_data.py

O si usas Python directamente:
    python generate_test_data.py
"""

import os
import django
import random
from datetime import datetime, timedelta

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sat_tracker.settings')
django.setup()

from django.contrib.auth import get_user_model
from students.models import Student, SATScore
from tutoring.models import Tutor, TutoringAssignment, TutoringSession

User = get_user_model()

def generate_test_data():
    """Genera datos de prueba completos para el sistema."""
    
    print("🚀 Iniciando generación de datos de prueba...")
    print("-" * 50)
    
    # 1. CREAR USUARIOS TUTORES
    print("\n👨‍🏫 Creando tutores...")
    tutors_data = [
        {
            'username': 'maria_tutor',
            'password': 'tutor123',
            'first_name': 'María',
            'last_name': 'González',
            'email': 'maria.gonzalez@example.com',
            'specialization': 'Matemáticas y Ciencias'
        },
        {
            'username': 'carlos_tutor',
            'password': 'tutor123',
            'first_name': 'Carlos',
            'last_name': 'Rodríguez',
            'email': 'carlos.rodriguez@example.com',
            'specialization': 'Lectura y Escritura'
        },
        {
            'username': 'ana_tutor',
            'password': 'tutor123',
            'first_name': 'Ana',
            'last_name': 'Martínez',
            'email': 'ana.martinez@example.com',
            'specialization': 'Preparación General SAT'
        }
    ]
    
    tutors = []
    for tutor_data in tutors_data:
        # Crear usuario
        user, created = User.objects.get_or_create(
            username=tutor_data['username'],
            defaults={
                'first_name': tutor_data['first_name'],
                'last_name': tutor_data['last_name'],
                'email': tutor_data['email'],
                'role': 'TUTOR',
                'is_active': True
            }
        )
        if created:
            user.set_password(tutor_data['password'])
            user.save()
            print(f"  ✅ Usuario creado: {user.username}")
        else:
            print(f"  ℹ️  Usuario ya existe: {user.username}")
        
        # Crear perfil de tutor
        tutor, created = Tutor.objects.get_or_create(
            user=user,
            defaults={
                'specialization': tutor_data['specialization'],
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ Tutor creado: {tutor.user.get_full_name()}")
        else:
            print(f"  ℹ️  Tutor ya existe: {tutor.user.get_full_name()}")
        
        tutors.append(tutor)
    
    # 2. CREAR ESTUDIANTES
    print("\n👨‍🎓 Creando estudiantes...")
    students_data = [
        {
            'student_id': 'STU001',
            'first_name': 'Juan',
            'last_name': 'Pérez',
            'email': 'juan.perez@student.com',
            'scores': [650, 680, 620]  # Lectura, Escritura, Matemáticas (Total: 1950 - Bajo)
        },
        {
            'student_id': 'STU002',
            'first_name': 'Laura',
            'last_name': 'García',
            'email': 'laura.garcia@student.com',
            'scores': [450, 480, 420]  # Total: 1350 - Medio
        },
        {
            'student_id': 'STU003',
            'first_name': 'Pedro',
            'last_name': 'López',
            'email': 'pedro.lopez@student.com',
            'scores': [320, 340, 310]  # Total: 970 - Alto
        },
        {
            'student_id': 'STU004',
            'first_name': 'Sofia',
            'last_name': 'Ramírez',
            'email': 'sofia.ramirez@student.com',
            'scores': [380, 400, 360]  # Total: 1140 - Medio
        },
        {
            'student_id': 'STU005',
            'first_name': 'Miguel',
            'last_name': 'Torres',
            'email': 'miguel.torres@student.com',
            'scores': [290, 310, 280]  # Total: 880 - Alto
        },
        {
            'student_id': 'STU006',
            'first_name': 'Isabella',
            'last_name': 'Flores',
            'email': 'isabella.flores@student.com',
            'scores': [520, 540, 500]  # Total: 1560 - Bajo
        }
    ]
    
    students = []
    for student_data in students_data:
        # Crear estudiante
        student, created = Student.objects.get_or_create(
            student_id=student_data['student_id'],
            defaults={
                'first_name': student_data['first_name'],
                'last_name': student_data['last_name'],
                'email': student_data['email'],
                'enrollment_date': datetime.now().date() - timedelta(days=random.randint(30, 180)),
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ Estudiante creado: {student.get_full_name()}")
        else:
            print(f"  ℹ️  Estudiante ya existe: {student.get_full_name()}")
        
        # Crear puntaje SAT
        score, created = SATScore.objects.get_or_create(
            student=student,
            exam_date=datetime.now().date() - timedelta(days=random.randint(10, 60)),
            defaults={
                'reading_score': student_data['scores'][0],
                'writing_score': student_data['scores'][1],
                'math_score': student_data['scores'][2]
            }
        )
        if created:
            print(f"    📊 Puntaje SAT: {score.total_score} (Riesgo: {score.get_risk_level_display()})")
        
        students.append((student, score))
    
    # 3. CREAR ASIGNACIONES DE TUTORÍA
    print("\n👥 Creando asignaciones de tutoría...")
    assignments = []
    
    # Asignar tutores solo a estudiantes en riesgo alto y medio
    students_at_risk = [(s, score) for s, score in students if score.risk_level in ['HIGH', 'MEDIUM']]
    
    for i, (student, score) in enumerate(students_at_risk):
        tutor = tutors[i % len(tutors)]  # Distribuir estudiantes entre tutores
        
        assignment, created = TutoringAssignment.objects.get_or_create(
            student=student,
            tutor=tutor,
            defaults={
                'start_date': datetime.now().date() - timedelta(days=random.randint(5, 30)),
                'is_active': True
            }
        )
        if created:
            print(f"  ✅ Asignación: {student.get_full_name()} → {tutor.user.get_full_name()}")
        else:
            print(f"  ℹ️  Asignación ya existe: {student.get_full_name()} → {tutor.user.get_full_name()}")
        
        assignments.append(assignment)
    
    # 4. CREAR SESIONES DE TUTORÍA
    print("\n🗓️  Creando sesiones de tutoría...")
    
    topics = [
        "Álgebra - Ecuaciones lineales",
        "Geometría - Teorema de Pitágoras",
        "Lectura - Comprensión de textos",
        "Escritura - Estructura de ensayos",
        "Matemáticas - Fracciones y decimales",
        "Lectura - Vocabulario avanzado",
        "Escritura - Gramática y puntuación",
        "Matemáticas - Probabilidad y estadística",
        "Lectura - Análisis de argumentos",
        "Escritura - Desarrollo de ideas",
        "Matemáticas - Funciones y gráficas",
        "Preparación general para el examen"
    ]
    
    sessions_created = 0
    for assignment in assignments:
        # Crear 3-5 sesiones por asignación
        num_sessions = random.randint(3, 5)
        
        for i in range(num_sessions):
            days_ago = random.randint(1, 25)
            session_date = datetime.now().date() - timedelta(days=days_ago)
            
            session, created = TutoringSession.objects.get_or_create(
                assignment=assignment,
                session_date=session_date,
                defaults={
                    'duration_minutes': random.choice([45, 60, 90]),
                    'topic': random.choice(topics),
                    'notes': f'Sesión productiva. El estudiante mostró progreso en el tema.'
                }
            )
            if created:
                sessions_created += 1
    
    print(f"  ✅ {sessions_created} sesiones de tutoría creadas")
    
    # 5. RESUMEN
    print("\n" + "=" * 50)
    print("✅ DATOS DE PRUEBA GENERADOS EXITOSAMENTE")
    print("=" * 50)
    print(f"\n📊 Resumen:")
    print(f"  • Tutores: {len(tutors)}")
    print(f"  • Estudiantes: {len(students)}")
    print(f"  • Puntajes SAT: {len(students)}")
    print(f"  • Asignaciones de tutoría: {len(assignments)}")
    print(f"  • Sesiones de tutoría: {sessions_created}")
    
    print(f"\n🔐 Credenciales de acceso:")
    print(f"  Tutores (todos con contraseña 'tutor123'):")
    for tutor_data in tutors_data:
        print(f"    • Usuario: {tutor_data['username']}")
    
    print(f"\n🎯 Próximos pasos:")
    print(f"  1. Ve a: http://localhost:8000/users/login/")
    print(f"  2. Inicia sesión como admin")
    print(f"  3. Ve a Analytics: http://localhost:8000/analytics/")
    print(f"  4. ¡Disfruta de los gráficos con datos reales!")
    print("\n" + "=" * 50)


if __name__ == '__main__':
    try:
        generate_test_data()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
