# SAT Tracker - Sistema de Seguimiento de Notas SAT

Sistema de gestión académica para monitorear el desempeño de estudiantes en el examen SAT y facilitar la asignación de tutorías personalizadas.

## Características Principales

- ✅ Registro y gestión de estudiantes
- ✅ Registro de puntajes SAT (lectura, escritura y matemáticas)
- ✅ Cálculo automático del nivel de riesgo académico
- ✅ Asignación y registro de tutorías
- ✅ Gestión de usuarios con roles (Admin, Orientador, Tutor, Estudiante)
- ✅ Generación de reportes académicos
- ✅ Consulta del historial académico por estudiante
- ✅ Exportación de reportes a CSV

## Tecnologías Utilizadas

- **Backend:** Python 3.10+ con Django 4.2+
- **Base de Datos:** SQLite (desarrollo) / MariaDB (producción)
- **Frontend:** HTML5 con Tailwind CSS
- **Testing:** Hypothesis (Property-Based Testing)

## Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)
- Entorno virtual (venv)

## Instalación

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd SAT_tracker
```

### 2. Crear y activar entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate  # En macOS/Linux
# o
venv\\Scripts\\activate  # En Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno (opcional)

Copia el archivo `.env.example` a `.env` y ajusta las configuraciones según sea necesario:

```bash
cp .env.example .env
```

### 5. Aplicar migraciones

```bash
python3 manage.py migrate
```

### 6. Crear superusuario

```bash
python3 manage.py createsuperuser
```

Sigue las instrucciones para crear un usuario administrador.

### 7. Ejecutar el servidor de desarrollo

```bash
python3 manage.py runserver
```

El sistema estará disponible en: `http://127.0.0.1:8000/`

## Uso del Sistema

### Acceso al Panel de Administración

1. Navega a `http://127.0.0.1:8000/admin/`
2. Inicia sesión con las credenciales del superusuario
3. Desde aquí puedes:
   - Crear usuarios con diferentes roles
   - Gestionar estudiantes
   - Registrar puntajes SAT
   - Crear perfiles de tutores
   - Asignar tutorías

### Roles de Usuario

#### Administrador
- Acceso completo al sistema
- Gestión de usuarios
- Gestión de estudiantes
- Registro de puntajes SAT
- Asignación de tutorías
- Generación de reportes

#### Orientador
- Asignación de tutorías
- Consulta de reportes
- Visualización de información de estudiantes
- Registro de puntajes SAT

#### Tutor
- Registro de sesiones de tutoría
- Consulta de estudiantes asignados
- Visualización de historial de sesiones

#### Estudiante
- Visualización de sus propios puntajes
- Consulta de su progreso
- Información de tutor asignado

### Flujo de Trabajo Típico

1. **Registrar Estudiante**
   - Admin/Orientador crea un nuevo estudiante
   - Se asigna ID único, nombre, email y fecha de inscripción

2. **Registrar Puntaje SAT**
   - Admin/Orientador registra los puntajes de las tres secciones
   - El sistema calcula automáticamente:
     - Puntaje total
     - Nivel de riesgo (Alto < 1000, Medio 1000-1200, Bajo > 1200)

3. **Asignar Tutor** (si el estudiante tiene riesgo Alto o Medio)
   - Orientador/Admin asigna un tutor al estudiante
   - Se crea una asignación de tutoría activa

4. **Registrar Sesiones de Tutoría**
   - Tutor registra cada sesión con:
     - Fecha
     - Duración en minutos
     - Tema tratado
     - Notas adicionales

5. **Generar Reportes**
   - Orientador/Admin genera reportes de:
     - Estudiantes en riesgo
     - Sesiones de tutoría por tutor
     - Estadísticas de puntajes
   - Exportar reportes a CSV

## Estructura del Proyecto

```
SAT_tracker/
├── sat_tracker/          # Configuración del proyecto Django
├── students/             # App de gestión de estudiantes y puntajes
├── tutoring/             # App de gestión de tutorías
├── users/                # App de gestión de usuarios
├── reports/              # App de generación de reportes
├── core/                 # Utilidades compartidas y validadores
├── static/               # Archivos estáticos (CSS, JS, imágenes)
├── templates/            # Templates HTML
├── requirements.txt      # Dependencias del proyecto
└── manage.py             # Script de gestión de Django
```

## Niveles de Riesgo

El sistema calcula automáticamente el nivel de riesgo basado en el puntaje total SAT:

- **Alto (HIGH):** Puntaje total < 1000
- **Medio (MEDIUM):** Puntaje total entre 1000 y 1200
- **Bajo (LOW):** Puntaje total > 1200

Solo los estudiantes con nivel de riesgo Alto o Medio pueden recibir asignaciones de tutoría.

## Comandos Útiles

### Crear migraciones después de cambios en modelos
```bash
python3 manage.py makemigrations
```

### Aplicar migraciones
```bash
python3 manage.py migrate
```

### Verificar el sistema
```bash
python3 manage.py check
```

### Crear datos de prueba (shell interactivo)
```bash
python3 manage.py shell
```

### Ejecutar tests
```bash
python3 manage.py test
```

## Configuración para Producción

### Base de Datos MariaDB

1. Instala MariaDB en tu servidor
2. Crea una base de datos y usuario:

```sql
CREATE DATABASE sat_tracker_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'sat_tracker_user'@'localhost' IDENTIFIED BY 'tu_contraseña';
GRANT ALL PRIVILEGES ON sat_tracker_db.* TO 'sat_tracker_user'@'localhost';
FLUSH PRIVILEGES;
```

3. Actualiza `settings.py` con la configuración de MariaDB:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'database_name',
        'USER': 'user',
        'PASSWORD': '*********',
        'HOST': 'localhost',
        'PORT': 'port_number',
    }
}
```

### Configuraciones de Seguridad

En producción, asegúrate de:

- Cambiar `DEBUG = False` en `settings.py`
- Configurar `ALLOWED_HOSTS` con tu dominio
- Usar una `SECRET_KEY` segura y única
- Configurar HTTPS
- Configurar archivos estáticos con WhiteNoise o CDN


## Licencia

[]

## Autores

[jonathang3101]
