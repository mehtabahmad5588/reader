CREATE TABLE users (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    public_id     BINARY(16)   NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    username      VARCHAR(50)  NOT NULL,
    email         VARCHAR(255) NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name  VARCHAR(100) NOT NULL,
    status        VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE',
    created_at    DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at    DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_users_public_id UNIQUE (public_id),
    CONSTRAINT uq_users_username UNIQUE (username),
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT chk_users_status CHECK (status IN ('ACTIVE', 'SUSPENDED', 'DELETED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE roles (
    id   BIGINT      NOT NULL AUTO_INCREMENT,
    name VARCHAR(32) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_roles_name UNIQUE (name)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

INSERT INTO roles (name) VALUES
    ('STUDENT'), ('PARENT'), ('TEACHER'), ('SCHOOL_ADMIN'), ('SYSTEM_ADMIN');

CREATE TABLE user_roles (
    user_id BIGINT NOT NULL,
    role_id BIGINT NOT NULL,
    PRIMARY KEY (user_id, role_id),
    CONSTRAINT fk_user_roles_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT fk_user_roles_role FOREIGN KEY (role_id) REFERENCES roles (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE student_profiles (
    user_id            BIGINT           NOT NULL,
    grade_level        TINYINT UNSIGNED NOT NULL,
    preferred_language VARCHAR(10)      NOT NULL DEFAULT 'en',
    created_at         DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at         DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (user_id),
    CONSTRAINT fk_student_profiles_user FOREIGN KEY (user_id) REFERENCES users (id),
    CONSTRAINT chk_student_profiles_grade CHECK (grade_level BETWEEN 1 AND 12)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE parent_students (
    id                BIGINT      NOT NULL AUTO_INCREMENT,
    parent_user_id    BIGINT      NOT NULL,
    student_user_id   BIGINT      NOT NULL,
    consent_given_at  DATETIME(6) NULL,
    consent_version   VARCHAR(20) NULL,
    created_at        DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_parent_students UNIQUE (parent_user_id, student_user_id),
    CONSTRAINT fk_parent_students_parent FOREIGN KEY (parent_user_id) REFERENCES users (id),
    CONSTRAINT fk_parent_students_student FOREIGN KEY (student_user_id) REFERENCES users (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_parent_students_student ON parent_students (student_user_id);

CREATE TABLE refresh_tokens (
    id          BIGINT      NOT NULL AUTO_INCREMENT,
    user_id     BIGINT      NOT NULL,
    token_hash  CHAR(64)    NOT NULL,
    expires_at  DATETIME(6) NOT NULL,
    revoked_at  DATETIME(6) NULL,
    created_at  DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_refresh_tokens_hash UNIQUE (token_hash),
    CONSTRAINT fk_refresh_tokens_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_refresh_tokens_user ON refresh_tokens (user_id);

CREATE TABLE schools (
    id         BIGINT       NOT NULL AUTO_INCREMENT,
    public_id  BINARY(16)   NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    name       VARCHAR(200) NOT NULL,
    city       VARCHAR(100) NULL,
    status     VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_schools_public_id UNIQUE (public_id),
    CONSTRAINT chk_schools_status CHECK (status IN ('ACTIVE', 'SUSPENDED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE school_members (
    id          BIGINT      NOT NULL AUTO_INCREMENT,
    school_id   BIGINT      NOT NULL,
    user_id     BIGINT      NOT NULL,
    member_role VARCHAR(20) NOT NULL,
    created_at  DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_school_members UNIQUE (school_id, user_id),
    CONSTRAINT fk_school_members_school FOREIGN KEY (school_id) REFERENCES schools (id),
    CONSTRAINT fk_school_members_user FOREIGN KEY (user_id) REFERENCES users (id),
    CONSTRAINT chk_school_members_role CHECK (member_role IN ('TEACHER', 'SCHOOL_ADMIN'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_school_members_user ON school_members (user_id);

CREATE TABLE classrooms (
    id            BIGINT           NOT NULL AUTO_INCREMENT,
    public_id     BINARY(16)       NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    school_id     BIGINT           NOT NULL,
    name          VARCHAR(100)     NOT NULL,
    grade_level   TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(9)       NOT NULL,
    created_at    DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at    DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_classrooms_public_id UNIQUE (public_id),
    CONSTRAINT uq_classrooms_name UNIQUE (school_id, name, academic_year),
    CONSTRAINT fk_classrooms_school FOREIGN KEY (school_id) REFERENCES schools (id),
    CONSTRAINT chk_classrooms_grade CHECK (grade_level BETWEEN 1 AND 12)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE classroom_teachers (
    classroom_id    BIGINT NOT NULL,
    teacher_user_id BIGINT NOT NULL,
    PRIMARY KEY (classroom_id, teacher_user_id),
    CONSTRAINT fk_classroom_teachers_classroom FOREIGN KEY (classroom_id) REFERENCES classrooms (id) ON DELETE CASCADE,
    CONSTRAINT fk_classroom_teachers_teacher FOREIGN KEY (teacher_user_id) REFERENCES users (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE enrollments (
    id              BIGINT      NOT NULL AUTO_INCREMENT,
    classroom_id    BIGINT      NOT NULL,
    student_user_id BIGINT      NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    enrolled_at     DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_enrollments UNIQUE (classroom_id, student_user_id),
    CONSTRAINT fk_enrollments_classroom FOREIGN KEY (classroom_id) REFERENCES classrooms (id),
    CONSTRAINT fk_enrollments_student FOREIGN KEY (student_user_id) REFERENCES users (id),
    CONSTRAINT chk_enrollments_status CHECK (status IN ('ACTIVE', 'WITHDRAWN'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_enrollments_student ON enrollments (student_user_id);