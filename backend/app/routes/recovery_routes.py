"""
recovery_routes.py — Recovery flow endpoints.

POST /api/recovery/start           — Begin Forgot-MPIN session
POST /api/recovery/verify-layer-1  — KYC security question
POST /api/recovery/verify-layer-2  — Device biometric / credential
POST /api/recovery/verify-layer-3  — Identity document upload
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database                  import get_db
from app.schemas.recovery_schema   import (
    StartRecoveryRequest, StartRecoveryResponse,
    VerifyLayer1Request, VerifyLayer2Request, VerifyLayer3Request,
    BeginLayer2CredentialRequest, BeginLayer2CredentialResponse,
    VerifyOtpRequest, SendOtpRequest, SetNewMpinRequest,
    GenericRecoveryResponse,
)
from app.schemas.common_schema     import ErrorResponse
from app.services.recovery_service import (
    start_recovery, verify_layer_1, begin_layer_2_credential,
    verify_layer_2, verify_layer_3,
)
from app.services.otp_service import send_otp, verify_otp, set_new_mpin

router = APIRouter(tags=["Recovery"])


# ---------------------------------------------------------------------------
# POST /api/recovery/start
# ---------------------------------------------------------------------------

@router.post(
    "/start",
    response_model = StartRecoveryResponse,
    status_code    = status.HTTP_200_OK,
    summary        = "Start Forgot-MPIN recovery session",
    responses      = {400: {"model": ErrorResponse}},
)
def start_recovery_endpoint(
    payload: StartRecoveryRequest,
    db:      Session = Depends(get_db),
):
    """
    Initiates a 15-minute recovery session.
    Returns `session_token` required for all subsequent steps.
    """
    try:
        result = start_recovery(payload.phone_number, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return StartRecoveryResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/verify-layer-1
# ---------------------------------------------------------------------------

@router.post(
    "/verify-layer-1",
    response_model = GenericRecoveryResponse,
    summary        = "Layer 1 — Verify KYC security question answer",
    responses      = {400: {"model": ErrorResponse}},
)
def verify_layer_1_endpoint(
    payload: VerifyLayer1Request,
    db:      Session = Depends(get_db),
):
    """
    Verifies the user's saved KYC security-question answer (bcrypt-hashed).

    - If **correct**: session advances to Layer 2 or OTP step.
    - If **wrong**: returns `success: false`; session stays at Layer 1.
    """
    try:
        result = verify_layer_1(payload.session_token, payload.answer, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return GenericRecoveryResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/begin-layer-2
# ---------------------------------------------------------------------------

@router.post(
    "/begin-layer-2",
    response_model = BeginLayer2CredentialResponse,
    summary        = "Begin Layer 2 device credential challenge",
    responses      = {400: {"model": ErrorResponse}},
)
def begin_layer_2_endpoint(
    payload: BeginLayer2CredentialRequest,
    db:      Session = Depends(get_db),
):
    """
    Creates a short-lived device credential challenge for Layer 2.
    """
    try:
        result = begin_layer_2_credential(payload.session_token, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return BeginLayer2CredentialResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/verify-layer-2
# ---------------------------------------------------------------------------

@router.post(
    "/verify-layer-2",
    response_model = GenericRecoveryResponse,
    summary        = "Layer 2 — Device biometric / credential check",
    responses      = {400: {"model": ErrorResponse}},
)
def verify_layer_2_endpoint(
    payload: VerifyLayer2Request,
    db:      Session = Depends(get_db),
):
    """
    Verifies a device biometric or PIN credential response.
    """
    try:
        result = verify_layer_2(
            payload.session_token,
            payload.device_credential_passed,
            payload.challenge_token,
            payload.client_data_json,
            payload.credential_id,
            payload.attestation_object,
            db,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return GenericRecoveryResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/verify-layer-3
# ---------------------------------------------------------------------------

@router.post(
    "/verify-layer-3",
    response_model = GenericRecoveryResponse,
    summary        = "Layer 3 — Identity document verification",
    responses      = {400: {"model": ErrorResponse}},
)
def verify_layer_3_endpoint(
    payload: VerifyLayer3Request,
    db:      Session = Depends(get_db),
):
    """
    Handles the Layer 3 identity-document result.

    `route` must match the `selected_layer_3_route` from the risk decision
    (e.g. `nagarikta_verification`, `selfie_liveness_verification`, `manual_review`).

    Identity evidence metadata is verified before the layer is marked passed.
    """
    try:
        result = verify_layer_3(
            payload.session_token,
            payload.route.value,
            payload.status,
            payload.file_name,
            payload.file_size,
            payload.mime_type,
            payload.file_sha256,
            db,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return GenericRecoveryResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/send-otp
# ---------------------------------------------------------------------------

@router.post(
    "/send-otp",
    summary   = "Send OTP to registered phone number",
    responses = {400: {"model": ErrorResponse}},
)
def send_otp_endpoint(
    payload: SendOtpRequest,
    db:      Session = Depends(get_db),
):
    """
    Generate a 6-digit OTP and send it to the user's phone.

    Call this after all required layers have been passed.
    """
    try:
        result = send_otp(payload.session_token, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return result


# ---------------------------------------------------------------------------
# POST /api/recovery/verify-otp
# ---------------------------------------------------------------------------

@router.post(
    "/verify-otp",
    response_model = GenericRecoveryResponse,
    summary        = "Verify the OTP sent to user's phone",
    responses      = {400: {"model": ErrorResponse}},
)
def verify_otp_endpoint(
    payload: VerifyOtpRequest,
    db:      Session = Depends(get_db),
):
    """
    Verify the 6-digit OTP.

    - Correct OTP → advances session to `set_new_mpin` step.
    - Wrong OTP   → returns `success: false`.
    - Expired OTP → raises 400; call `/send-otp` again.
    """
    try:
        result = verify_otp(payload.session_token, payload.otp, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return GenericRecoveryResponse(**result)


# ---------------------------------------------------------------------------
# POST /api/recovery/set-new-mpin
# ---------------------------------------------------------------------------

@router.post(
    "/set-new-mpin",
    response_model = GenericRecoveryResponse,
    summary        = "Set a new MPIN (final recovery step)",
    responses      = {400: {"model": ErrorResponse}},
)
def set_new_mpin_endpoint(
    payload: SetNewMpinRequest,
    db:      Session = Depends(get_db),
):
    """
    Reset the user's MPIN after successful OTP verification.

    - Hashes the new MPIN with bcrypt.
    - Marks recovery session as `completed`.
    - Logs `MPIN_RESET` audit event.

    `new_mpin` must be exactly 4 or 6 digits.
    """
    try:
        result = set_new_mpin(payload.session_token, payload.new_mpin, db)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return GenericRecoveryResponse(**result)
