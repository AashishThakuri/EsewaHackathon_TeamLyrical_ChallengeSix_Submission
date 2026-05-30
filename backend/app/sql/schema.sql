-- =============================================================================
-- RiskLock — Database Schema
-- =============================================================================
-- Engine  : InnoDB
-- Charset : utf8mb4 / utf8mb4_unicode_ci
-- =============================================================================

CREATE DATABASE IF NOT EXISTS risklock_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE risklock_db;

-- -----------------------------------------------------------------------------
-- 1. users
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id             BIGINT          NOT NULL AUTO_INCREMENT,
    full_name      VARCHAR(120)    NOT NULL,
    phone_number   VARCHAR(20)     NOT NULL,
    email          VARCHAR(120)    NULL,
    password_hash  VARCHAR(255)    NOT NULL,
    mpin_hash      VARCHAR(255)    NOT NULL,
    kyc_status     ENUM('pending','verified','rejected')    NOT NULL DEFAULT 'verified',
    account_status ENUM('active','locked','suspended')     NOT NULL DEFAULT 'active',
    created_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    UNIQUE KEY uq_users_phone (phone_number),
    KEY idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 2. user_profiles
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_profiles (
    id                        BIGINT       NOT NULL AUTO_INCREMENT,
    user_id                   BIGINT       NOT NULL,
    usual_device_id           VARCHAR(120) NULL,
    usual_city                VARCHAR(80)  NULL,
    usual_country             VARCHAR(80)  NULL,
    usual_isp                 VARCHAR(120) NULL,
    usual_login_hour_start    INT          NULL,
    usual_login_hour_end      INT          NULL,
    usual_sim_carrier         VARCHAR(80)  NULL,
    risk_baseline_json        JSON         NULL,
    created_at                TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at                TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_user_profiles_user_id (user_id),
    CONSTRAINT fk_user_profiles_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 3. user_devices
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_devices (
    id                   BIGINT       NOT NULL AUTO_INCREMENT,
    user_id              BIGINT       NOT NULL,
    device_id            VARCHAR(120) NULL,
    device_name          VARCHAR(120) NULL,
    device_type          VARCHAR(80)  NULL,
    os_version           VARCHAR(80)  NULL,
    app_version          VARCHAR(80)  NULL,
    is_trusted           BOOLEAN      NOT NULL DEFAULT FALSE,
    device_key_status    VARCHAR(80)  NULL,
    biometric_available  BOOLEAN      NOT NULL DEFAULT FALSE,
    last_used_at         TIMESTAMP    NULL,
    created_at           TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_user_devices_user_id (user_id),
    KEY idx_user_devices_device_id (device_id),
    CONSTRAINT fk_user_devices_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 4. login_attempts
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS login_attempts (
    id                BIGINT       NOT NULL AUTO_INCREMENT,
    user_id           BIGINT       NULL,
    phone_number      VARCHAR(20)  NULL,
    device_id         VARCHAR(120) NULL,
    ip_address        VARCHAR(80)  NULL,
    location_city     VARCHAR(80)  NULL,
    location_country  VARCHAR(80)  NULL,
    login_status      ENUM('success','failed') NOT NULL,
    failed_reason     VARCHAR(255) NULL,
    created_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_login_attempts_user_id (user_id),
    KEY idx_login_attempts_phone (phone_number),
    CONSTRAINT fk_login_attempts_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 5. mpin_attempts
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mpin_attempts (
    id              BIGINT       NOT NULL AUTO_INCREMENT,
    user_id         BIGINT       NOT NULL,
    attempt_status  ENUM('success','failed') NOT NULL,
    device_id       VARCHAR(120) NULL,
    failed_count    INT          NOT NULL DEFAULT 0,
    created_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_mpin_attempts_user_id (user_id),
    CONSTRAINT fk_mpin_attempts_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 6. recovery_sessions
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recovery_sessions (
    id                       BIGINT       NOT NULL AUTO_INCREMENT,
    user_id                  BIGINT       NOT NULL,
    session_token            VARCHAR(255) NOT NULL,
    phone_number             VARCHAR(20)  NULL,
    status                   ENUM(
                               'started',
                               'risk_evaluated',
                               'layer_1_passed',
                               'layer_2_passed',
                               'layer_3_passed',
                               'otp_verified',
                               'completed',
                               'blocked',
                               'expired'
                             ) NOT NULL DEFAULT 'started',
    risk_score               INT          NULL,
    risk_level               VARCHAR(50)  NULL,
    recovery_decision        VARCHAR(100) NULL,
    selected_layer_3_route   VARCHAR(100) NOT NULL DEFAULT 'none',
    current_step             VARCHAR(100) NOT NULL DEFAULT 'risk_evaluation',
    created_at               TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at               TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    expires_at               TIMESTAMP    NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_recovery_sessions_token (session_token),
    KEY idx_recovery_sessions_user_id (user_id),
    KEY idx_recovery_sessions_phone (phone_number),
    CONSTRAINT fk_recovery_sessions_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 7. risk_signal_logs
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS risk_signal_logs (
    id                    BIGINT       NOT NULL AUTO_INCREMENT,
    recovery_session_id   BIGINT       NOT NULL,
    user_id               BIGINT       NOT NULL,
    signals_json          JSON         NULL,
    model_response_json   JSON         NULL,
    risk_score            INT          NULL,
    decision              VARCHAR(100) NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_risk_signal_logs_session_id (recovery_session_id),
    KEY idx_risk_signal_logs_user_id (user_id),
    CONSTRAINT fk_risk_signal_logs_session
        FOREIGN KEY (recovery_session_id) REFERENCES recovery_sessions (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_risk_signal_logs_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 8. recovery_layer_verifications
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recovery_layer_verifications (
    id                    BIGINT       NOT NULL AUTO_INCREMENT,
    recovery_session_id   BIGINT       NOT NULL,
    layer_name            VARCHAR(100) NULL,
    verification_type     VARCHAR(100) NULL,
    status                ENUM('pending','passed','failed') NOT NULL DEFAULT 'pending',
    attempt_count         INT          NOT NULL DEFAULT 0,
    metadata_json         JSON         NULL,
    verified_at           TIMESTAMP    NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_recovery_layer_ver_session_id (recovery_session_id),
    CONSTRAINT fk_recovery_layer_ver_session
        FOREIGN KEY (recovery_session_id) REFERENCES recovery_sessions (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 9. otp_codes
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS otp_codes (
    id                    BIGINT       NOT NULL AUTO_INCREMENT,
    user_id               BIGINT       NOT NULL,
    recovery_session_id   BIGINT       NULL,
    phone_number          VARCHAR(20)  NULL,
    otp_hash              VARCHAR(255) NULL,
    purpose               VARCHAR(80)  NULL,
    is_used               BOOLEAN      NOT NULL DEFAULT FALSE,
    expires_at            TIMESTAMP    NOT NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_otp_codes_user_id (user_id),
    KEY idx_otp_codes_session_id (recovery_session_id),
    KEY idx_otp_codes_phone (phone_number),
    CONSTRAINT fk_otp_codes_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_otp_codes_session
        FOREIGN KEY (recovery_session_id) REFERENCES recovery_sessions (id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 10. kyc_questions
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS kyc_questions (
    id           BIGINT       NOT NULL AUTO_INCREMENT,
    user_id      BIGINT       NOT NULL,
    question     TEXT         NOT NULL,
    answer_hash  VARCHAR(255) NOT NULL,
    is_active    BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_kyc_questions_user_id (user_id),
    CONSTRAINT fk_kyc_questions_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 11. identity_verification_uploads
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS identity_verification_uploads (
    id                    BIGINT       NOT NULL AUTO_INCREMENT,
    recovery_session_id   BIGINT       NOT NULL,
    user_id               BIGINT       NOT NULL,
    verification_type     ENUM('nagarikta_verification','selfie_liveness_verification') NOT NULL,
    file_path             VARCHAR(255) NULL,
    status                ENUM('pending','passed','failed') NOT NULL DEFAULT 'pending',
    metadata_json         JSON         NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_identity_uploads_session_id (recovery_session_id),
    KEY idx_identity_uploads_user_id (user_id),
    CONSTRAINT fk_identity_uploads_session
        FOREIGN KEY (recovery_session_id) REFERENCES recovery_sessions (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_identity_uploads_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- -----------------------------------------------------------------------------
-- 12. audit_logs
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_logs (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    user_id        BIGINT       NULL,
    action         VARCHAR(120) NULL,
    entity_type    VARCHAR(120) NULL,
    entity_id      BIGINT       NULL,
    metadata_json  JSON         NULL,
    ip_address     VARCHAR(80)  NULL,
    created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_audit_logs_user_id (user_id),
    KEY idx_audit_logs_entity (entity_type, entity_id),
    CONSTRAINT fk_audit_logs_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- =============================================================================
-- Schema complete ✓
-- Tables : users, user_profiles, user_devices, login_attempts, mpin_attempts,
--          recovery_sessions, risk_signal_logs, recovery_layer_verifications,
--          otp_codes, kyc_questions, identity_verification_uploads, audit_logs
-- =============================================================================
