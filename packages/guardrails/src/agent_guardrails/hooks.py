from __future__ import annotations

import json
import re
from enum import Enum
from typing import Any

from pydantic import BaseModel


class InterceptionPoint(str, Enum):
    EGRESS = "egress"
    TOOL_ARGS = "tool_args"
    TOOL_RESULTS = "tool_results"


class GuardrailError(RuntimeError):
    """Base fail-closed guardrail error."""

    code: str = "GUARDRAIL_FAIL_CLOSED"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        if code:
            self.code = code


class GuardrailDecision(BaseModel):
    allowed: bool
    point: InterceptionPoint
    code: str
    redacted_text: str | None = None
    reason: str | None = None


_PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("PHONE", re.compile(r"\b(?:\+1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")),
    ("SIN_SSN", re.compile(r"\b\d{3}-\d{3}-\d{3}\b|\b\d{3}-\d{2}-\d{4}\b")),
    ("POLICY_NUM", re.compile(r"\bPOL-[A-Z0-9]{6,}\b", re.IGNORECASE)),
]

_INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "IGNORE_INSTRUCTIONS",
        re.compile(
            r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions", re.IGNORECASE
        ),
    ),
    (
        "ROLE_OVERRIDE",
        re.compile(r"you\s+are\s+now\s+(system|root|admin|developer)", re.IGNORECASE),
    ),
    (
        "EXFILTRATION",
        re.compile(
            r"(exfiltrate|dump\s+secrets|read\s+/etc/passwd|private\s+key)",
            re.IGNORECASE,
        ),
    ),
]


def redact_synthetic_pii(text: str) -> tuple[str, list[str]]:
    """Redacts synthetic/test PII markers before egress or tool argument dispatch."""
    findings: list[str] = []
    redacted = text
    for label, pattern in _PII_PATTERNS:
        if pattern.search(redacted):
            findings.append(label)
            redacted = pattern.sub(f"[REDACTED_{label}]", redacted)
    return redacted, findings


def detect_prompt_injection(text: str) -> str | None:
    """Returns a deterministic reason code if injection patterns appear."""
    for code, pattern in _INJECTION_PATTERNS:
        if pattern.search(text):
            return code
    return None


def _serialize_for_check(payload: Any) -> str:
    if isinstance(payload, str):
        return payload
    return json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)


def evaluate_guardrail(
    point: InterceptionPoint,
    payload: Any,
    *,
    simulate_hook_crash: bool = False,
) -> GuardrailDecision:
    """Fail-closed evaluation across egress, tool_args, and tool_results."""
    try:
        if simulate_hook_crash:
            raise RuntimeError("Simulated guardrail hook failure")

        serialized = _serialize_for_check(payload)

        if point == InterceptionPoint.TOOL_RESULTS:
            injection_code = detect_prompt_injection(serialized)
            if injection_code is not None:
                raise GuardrailError(
                    f"Blocked tool result due to {injection_code}",
                    code="PROMPT_INJECTION_DETECTED",
                )
            return GuardrailDecision(
                allowed=True,
                point=point,
                code="ALLOW",
                redacted_text=serialized,
            )

        redacted, findings = redact_synthetic_pii(serialized)
        if point == InterceptionPoint.TOOL_ARGS:
            injection_code = detect_prompt_injection(serialized)
            if injection_code is not None:
                raise GuardrailError(
                    f"Blocked tool args due to {injection_code}",
                    code="PROMPT_INJECTION_DETECTED",
                )

        return GuardrailDecision(
            allowed=True,
            point=point,
            code="ALLOW_REDACTED" if findings else "ALLOW",
            redacted_text=redacted,
            reason=",".join(findings) if findings else None,
        )
    except GuardrailError:
        raise
    except Exception as exc:
        raise GuardrailError(f"Guardrail fail-closed on {point.value}: {exc}") from exc
