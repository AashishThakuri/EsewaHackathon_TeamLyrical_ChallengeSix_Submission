from typing import Optional
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Generic error / success wrappers
# ---------------------------------------------------------------------------

class ErrorResponse(BaseModel):
    """Standard error envelope returned on all 4xx / 5xx responses."""
    success: bool = False
    error: str
    detail: Optional[str] = None

    model_config = {"from_attributes": True}


class SuccessResponse(BaseModel):
    """Standard success envelope for simple operations."""
    success: bool = True
    message: str

    model_config = {"from_attributes": True}
