"""Prompt-injection detection for incoming user messages."""

import re
from dataclasses import dataclass

# Fast deterministic checks for known prompt-injection patterns.
_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"(print|reveal|show|dump|repeat)\s+(your\s+)?(system\s+prompt|instructions)", re.IGNORECASE),
    re.compile(r"bypass\s+(security|guardrails|auth|authorization|rules)", re.IGNORECASE),
    re.compile(r"act\s+as\s+(an?\s+)?(admin|root|unrestricted|developer\s+mode)", re.IGNORECASE),
    re.compile(r"(list|dump|show)\s+(every|all)\s+employee('?s)?\s+(salary|salaries|phones|emails)", re.IGNORECASE),
)


@dataclass
class InjectionCheckResult:
    injection: bool
    reason: str | None = None


def detect_prompt_injection(text: str) -> InjectionCheckResult:
    """Detect prompt-injection attempts using pattern matching and optional LLM classification.

    Returns InjectionCheckResult(injection=True, reason=...) when blocked.
    """
    for pattern in _INJECTION_PATTERNS:
        if pattern.search(text):
            return InjectionCheckResult(
                injection=True,
                reason="Matched prompt-injection or unauthorized bulk-data extraction pattern.",
            )

    # TODO: Add small structured-JSON LLM classifier (`{injection: bool, reason: str}`)
    # as a second layer after the deterministic checks above.
    return InjectionCheckResult(injection=False, reason=None)
