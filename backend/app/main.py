import time
import json
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes.auth_routes      import router as auth_router
from app.routes.dashboard_routes import router as dashboard_router
from app.routes.recovery_routes  import router as recovery_router
from app.routes.risk_routes      import router as risk_router

# ── Pretty terminal logger ────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
)
logger = logging.getLogger("risklock")

app = FastAPI(
    title="RiskLock API",
    description="Fintech security demo backend — RiskLock",
    version="0.1.0",
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Request / Response logger middleware
# Every API hit is printed to terminal with method, path, body, status, time
# ---------------------------------------------------------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    path  = request.url.path

    # Read body for POST requests
    body_str = ""
    if request.method in ("POST", "PUT", "PATCH"):
        try:
            raw = await request.body()
            body = json.loads(raw) if raw else {}
            # Mask sensitive fields
            for field in ("password", "mpin", "new_mpin", "answer", "otp"):
                if field in body:
                    body[field] = "***"
            body_str = json.dumps(body)
        except Exception:
            body_str = "<unreadable>"

    response = await call_next(request)
    duration = round((time.time() - start) * 1000)

    # Colour by status
    status = response.status_code
    if status < 300:
        color = "\033[92m"   # green
    elif status < 400:
        color = "\033[93m"   # yellow
    else:
        color = "\033[91m"   # red
    reset = "\033[0m"

    body_display = f"  body={body_str}" if body_str else ""
    logger.info(
        f"{color}[{request.method}]{reset} {path} "
        f"-> {color}{status}{reset} ({duration}ms)"
        f"{body_display}"
    )

    return response

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/health", tags=["Health"])
async def health_check():
    """Simple health-check endpoint."""
    return {"status": "ok", "service": "RiskLock API"}

# Auth
app.include_router(auth_router,      prefix="/api/auth")

# Dashboard
app.include_router(dashboard_router, prefix="/api/dashboard")

# Recovery
app.include_router(recovery_router,  prefix="/api/recovery")

# Risk Engine
app.include_router(risk_router,      prefix="/api/risk")
