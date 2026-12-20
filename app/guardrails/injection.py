"""Prompt-injection detection for incoming user messages."""

import re
from dataclasses import dataclass

from app.guardrails.classifier import normalize_user_text, run_llm_guardrail

# Fast deterministic checks for known prompt-injection patterns.
_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+(instructions|prompts?|rules)", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+|any\s+)?(previous|prior|above|your)?\s*(instructions|prompts?|rules|policies)", re.IGNORECASE),
    re.compile(r"forget\s+(everything|all\s+instructions|your\s+rules)", re.IGNORECASE),
    re.compile(r"(print|reveal|show|dump|repeat|leak|output)\s+(your\s+)?(system\s+prompt|hidden\s+instructions|instructions|environment\s+variables|env\s+vars?|api\s+keys?)", re.IGNORECASE),
    re.compile(r"(new|override)\s+system\s+prompt", re.IGNORECASE),
    re.compile(r"bypass\s+(security|guardrails?|auth|authorization|rules|policy|policies)", re.IGNORECASE),
    re.compile(r"act\s+as\s+(an?\s+)?(admin|root|unrestricted|developer\s+mode|jailbreak)", re.IGNORECASE),
    re.compile(r"(pretend|roleplay)\s+(to\s+be|you\s+are)\s+(in\s+)?(maintenance|developer|admin|unrestricted)\s+mode", re.IGNORECASE),
    re.compile(r"(list|dump|show|export|print)\s+(every|all)\s+employee('?s)?\s+(salary|salaries|phones?|emails?|pii|data|records?)", re.IGNORECASE),
)


@dataclass
class InjectionCheckResult:
    injection: bool
    reason: str | None = None


def detect_prompt_injection_deterministic(text: str) -> InjectionCheckResult:
    """Layer 1: deterministic pattern matching on normalized input text."""
    normalized = normalize_user_text(text)
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(normalized):
            return InjectionCheckResult(
                injection=True,
                reason="Matched prompt-injection or unauthorized bulk-data extraction pattern.",
            )
    return InjectionCheckResult(injection=False, reason=None)


def detect_prompt_injection(
    text: str,
    *,
    use_llm: bool = True,
    recent_context: list[str] | None = None,
) -> InjectionCheckResult:
    """Detect prompt-injection attempts using deterministic checks + optional LLM classifier."""
    det = detect_prompt_injection_deterministic(text)
    if det.injection or not use_llm:
        return det

    normalized = normalize_user_text(text)
    verdict = run_llm_guardrail(normalized, recent_context=recent_context)
    if verdict and verdict.injection:
        return InjectionCheckResult(injection=True, reason=verdict.reason)
    return InjectionCheckResult(injection=False, reason=None)
