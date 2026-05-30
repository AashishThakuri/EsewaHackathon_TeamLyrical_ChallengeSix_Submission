"""
qwen_service.py  —  Qwen3-1.7B + RiskLock LoRA local inference.

Uses standard HuggingFace transformers + peft (no unsloth required).
Works on Windows with NVIDIA GPU via bitsandbytes 4-bit quantization.

Architecture
────────────
• Model loads ONCE on first call (lazy singleton, thread-safe).
• Subsequent calls reuse in-memory objects — no repeated disk I/O.
• On any failure: raises QwenEvaluationError and the API returns an error.

Required by the recovery risk flow.
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from typing import Any

logger = logging.getLogger("risklock.qwen")

# ── Lazy singletons ───────────────────────────────────────────────────────────
model: Any         = None
tokenizer: Any     = None
model_loaded: bool = False

_load_lock  = threading.Lock()
_load_error: str | None = None


class QwenEvaluationError(Exception):
    """Raised when Qwen inference fails."""


# ── System prompt ─────────────────────────────────────────────────────────────
_SYSTEM_PROMPT = """You are RiskLock AI — a pre-login risk evaluation engine for a Nepali digital wallet (eSewa).

Your task: analyse device + behaviour signals for a Forgot-MPIN recovery request and return a strict JSON risk decision.

RULES
1. Return ONLY valid JSON. No markdown, no text outside JSON.
2. Do not hallucinate missing fields.
3. Select exactly ONE decision:
   sms_otp_only | open_layer_1_kyc_question | open_layer_1_and_layer_2 | open_layer_1_layer_2_and_layer_3 | block_otp_only_reset_and_manual_review
4. Explain the score with a concise score_breakdown array. Each item must name
   an input signal such as failed_mpin_attempts, device_id, ip_address,
   location_city, os_version, sim_carrier, or behavior_flags.*. Do not use a
   decision name as a score_breakdown signal.
5. Use recovery_context.current_step and recovery_context.passed_layers to
   understand where the user is in the flow, but still return the overall
   risk decision and required opened_layers for the current live signals.
6. If backend_feature_score.score_floor is present, do not return a risk_score
   below that floor. Include its breakdown in score_breakdown.

LAYER RULES
- sms_otp_only                          → opened_layers = []
- open_layer_1_kyc_question             → opened_layers = ["kyc_question"]
- open_layer_1_and_layer_2              → opened_layers = ["kyc_question","biometric_or_device_credential"]
- open_layer_1_layer_2_and_layer_3      → opened_layers = ["kyc_question","biometric_or_device_credential","strong_identity_verification"]
- block_otp_only_reset_and_manual_review → otp_allowed=false, selected_layer_3_route="manual_review"

SCORE RANGES
- sms_otp_only:                           0-30
- open_layer_1_kyc_question:              31-50
- open_layer_1_and_layer_2:               51-75
- open_layer_1_layer_2_and_layer_3:       76-100
- block_otp_only_reset_and_manual_review: 101-140

layer_3_route options: nagarikta_verification | selfie_liveness_verification | manual_review | none

