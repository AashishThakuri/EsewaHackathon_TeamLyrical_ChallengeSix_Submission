<div align="center">

# RiskLock - Adaptive eSewa MPIN Recovery

Built by Team Lyrical for eSewa Hackathon - Challenge Six

<br />

<img alt="Built with Qwen3" src="https://img.shields.io/badge/BUILT%20WITH-QWEN3%20%2B%20LORA-2f9b2f?style=for-the-badge&labelColor=3f3f46" />
<img alt="FastAPI" src="https://img.shields.io/badge/BACKEND-FASTAPI-009688?style=for-the-badge&labelColor=3f3f46" />
<img alt="React Vite" src="https://img.shields.io/badge/FRONTEND-REACT%20%2B%20VITE-61dafb?style=for-the-badge&labelColor=3f3f46" />
<img alt="MySQL" src="https://img.shields.io/badge/DATABASE-MYSQL-4479a1?style=for-the-badge&labelColor=3f3f46" />

</div>

## Overview

RiskLock is an adaptive security layer for an eSewa-style Forgot MPIN recovery flow. It protects account recovery by calculating risk in real time from live device, browser, and behavior signals, then opening only the verification steps that are actually needed.

The frontend stays clean and familiar for the user. It never shows risk scores, Qwen output, model confidence, internal scoring, or suspicious wording. All risk analysis appears in the backend terminal and is stored in the database for audit.

## What The Project Does

- Starts a Forgot MPIN session from the registered mobile number.
- Collects live device/browser signals silently from the frontend.
- Sends those signals to the backend for real-time Qwen risk evaluation.
- Uses Qwen3 1.7B with a RiskLock LoRA adapter for risk scoring.
- Validates model output with backend policy before acting on it.
- Opens recovery layers dynamically based on score and confidence.
- Lets normal, high-confidence users go directly to OTP.
- Adds extra verification only when risk requires it.
- Stores risk signals, decisions, recovery sessions, OTP hashes, layer attempts, and audit logs.
- Prints Qwen reasoning, risk score, score breakdown, and next step in the backend terminal.

## Main User Flow

```text
User enters phone number
        |
        v
Backend creates recovery session
        |
        v
Frontend collects live device/browser signals
        |
        v
Qwen evaluates risk in backend
        |
        v
Backend validates score and decision
        |
        v
Frontend shows only the required step
        |
        v
OTP verification
        |
        v
Set new MPIN
```

## Adaptive Verification Layers

RiskLock does not force every user through every layer. The backend decides the next step in real time.

| Score | Risk level | Decision | User experience |
|---:|---|---|---|
| 0-30 | Low | `sms_otp_only` | Direct OTP |
| 31-50 | Medium | `open_layer_1_kyc_question` | Security question |
| 51-75 | High | `open_layer_1_and_layer_2` | Security question and device lock |
| 76-100 | Critical | `open_layer_1_layer_2_and_layer_3` | Security question, device lock, photo verification |
| 101-140 | Critical | `block_otp_only_reset_and_manual_review` | Manual review |

## Verification Methods

Layer 1:

- Saved security question.
- Answer is checked against a bcrypt hash.

Layer 2:

- Device lock, passkey, Windows Hello, Touch ID, Face ID, fingerprint, or browser credential.
- Uses a backend-signed challenge and WebAuthn browser response.

Layer 3:

- Citizenship photo or live photo.
- Validates file name, size, MIME type, and SHA-256 checksum metadata.

OTP:

- OTP is generated on the backend.
- Raw OTP is never stored.
- OTP hash is stored with bcrypt.
- In this local demo, the OTP code is printed in the backend terminal instead of being sent by a real SMS gateway.

## Architecture

```text
React + Vite frontend
        |
        | REST API
        v
FastAPI backend
        |
        | SQLAlchemy ORM
        v
MySQL database

FastAPI backend
        |
        | local inference
        v
Qwen3 1.7B base model + RiskLock LoRA adapter
```

## Tech Stack

Frontend:

- React 18
- Vite
- React Router DOM
- Tailwind CSS utility classes
- Native fetch API

Backend:

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic v2
- PyMySQL
- bcrypt
- python-jose

AI:

- Qwen3 1.7B
- PEFT LoRA adapter
- Transformers
- Torch
- BitsAndBytes 4-bit quantization

Database:

- MySQL

## Important Folders

```text
backend/
  app/
    main.py
    config.py
    database.py
    models/
    routes/
    schemas/
    services/
    utils/
    sql/
  models/risklock_qwen3_lora_final/
  requirements.txt

frontend/
  src/
    pages/
    api/
    assets/
    icons/
    context/
  package.json
  package-lock.json

docs/
  RISKLOCK_TECHNICAL_DOCUMENTATION.md
```

## Database Tables

The database stores:

- `users`
- `user_profiles`
- `user_devices`
- `login_attempts`
- `mpin_attempts`
- `recovery_sessions`
- `risk_signal_logs`
- `recovery_layer_verifications`
- `otp_codes`
- `kyc_questions`
- `identity_verification_uploads`
- `audit_logs`

Schema and seed files are inside:

```text
backend/app/sql/schema.sql
backend/app/sql/seed.sql
```

Demo user:

| Field | Value |
|---|---|
| Phone | `9800000001` |
| Password | `Demo@1234` |
| MPIN | `112233` |
| KYC answer | `bharatpur` |

## Backend Setup

Create `backend/.env` from `backend/.env.example` or use these keys:

```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/risklock_db
JWT_SECRET_KEY=change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
USE_QWEN=true
QWEN_BASE_MODEL=unsloth/Qwen3-1.7B-unsloth-bnb-4bit
QWEN_LORA_PATH=models/risklock_qwen3_lora_final
QWEN_MAX_NEW_TOKENS=700
```

Install and run:

```powershell
cd backend
python -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
.\.venv312\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

## Key API Endpoints

Authentication:

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/verify-mpin
GET  /api/auth/me
```

Recovery:

```text
POST /api/recovery/start
POST /api/recovery/verify-layer-1
POST /api/recovery/begin-layer-2
POST /api/recovery/verify-layer-2
POST /api/recovery/verify-layer-3
POST /api/recovery/send-otp
POST /api/recovery/verify-otp
POST /api/recovery/set-new-mpin
```

Risk:

```text
POST /api/risk/prelogin-evaluate
```

## Security Notes

- Passwords, MPINs, KYC answers, and OTPs are hashed with bcrypt.
- Recovery session tokens are generated with `secrets.token_urlsafe`.
- JWT access tokens use HS256 through python-jose.
- Device challenges are signed with HMAC SHA-256.
- Identity uploads require SHA-256 checksum metadata.
- Qwen output is validated before the backend acts on it.
- Frontend receives only the next step, never internal score details.
- `.env`, virtual environments, dependencies, logs, and build output are ignored.

## Detailed Documentation

Full architecture and implementation notes are available in:

```text
docs/RISKLOCK_TECHNICAL_DOCUMENTATION.md
```

## Team

Team name: Lyrical

Team members:

- Aashish Bam
- Samman Thapaliya
