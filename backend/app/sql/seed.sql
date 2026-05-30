-- =============================================================================
-- RiskLock — Seed Data
-- =============================================================================
-- NOTE: password_hash and mpin_hash below are placeholder strings.
--       In production, generate real bcrypt hashes from the backend before
--       inserting (e.g. passlib.hash.bcrypt.hash("yourpassword")).
--
-- How to generate real hashes (run once in backend venv):
--   python -c "from passlib.hash import bcrypt; print(bcrypt.hash('Demo@1234'))"
--   python -c "from passlib.hash import bcrypt; print(bcrypt.hash('112233'))"
-- =============================================================================

USE risklock_db;

-- -----------------------------------------------------------------------------
-- Demo User
-- -----------------------------------------------------------------------------
INSERT INTO users (
    full_name,
    phone_number,
    email,
    password_hash,
    mpin_hash,
    kyc_status,
    account_status
) VALUES (
    'Aashish Demo',
    '9800000001',
    'aashish@risklock.dev',
    '$2b$12$VY2GU.86PNoJJRXDVi06HemPPI7Rm7zFUJj95I1MchnD7uSdd1uqm',  -- Demo@1234
    '$2b$12$dqtORE9aTHOEp30EgPrVC.U2Rz1ltvr0EcNb9MQwEALIjw5MB2NSO',  -- 112233
    'verified',
    'active'
);

-- -----------------------------------------------------------------------------
-- Demo User Profile (baseline behaviour)
-- -----------------------------------------------------------------------------
INSERT INTO user_profiles (
    user_id,
    usual_device_id,
    usual_city,
    usual_country,
    usual_isp,
    usual_login_hour_start,
    usual_login_hour_end,
    usual_sim_carrier,
    risk_baseline_json
) VALUES (
    1,
    'device-demo-001',
    'Kathmandu',
    'Nepal',
    'Nepal Telecom',
    8,
    22,
    'Nepal Telecom',
    JSON_OBJECT(
        'avg_txn_amount', 500,
        'usual_merchant_categories', JSON_ARRAY('food', 'utilities'),
        'typical_session_duration_minutes', 5
    )
);

-- -----------------------------------------------------------------------------
-- Demo Device
-- -----------------------------------------------------------------------------
INSERT INTO user_devices (
    user_id,
    device_id,
    device_name,
    device_type,
    os_version,
    app_version,
    is_trusted,
    biometric_available
) VALUES (
    1,
    'device-demo-001',
    'Aashish Phone',
    'Android',
    'Android 14',
    '3.2.1',
    TRUE,
    TRUE
);

-- -----------------------------------------------------------------------------
-- Demo KYC Security Question
-- NOTE: answer_hash below is a placeholder — replace with bcrypt hash of answer
-- -----------------------------------------------------------------------------
INSERT INTO kyc_questions (
    user_id,
    question,
    answer_hash,
    is_active
) VALUES (
    1,
    'What city were you born in?',
    '$2b$12$mhqJfswQASeMr13EVskqZeIVbfArYKm.9iOamx42XPrPin89DY9eq', -- bharatpur
    TRUE
);

-- =============================================================================
-- Seed complete ✓
-- Seeded: 1 demo user, 1 profile, 1 device, 1 KYC question
-- Demo KYC answer: bharatpur
-- =============================================================================
