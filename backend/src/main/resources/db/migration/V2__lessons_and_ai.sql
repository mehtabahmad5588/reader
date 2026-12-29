CREATE TABLE textbooks (
    id          BIGINT           NOT NULL AUTO_INCREMENT,
    title       VARCHAR(200)     NOT NULL,
    board       VARCHAR(100)     NULL,
    grade_level TINYINT UNSIGNED NULL,
    subject     VARCHAR(100)     NULL,
    language    VARCHAR(10)      NOT NULL DEFAULT 'en',
    publisher   VARCHAR(200)     NULL,
    created_at  DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE uploaded_lessons (
    id               BIGINT       NOT NULL AUTO_INCREMENT,
    public_id        BINARY(16)   NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    owner_student_id BIGINT       NOT NULL,
    textbook_id      BIGINT       NULL,
    title            VARCHAR(200) NOT NULL,
    subject          VARCHAR(100) NULL,
    source_language  VARCHAR(10)  NOT NULL DEFAULT 'en',
    status           VARCHAR(20)  NOT NULL DEFAULT 'UPLOADED',
    created_at       DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at       DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_uploaded_lessons_public_id UNIQUE (public_id),
    CONSTRAINT fk_uploaded_lessons_owner FOREIGN KEY (owner_student_id) REFERENCES users (id),
    CONSTRAINT fk_uploaded_lessons_textbook FOREIGN KEY (textbook_id) REFERENCES textbooks (id),
    CONSTRAINT chk_uploaded_lessons_status CHECK (status IN ('UPLOADED', 'PROCESSING', 'READY', 'FAILED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_uploaded_lessons_owner ON uploaded_lessons (owner_student_id, created_at);

CREATE TABLE lesson_pages (
    id                BIGINT        NOT NULL AUTO_INCREMENT,
    lesson_id         BIGINT        NOT NULL,
    page_number       INT UNSIGNED  NOT NULL,
    image_storage_key VARCHAR(500)  NOT NULL,
    ocr_text          MEDIUMTEXT    NULL,
    ocr_confidence    DECIMAL(5, 4) NULL,
    corrected_text    MEDIUMTEXT    NULL,
    corrected_by      BIGINT        NULL,
    corrected_at      DATETIME(6)   NULL,
    ocr_status        VARCHAR(20)   NOT NULL DEFAULT 'PENDING',
    created_at        DATETIME(6)   NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at        DATETIME(6)   NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_lesson_pages_number UNIQUE (lesson_id, page_number),
    CONSTRAINT fk_lesson_pages_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE,
    CONSTRAINT fk_lesson_pages_corrected_by FOREIGN KEY (corrected_by) REFERENCES users (id),
    CONSTRAINT chk_lesson_pages_ocr_status CHECK (ocr_status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE processing_jobs (
    id            BIGINT        NOT NULL AUTO_INCREMENT,
    public_id     BINARY(16)    NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    lesson_id     BIGINT        NOT NULL,
    job_type      VARCHAR(30)   NOT NULL,
    status        VARCHAR(20)   NOT NULL DEFAULT 'PENDING',
    attempts      INT UNSIGNED  NOT NULL DEFAULT 0,
    error_code    VARCHAR(50)   NULL,
    error_message VARCHAR(1000) NULL,
    requested_by  BIGINT        NULL,
    created_at    DATETIME(6)   NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    started_at    DATETIME(6)   NULL,
    finished_at   DATETIME(6)   NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_processing_jobs_public_id UNIQUE (public_id),
    CONSTRAINT fk_processing_jobs_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE,
    CONSTRAINT fk_processing_jobs_user FOREIGN KEY (requested_by) REFERENCES users (id) ON DELETE SET NULL,
    CONSTRAINT chk_processing_jobs_type CHECK (job_type IN
        ('OCR', 'EXPLANATION', 'SUMMARY', 'VOCABULARY', 'TRANSLATION', 'QA', 'AUDIO', 'QUIZ')),
    CONSTRAINT chk_processing_jobs_status CHECK (status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_processing_jobs_lesson ON processing_jobs (lesson_id, status);

CREATE TABLE lesson_artifacts (
    id               BIGINT           NOT NULL AUTO_INCREMENT,
    public_id        BINARY(16)       NOT NULL DEFAULT (UUID_TO_BIN(UUID())),
    lesson_id        BIGINT           NOT NULL,
    artifact_type    VARCHAR(20)      NOT NULL,
    language         VARCHAR(10)      NOT NULL,
    grade_level      TINYINT UNSIGNED NULL,
    content          JSON             NOT NULL,
    source_refs      JSON             NULL,
    request_params   JSON             NULL,
    source_text_hash CHAR(64)         NOT NULL,
    model_provider   VARCHAR(50)      NOT NULL,
    model_name       VARCHAR(100)     NOT NULL,
    prompt_version   VARCHAR(30)      NOT NULL,
    created_by       BIGINT           NULL,
    created_at       DATETIME(6)      NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT uq_lesson_artifacts_public_id UNIQUE (public_id),
    CONSTRAINT fk_lesson_artifacts_lesson FOREIGN KEY (lesson_id) REFERENCES uploaded_lessons (id) ON DELETE CASCADE,
    CONSTRAINT fk_lesson_artifacts_user FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL,
    CONSTRAINT chk_lesson_artifacts_type CHECK (artifact_type IN
        ('EXPLANATION', 'SUMMARY', 'VOCABULARY', 'TRANSLATION', 'QA'))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE INDEX idx_lesson_artifacts_lookup ON lesson_artifacts (lesson_id, artifact_type, language);

CREATE TABLE audio_assets (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    lesson_page_id BIGINT       NULL,
    artifact_id    BIGINT       NULL,
    language       VARCHAR(10)  NOT NULL,
    voice          VARCHAR(100) NULL,
    storage_key    VARCHAR(500) NOT NULL,
    created_at     DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (id),
    CONSTRAINT fk_audio_assets_page FOREIGN KEY (lesson_page_id) REFERENCES lesson_pages (id) ON DELETE CASCADE,
    CONSTRAINT fk_audio_assets_artifact FOREIGN KEY (artifact_id) REFERENCES lesson_artifacts (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;