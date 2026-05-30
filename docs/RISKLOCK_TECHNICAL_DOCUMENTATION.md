# RiskLock Technical Documentation

## Summary

RiskLock is an adaptive Forgot MPIN recovery system for an eSewa-style wallet. It uses live browser/device behavior and a local Qwen3 LoRA model to decide how much verification is needed before allowing MPIN reset.

The frontend stays user-friendly and never displays internal risk score, Qwen reasoning, or suspicious wording. The backend terminal and database keep the detailed risk evidence.

## Architecture

```text
React + Vite frontend
        |
        v
FastAPI backend
        |
        v
MySQL database

FastAPI backend
        |
        v
Qwen3 1.7B + RiskLock LoRA
```

## Main Backend Modules

- `app/main.py`: FastAPI app, CORS, request logger, router setup.
- `app/config.py`: Loads database, JWT, and Qwen settings from `.env`.
- `app/database.py`: SQLAlchemy engine and request session.
- `app/services/qwen_service.py`: Loads Qwen model, builds prompt, runs inference, extracts JSON.
- `app/services/risk_service.py`: Adds database context, computes backend score floor, validates Qwen, selects next step.
- `app/services/recovery_service.py`: Handles security question, device challenge, and identity verification.
- `app/services/otp_service.py`: Generates OTP, hashes it, stores it, verifies it, and logs local delivery.
- `app/utils/security.py`: bcrypt hashing and verification.
- `app/utils/token.py`: JWT creation and validation.
- `app/utils/validators.py`: Allowed risk decisions, score ranges, and output validation.

## Frontend Flow

The main recovery page is `frontend/src/pages/ForgotMpin.jsx`.

States:

- Phone entry
- Background risk evaluation
- Security question
- Device lock/passkey
- Citizenship or live photo
- OTP verification
- New MPIN
- Success or manual review

## Risk Score Ranges

| Score | Level | Decision | Required user step |
|---:|---|---|---|
| 0-30 | Low | `sms_otp_only` | OTP only |
| 31-50 | Medium | `open_layer_1_kyc_question` | Security question |
| 51-75 | High | `open_layer_1_and_layer_2` | Security question and device lock |
| 76-100 | Critical | `open_layer_1_layer_2_and_layer_3` | Security question, device lock, identity photo |
| 101-140 | Critical | `block_otp_only_reset_and_manual_review` | Manual review |

## Database Storage

Important tables:

- `users`: account data, password hash, MPIN hash.
- `user_profiles`: trusted baseline, city, device, login hours, SIM carrier.
- `user_devices`: trusted device information.
- `login_attempts`: login success/failure history.
- `mpin_attempts`: MPIN success/failure history.
- `recovery_sessions`: active Forgot MPIN session, score, decision, current step.
- `risk_signal_logs`: live signals and Qwen/backend response logs.
- `recovery_layer_verifications`: passed/failed security question, device, identity steps.
- `otp_codes`: bcrypt OTP hash, expiry, used flag.
- `kyc_questions`: question and bcrypt answer hash.
- `identity_verification_uploads`: identity route and image metadata.
- `audit_logs`: important business/security events.

## Security

- Password, MPIN, OTP, and KYC answers are hashed with bcrypt.
- Recovery sessions use `secrets.token_urlsafe`.
- Login JWTs use HS256 through python-jose.
- Device challenge tokens use HMAC SHA-256.
- Identity photo metadata includes SHA-256 checksum.
- Qwen output is validated before the backend acts on it.
- The frontend only receives sanitized next-step data.

## OTP Behavior

The demo does not send real SMS. OTP is generated and hashed in the database. The raw OTP appears only in the backend terminal:

```text
[OTP DELIVERY] phone=<phone> code=<otp> expires_in=600s
```

## Team

Team name: Lyrical

Members:

- Aashish Bam
- Samman Thapaliya
