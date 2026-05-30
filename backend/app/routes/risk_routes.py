"""
risk_routes.py — Risk engine endpoints.

POST /api/risk/prelogin-evaluate — Evaluate device/behavioural signals
                                   and return an AI risk decision.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database                import get_db
from app.schemas.risk_schema     import PreloginRiskRequest, PreloginRiskResponse
from app.schemas.common_schema   import ErrorResponse
from app.services.risk_service   import evaluate_risk

router = APIRouter(tags=["Risk Engine"])


@router.post(
    "/prelogin-evaluate",
    summary   = "Pre-login risk evaluation (Qwen LoRA engine)",
    responses = {
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def prelogin_evaluate(
    payload: PreloginRiskRequest,
    request: Request,
    db:      Session = Depends(get_db),
):
    """
    Evaluates device and behavioural signals to determine the risk level
    of a recovery attempt.

    Returns the full risk decision including opened layers, routes,
    and next step instructions.
    """
    try:
        if not payload.ip_address and request.client:
            payload = payload.model_copy(update={"ip_address": request.client.host})
        result = evaluate_risk(payload, db)
    except ValueError as exc:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail      = str(exc),
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
            detail      = str(exc),
        )
    return result
