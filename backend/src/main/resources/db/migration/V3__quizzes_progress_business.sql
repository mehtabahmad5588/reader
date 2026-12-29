CREATE TABLE quizzes (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    public_id      BINARY(16)   NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    lesson_id      BIGINT       NOT NULL,
    title          VARCHAR(200) NOT NULL,
    model_provider VARCHAR(50)  NOT NULL,
    model_name     VARCHAR(100) NOT NULL,
    created_by     BIGINT       NULL,
    created_at     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_quizzes_public_id UNIQUE (public_id),
    CONSTRAINT fk_quizzes_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE,
    CONSTRAINT fk_quizzes_user FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_quizzes_lesson ON quizzes (lesson_id);

CREATE TABLE questions (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    quiz_id        BIGINT       NOT NULL,
    sort_order     INT UNSIGNED NOT NULL,
    question_type  VARCHAR(20)  NOT NULL,
    question_text  TEXT         NOT NULL,
    correct_answer TEXT         NULL,
    explanation    TEXT         NULL,
    source_page_id BIGINT       NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_questions_order UNIQUE (quiz_id, sort_order),
    CONSTRAINT fk_questions_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes (id) ON DELETE CASCADE,
    CONSTRAINT fk_questions_page FOREIGN KEY (source_page_id) REFERENCES lesson_pages (id) ON DELETE SET NULL,
    CONSTRAINT chk_questions_type CHECK (question_type IN ('MULTIPLE_CHOICE', 'TRUE_FALSE', 'SHORT_ANSWER'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE question_options (
    id          BIGINT        NOT NULL AUTO_INCREMENT,
    question_id BIGINT        NOT NULL,
    sort_order  INT UNSIGNED  NOT NULL,
    option_text VARCHAR(1000) NOT NULL,
    is_correct  BOOLEAN       NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id),
    CONSTRAINT uq_question_options_order UNIQUE (question_id, sort_order),
    CONSTRAINT fk_question_options_question FOREIGN KEY (question_id) REFERENCES questions (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE quiz_attempts (
    id              BIGINT        NOT NULL AUTO_INCREMENT,
    public_id       BINARY(16)    NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    quiz_id         BIGINT        NOT NULL,
    student_user_id BIGINT        NOT NULL,
    score           DECIMAL(5, 2) NULL,
    status          VARCHAR(20)   NOT NULL DEFAULT 'IN_PROGRESS',
    started_at      DATETIME(6)   NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    completed_at    DATETIME(6)   NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_quiz_attempts_public_id UNIQUE (public_id),
    CONSTRAINT fk_quiz_attempts_quiz FOREIGN KEY (quiz_id) REFERENCES quizzes (id) ON DELETE CASCADE,
    CONSTRAINT fk_quiz_attempts_student FOREIGN KEY (student_user_id) REFERENCES users (id),
    CONSTRAINT chk_quiz_attempts_status CHECK (status IN ('IN_PROGRESS', 'COMPLETED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_quiz_attempts_student ON quiz_attempts (student_user_id, quiz_id);

CREATE TABLE student_answers (
    id                 BIGINT  NOT NULL AUTO_INCREMENT,
    attempt_id         BIGINT  NOT NULL,
    question_id        BIGINT  NOT NULL,
    selected_option_id BIGINT  NULL,
    answer_text        TEXT    NULL,
    is_correct         BOOLEAN NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_student_answers UNIQUE (attempt_id, question_id),
    CONSTRAINT fk_student_answers_attempt FOREIGN KEY (attempt_id) REFERENCES quiz_attempts (id) ON DELETE CASCADE,
    CONSTRAINT fk_student_answers_question FOREIGN KEY (question_id) REFERENCES questions (id) ON DELETE CASCADE,
    CONSTRAINT fk_student_answers_option FOREIGN KEY (selected_option_id) REFERENCES question_options (id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE learning_sessions (
    id              BIGINT      NOT NULL AUTO_INCREMENT,
    student_user_id BIGINT      NOT NULL,
    lesson_id       BIGINT      NOT NULL,
    started_at      DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    ended_at        DATETIME(6) NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_learning_sessions_student FOREIGN KEY (student_user_id) REFERENCES users (id),
    CONSTRAINT fk_learning_sessions_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_learning_sessions_student ON learning_sessions (student_user_id, started_at);

CREATE TABLE learning_progress (
    id               BIGINT      NOT NULL AUTO_INCREMENT,
    student_user_id  BIGINT      NOT NULL,
    lesson_id        BIGINT      NOT NULL,
    status           VARCHAR(20) NOT NULL DEFAULT 'NOT_STARTED',
    last_accessed_at DATETIME(6) NULL,
    completed_at     DATETIME(6) NULL,
    created_at       DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at       DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_learning_progress UNIQUE (student_user_id, lesson_id),
    CONSTRAINT fk_learning_progress_student FOREIGN KEY (student_user_id) REFERENCES users (id),
    CONSTRAINT fk_learning_progress_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE,
    CONSTRAINT chk_learning_progress_status CHECK (status IN ('NOT_STARTED', 'IN_PROGRESS', 'COMPLETED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE subscription_plans (
    id         BIGINT         NOT NULL AUTO_INCREMENT,
    name       VARCHAR(100)   NOT NULL,
    audience   VARCHAR(20)    NOT NULL,
    price      DECIMAL(10, 2) NOT NULL,
    currency   CHAR(3)        NOT NULL DEFAULT 'PKR',
    limits     JSON           NULL,
    active     BOOLEAN        NOT NULL DEFAULT TRUE,
    created_at DATETIME(6)    NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_subscription_plans_name UNIQUE (name),
    CONSTRAINT chk_subscription_plans_audience CHECK (audience IN ('PARENT', 'SCHOOL'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE subscriptions (
    id              BIGINT      NOT NULL AUTO_INCREMENT,
    public_id       BINARY(16)  NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    plan_id         BIGINT      NOT NULL,
    owner_user_id   BIGINT      NULL,
    owner_school_id BIGINT      NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    starts_at       DATETIME(6) NULL,
    expires_at      DATETIME(6) NULL,
    created_at      DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at      DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_subscriptions_public_id UNIQUE (public_id),
    CONSTRAINT fk_subscriptions_plan FOREIGN KEY (plan_id) REFERENCES subscription_plans (id),
    CONSTRAINT fk_subscriptions_user FOREIGN KEY (owner_user_id) REFERENCES users (id),
    CONSTRAINT fk_subscriptions_school FOREIGN KEY (owner_school_id) REFERENCES schools (id),
    CONSTRAINT chk_subscriptions_status CHECK (status IN ('PENDING', 'ACTIVE', 'EXPIRED', 'CANCELLED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE payments (
    id                 BIGINT         NOT NULL AUTO_INCREMENT,
    subscription_id    BIGINT         NOT NULL,
    provider           VARCHAR(50)    NOT NULL,
    provider_reference VARCHAR(100)   NOT NULL,
    amount             DECIMAL(10, 2) NOT NULL,
    currency           CHAR(3)        NOT NULL,
    status             VARCHAR(20)    NOT NULL DEFAULT 'PENDING',
    paid_at            DATETIME(6)    NULL,
    created_at         DATETIME(6)    NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_payments_reference UNIQUE (provider, provider_reference),
    CONSTRAINT fk_payments_subscription FOREIGN KEY (subscription_id) REFERENCES subscriptions (id),
    CONSTRAINT chk_payments_status CHECK (status IN ('PENDING', 'SUCCEEDED', 'FAILED', 'REFUNDED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE audit_logs (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    actor_user_id BIGINT       NULL,
    action        VARCHAR(100) NOT NULL,
    entity_type   VARCHAR(50)  NULL,
    entity_id     VARCHAR(64)  NULL,
    metadata      JSON         NULL,
    ip_address    VARCHAR(45)  NULL,
    created_at    DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT fk_audit_logs_actor FOREIGN KEY (actor_user_id) REFERENCES users (id) ON DELETE SET NULL
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_audit_logs_actor ON audit_logs (actor_user_id, created_at);
CREATE INDEX idx_audit_logs_action ON audit_logs (action, created_at);