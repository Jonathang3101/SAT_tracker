

-- Crear base de datos
CREATE DATABASE IF NOT EXISTS sat_tracker_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE sat_tracker_db;


CREATE TABLE IF NOT EXISTS `users_user` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `password` VARCHAR(128) NOT NULL,
    `last_login` DATETIME(6) NULL,
    `is_superuser` TINYINT(1) NOT NULL DEFAULT 0,
    `username` VARCHAR(150) NOT NULL UNIQUE,
    `first_name` VARCHAR(150) NOT NULL DEFAULT '',
    `last_name` VARCHAR(150) NOT NULL DEFAULT '',
    `email` VARCHAR(254) NOT NULL DEFAULT '',
    `is_staff` TINYINT(1) NOT NULL DEFAULT 0,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `date_joined` DATETIME(6) NOT NULL,
    `role` VARCHAR(20) NOT NULL COMMENT 'Roles: ADMIN, COUNSELOR, TUTOR, STUDENT',
    INDEX `idx_users_user_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `students_student` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `student_id` VARCHAR(20) NOT NULL UNIQUE COMMENT 'Identificación única del estudiante',
    `first_name` VARCHAR(100) NOT NULL,
    `last_name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(254) NOT NULL UNIQUE,
    `enrollment_date` DATE NOT NULL COMMENT 'Fecha de inscripción',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    INDEX `idx_students_student_student_id` (`student_id`),
    INDEX `idx_students_student_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-
CREATE TABLE IF NOT EXISTS `students_satscore` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `reading_score` INT NOT NULL COMMENT 'Puntaje 200-800',
    `writing_score` INT NOT NULL COMMENT 'Puntaje 200-800',
    `math_score` INT NOT NULL COMMENT 'Puntaje 200-800',
    `total_score` INT NOT NULL COMMENT 'Suma de los tres puntajes (calculado)',
    `risk_level` VARCHAR(10) NOT NULL COMMENT 'Nivel de riesgo: LOW, MEDIUM, HIGH (calculado)',
    `exam_date` DATE NOT NULL,
    `created_at` DATETIME(6) NOT NULL,
    `student_id` BIGINT NOT NULL,
    CONSTRAINT `fk_satscore_student`
        FOREIGN KEY (`student_id`)
        REFERENCES `students_student` (`id`)
        ON DELETE CASCADE,
    INDEX `idx_satscore_student_exam` (`student_id`, `exam_date`),
    INDEX `idx_satscore_risk_level` (`risk_level`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `tutoring_tutor` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `specialization` VARCHAR(100) NOT NULL COMMENT 'Área de especialización',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `user_id` BIGINT NOT NULL UNIQUE,
    CONSTRAINT `fk_tutor_user`
        FOREIGN KEY (`user_id`)
        REFERENCES `users_user` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `tutoring_tutoringassignment` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `start_date` DATE NOT NULL,
    `end_date` DATE NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME(6) NOT NULL,
    `student_id` BIGINT NOT NULL,
    `tutor_id` BIGINT NOT NULL,
    CONSTRAINT `fk_assignment_student`
        FOREIGN KEY (`student_id`)
        REFERENCES `students_student` (`id`)
        ON DELETE CASCADE,
    CONSTRAINT `fk_assignment_tutor`
        FOREIGN KEY (`tutor_id`)
        REFERENCES `tutoring_tutor` (`id`)
        ON DELETE CASCADE,
    -- Evitar asignaciones duplicadas activas
    CONSTRAINT `unique_active_assignment`
        UNIQUE (`student_id`, `tutor_id`),
    INDEX `idx_assignment_student_active` (`student_id`, `is_active`),
    INDEX `idx_assignment_tutor_active` (`tutor_id`, `is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `tutoring_tutoringsession` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `session_date` DATE NOT NULL,
    `duration_minutes` INT NOT NULL COMMENT 'Duración en minutos (> 0)',
    `topic` VARCHAR(200) NOT NULL,
    `notes` LONGTEXT NOT NULL DEFAULT '',
    `created_at` DATETIME(6) NOT NULL,
    `updated_at` DATETIME(6) NOT NULL,
    `assignment_id` BIGINT NOT NULL,
    CONSTRAINT `fk_session_assignment`
        FOREIGN KEY (`assignment_id`)
        REFERENCES `tutoring_tutoringassignment` (`id`)
        ON DELETE CASCADE,
    INDEX `idx_session_assignment_date` (`assignment_id`, `session_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
