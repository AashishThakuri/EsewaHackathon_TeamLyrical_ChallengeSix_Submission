"""
auth_service.py — Business logic for registration, login and MPIN verification.

Keeps all DB operations out of the route layer.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.user    import User, UserProfile, UserDevice
from app.models.auth    import LoginAttempt, MpinAttempt, KycQuestion, LoginStatus, AttemptStatus
from app.models.audit   import AuditLog
from app.schemas.auth_schema import RegisterRequest, LoginRequest, UserResponse
from app.utils.security import hash_password, verify_password
from app.utils.token    import create_access_token


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------

def register_user(payload: RegisterRequest, db: Session) -> User:
    """
    Create a new user with profile, device baseline, KYC question and audit log.
    Raises ValueError if phone already registered.
    """
    # 1. Duplicate check
    existing = db.query(User).filter(User.phone_number == payload.phone_number).first()
    if existing:
        raise ValueError("Phone number already registered")

    # 2. Create user
    user = User(
        full_name      = payload.full_name.strip(),
        phone_number   = payload.phone_number.strip(),
        email          = payload.email.strip() if payload.email else None,
        password_hash  = hash_password(payload.password),
        mpin_hash      = hash_password(payload.mpin),
        kyc_status     = "verified",
        account_status = "active",
    )
    db.add(user)
    db.flush()   # get user.id before committing

    # 3. Default profile
    profile = UserProfile(
        user_id                = user.id,
        usual_device_id        = "demo-device-001",
        usual_city             = "Kathmandu",
        usual_country          = "NP",
        usual_isp              = "NTC",
        usual_login_hour_start = 8,
        usual_login_hour_end   = 22,
        usual_sim_carrier      = "NTC",
    )
    db.add(profile)

    # 4. Default trusted device
    device = UserDevice(
        user_id             = user.id,
        device_id           = "demo-device-001",
        device_name         = "Demo Phone",
        device_type         = "mobile",
        os_version          = "Android 13",
        app_version         = "1.0.0",
        is_trusted          = True,
        device_key_status   = "active",
        biometric_available = True,
    )
    db.add(device)

    # 5. Default KYC question
    kyc = KycQuestion(
        user_id     = user.id,
        question    = "What is your birthplace?",
        answer_hash = hash_password("bharatpur"),
        is_active   = True,
    )
    db.add(kyc)

    # 6. Audit log
    audit = AuditLog(
        user_id   = user.id,
        action    = "USER_REGISTERED",
        entity_type = "user",
        entity_id = user.id,
    )
    db.add(audit)

    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

def login_user(payload: LoginRequest, db: Session) -> dict:
    """
    Verify credentials and return JWT + user info.
    Always writes a login_attempt row (success or failed).
    Raises ValueError on bad credentials or locked account.
    """
    user = db.query(User).filter(User.phone_number == payload.phone_number).first()

    # Failed attempt — unknown phone
    if not user:
        attempt = LoginAttempt(
            phone_number = payload.phone_number,
            login_status = LoginStatus.failed,
            failed_reason = "phone_not_found",
        )
        db.add(attempt)
        db.commit()
        raise ValueError("Invalid phone number or password")

    # Failed attempt — wrong password/mpin
    password_valid = verify_password(payload.password, user.password_hash)
    mpin_valid = verify_password(payload.password, user.mpin_hash)

    if not (password_valid or mpin_valid):
        attempt = LoginAttempt(
            user_id      = user.id,
            phone_number = payload.phone_number,
            login_status = LoginStatus.failed,
            failed_reason = "wrong_password_or_mpin",
        )
        db.add(attempt)
        db.commit()
        raise ValueError("Invalid phone number or MPIN/Password")

    # Account locked / suspended
    if user.account_status != "active":
        attempt = LoginAttempt(
            user_id      = user.id,
            phone_number = payload.phone_number,
            login_status = LoginStatus.failed,
            failed_reason = f"account_{user.account_status}",
        )
        db.add(attempt)
        db.commit()
        raise ValueError(f"Account is {user.account_status}. Please contact support.")

    # Success attempt
    attempt = LoginAttempt(
        user_id      = user.id,
        phone_number = payload.phone_number,
        login_status = LoginStatus.success,
    )
    db.add(attempt)

    # Audit
    audit = AuditLog(
        user_id     = user.id,
        action      = "USER_LOGIN",
        entity_type = "user",
        entity_id   = user.id,
    )
    db.add(audit)
    db.commit()

    token = create_access_token({"sub": str(user.id), "phone": user.phone_number})
    return {"access_token": token, "token_type": "bearer", "user": user}


# ---------------------------------------------------------------------------
# Verify MPIN
# ---------------------------------------------------------------------------

def verify_mpin(mpin: str, user: User, db: Session) -> bool:
    """
    Compare submitted MPIN against stored hash.
    Writes mpin_attempt row regardless of outcome.
    """
    is_valid = verify_password(mpin, user.mpin_hash)

    attempt = MpinAttempt(
        user_id        = user.id,
        attempt_status = AttemptStatus.success if is_valid else AttemptStatus.failed,
        failed_count   = 0 if is_valid else 1,
    )
    db.add(attempt)

    if is_valid:
        audit = AuditLog(
            user_id     = user.id,
            action      = "MPIN_VERIFIED",
            entity_type = "user",
            entity_id   = user.id,
        )
        db.add(audit)

    db.commit()
    return is_valid
