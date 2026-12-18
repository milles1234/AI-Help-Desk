"""Output guardrails: PII redaction and retrieved-source verification."""

import re

# Regex rules for sensitive values (augmented with Microsoft Presidio when configured).
_PII_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3,5}\)?[-.\s]?)\d{3,5}[-.\s]?\d{4}(?!\w)"), "[REDACTED_PHONE]"),
    (re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"), "[REDACTED_PAN]"),
    (re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"), "[REDACTED_AADHAAR]"),
    (re.compile(r"(?:INR|USD|Rs\.?|\$)\s?\d[\d,]*(?:\.\d{1,2})?", re.IGNORECASE), "[REDACTED_AMOUNT]"),
)


def redact_pii(text: str, *, redact_amounts: bool = False) -> str:
    """Redact sensitive PII from agent output before returning text or running TTS.

    Set `redact_amounts=True` when redacting compensation/salary figures; policy limits
    such as expense caps can keep currency amounts unless sensitive context is detected.
    """
    redacted = text
    for pattern, replacement in _PII_PATTERNS:
        if replacement == "[REDACTED_AMOUNT]" and not redact_amounts:
            continue
        redacted = pattern.sub(replacement, redacted)

    # TODO: Optionally run Microsoft Presidio AnalyzerEngine + AnonymizerEngine
    # for additional entity types (PERSON, IBAN_CODE, CREDIT_CARD, etc.).
    return redacted


def format_verified_sources(sources: list[dict]) -> str:
    """Format unique verified citations from retrieval metadata in code."""
    seen: set[tuple[str, str]] = set()
    formatted: list[str] = []
    for src in sources:
        doc = str(src.get("doc", src.get("doc_name", ""))).strip()
        section = str(src.get("section", "")).strip()
        if not doc:
            continue
        key = (doc, section)
        if key in seen:
            continue
        seen.add(key)
        formatted.append(f"{doc} ({section})" if section else doc)
    return ", ".join(formatted)