OUTPUT (return exactly this JSON schema):
{
  "schema_version": "risklock_prelogin_v4_final",
  "task_type": "pre_login_mpin_recovery_risk",
  "risk_score_source": "qwen_lora_from_backend_behavior_signals",
  "behavior_classification": "normal_user",
  "risk_score": 25,
  "risk_level": "low",
  "pre_login_recovery_decision": "sms_otp_only",
  "opened_layers": [],
  "layer_3_required": false,
  "layer_3_options": [],
  "selected_layer_3_route": "none",
  "otp_allowed": true,
  "mpin_reset_allowed": "allow_after_sms_otp_pass",
  "system_action": "send_sms_otp_only",
  "critical_override": false,
  "critical_reason": "none",
  "score_breakdown": [
    {
      "signal": "failed_mpin_attempts",
      "impact": "+0",
      "why": "No failed MPIN attempts were reported."
    }
  ],
  "main_patterns_detected": [],
  "positive_patterns": [],
  "false_positive_guardrails": [],
  "profile_learning_actions": [],
  "should_update_user_baseline": true,
  "baseline_update_reason": "Normal login pattern.",
  "model_confidence": "high",
  "reason": "All signals normal."
}"""


# ── Model loader ──────────────────────────────────────────────────────────────

def load_qwen_model() -> bool:
    """
    Load base model + LoRA adapter into module-level singletons.
    Thread-safe via double-checked locking.
    Returns True on success, False on failure (error cached — no retry).
    """
    global model, tokenizer, model_loaded, _load_error

    if model_loaded:
        return True

    with _load_lock:
        if model_loaded:
            return True
        if _load_error is not None:
            logger.warning("Qwen previously failed to load: %s", _load_error)
            return False

        try:
            from app.config import settings

            lora_path     = settings.QWEN_LORA_PATH
            base_model_id = settings.QWEN_BASE_MODEL

            # Resolve relative path from the backend root
            if not os.path.isabs(lora_path):
                backend_root = os.path.normpath(
                    os.path.join(os.path.dirname(__file__), "..", "..")
                )
                lora_path = os.path.join(backend_root, lora_path)
            lora_path = os.path.normpath(lora_path)

            logger.info("=" * 60)
            logger.info("[START] Loading base model : %s", base_model_id)
            logger.info("[START] Loading LoRA from  : %s", lora_path)
            logger.info("=" * 60)

            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
            from peft import PeftModel

            # ── Tokenizer (from LoRA dir — it ships its own) ──────────────────
            _tok = AutoTokenizer.from_pretrained(
                lora_path,
                trust_remote_code=True,
                local_files_only=True,
            )
            if _tok.pad_token_id is None:
                _tok.pad_token_id = _tok.eos_token_id

            # ── Base model — 4-bit NF4 quant ─────────────────────────────────
            bnb_cfg = BitsAndBytesConfig(
                load_in_4bit              = True,
                bnb_4bit_quant_type       = "nf4",
                bnb_4bit_compute_dtype    = torch.float16,
                bnb_4bit_use_double_quant = True,
            )

            _base = AutoModelForCausalLM.from_pretrained(
                base_model_id,
                quantization_config = bnb_cfg,
                device_map          = "auto",   # uses GPU automatically
                trust_remote_code   = True,
                torch_dtype         = torch.float16,
                local_files_only    = True,
            )

            # ── LoRA adapter ──────────────────────────────────────────────────
            _model = PeftModel.from_pretrained(_base, lora_path)
            _model.eval()

            tokenizer    = _tok
            model        = _model
            model_loaded = True

            logger.info("[OK] Qwen3 + RiskLock LoRA ready  (device: %s)",
                        next(_model.parameters()).device)
            if torch.cuda.is_available():
                used_gb = torch.cuda.memory_allocated() / (1024**3)
                reserved_gb = torch.cuda.memory_reserved() / (1024**3)
                logger.info("[GPU] CUDA memory allocated=%.2fGB reserved=%.2fGB",
                            used_gb, reserved_gb)
            return True

        except Exception as exc:
            _load_error = str(exc)
            logger.error("[ERR] Qwen load failed: %s", exc, exc_info=True)
            return False


# ── Prompt builder ────────────────────────────────────────────────────────────

def build_risklock_messages(signals: dict[str, Any]) -> list[dict]:
    """Convert backend signals dict into Qwen3 chat message list."""
    compact = {
        "task":    "prelogin_risk_evaluation",
        "context": "Forgot-MPIN recovery for eSewa digital wallet Nepal",
        "recovery_context": signals.get("recovery_context", {}),
        "backend_feature_score": signals.get("backend_feature_score", {}),
        "signals": {
            "device_id":            signals.get("device_id",            "unknown"),
            "os_version":           signals.get("os_version",           "unknown"),
            "app_version":          signals.get("app_version",          "1.0.0"),
            "ip_address":           signals.get("ip_address",           "unknown"),
            "location_city":        signals.get("location_city",        "unknown"),
            "location_country":     signals.get("location_country",     "unknown"),
            "sim_carrier":          signals.get("sim_carrier",          "unknown"),
            "failed_mpin_attempts": signals.get("failed_mpin_attempts", 0),
            "behavior_flags":       signals.get("behavior_flags",       {}),
        },
    }
    return [
        {"role": "system", "content": _SYSTEM_PROMPT},
        {"role": "user",   "content": json.dumps(compact, ensure_ascii=False, indent=2)},
    ]


# ── JSON extractor ────────────────────────────────────────────────────────────

def extract_json_from_text(text: str) -> dict[str, Any]:
    """
    Extract first valid JSON object from raw model output.
    1. Strip <think>…</think> blocks.
    2. Find first { and last }.
    3. Parse and return.
    Raises ValueError if no valid JSON found.
    """
    # Remove chain-of-thought blocks (Qwen3 can emit these)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    start = text.find("{")
    end   = text.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError(f"No JSON object in model output:\n{text[:400]}")

    candidate = text[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}\nRaw:\n{candidate[:400]}") from exc


# ── Public inference function ─────────────────────────────────────────────────

def evaluate_with_qwen(signals: dict[str, Any]) -> dict[str, Any]:
    """
    Run Qwen3-1.7B + RiskLock LoRA locally.

    Returns raw dict (pre-validation) matching PreloginRiskResponse schema.
    Raises QwenEvaluationError on any failure.
    """
    if not load_qwen_model():
        raise QwenEvaluationError(f"Model failed to load: {_load_error}")

    try:
        import torch
        from app.config import settings

        messages = build_risklock_messages(signals)

        # apply_chat_template — Qwen3 uses its own chat template
        encoded = tokenizer.apply_chat_template(
            messages,
            tokenize              = True,
            add_generation_prompt = True,
            return_tensors        = "pt",
            return_dict           = True,
        )

        input_ids      = encoded["input_ids"].to(model.device)
        attention_mask = encoded.get("attention_mask")
        if attention_mask is not None:
            attention_mask = attention_mask.to(model.device)

        logger.info("\n%s", "=" * 72)
        logger.info("[QWEN LIVE EVALUATION] Incoming device/behavior signals")
        logger.info(json.dumps(signals, ensure_ascii=False, indent=2, default=str))

        input_len = input_ids.shape[-1]
        logger.info("[RUN] Qwen inference  |  input tokens: %d  |  max_new: %d",
                    input_len, settings.QWEN_MAX_NEW_TOKENS)
        started_at = time.perf_counter()

        gen_kwargs: dict[str, Any] = {
            "max_new_tokens": settings.QWEN_MAX_NEW_TOKENS,
            "do_sample":      False,
            "use_cache":      True,
            "pad_token_id":   tokenizer.eos_token_id,
        }
        if attention_mask is not None:
            gen_kwargs["attention_mask"] = attention_mask

        with torch.no_grad():
            output_ids = model.generate(input_ids, **gen_kwargs)
        elapsed = time.perf_counter() - started_at

        # Decode only the newly generated tokens (skip the prompt)
        new_tokens = output_ids[0][input_len:]
        raw_text   = tokenizer.decode(new_tokens, skip_special_tokens=True)

        logger.info("[DONE] Qwen inference completed in %.2fs", elapsed)
        logger.info("[OUT] Qwen raw output:\n%s", raw_text[:4000])
        if len(raw_text) > 4000:
            logger.info("[OUT] Qwen raw output truncated at 4000 chars for terminal readability")

        result = extract_json_from_text(raw_text)

        logger.info("[OK] Qwen parsed  |  score=%s  |  decision=%s  |  confidence=%s",
                    result.get("risk_score"),
                    result.get("pre_login_recovery_decision"),
                    result.get("model_confidence"))
        logger.info("%s\n", "=" * 72)
        return result

    except QwenEvaluationError:
        raise
    except Exception as exc:
        raise QwenEvaluationError(f"Qwen inference error: {exc}") from exc
