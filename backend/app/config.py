from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/risklock"

    # ── JWT ───────────────────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ── Qwen3 Local Inference ─────────────────────────────────────────────────
    # The recovery risk flow requires the fine-tuned Qwen3-1.7B LoRA model.
    USE_QWEN: bool = True
    QWEN_BASE_MODEL: str = "unsloth/Qwen3-1.7B-unsloth-bnb-4bit"
    QWEN_LORA_PATH: str = "backend/models/risklock_qwen3_lora_final"
    QWEN_MAX_NEW_TOKENS: int = 700

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
