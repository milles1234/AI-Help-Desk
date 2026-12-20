"""Scope enforcement classifier restricting queries to HR and IT helpdesk topics."""

import re
from typing import Literal

from app.guardrails.classifier import normalize_user_text, run_llm_guardrail

ScopeLabel = Literal["HR", "IT", "OTHER"]

# Word-boundary regexes prevent substring false positives (e.g., "it" in "favorite", "hr" in "three").
_HR_SCOPE_RE = re.compile(
    r"\b("
    r"leave|leaves|casual|sick|earned|carry\s+forward|vacation|pto|sabbatical|"
    r"wfh|work\s+from\s+home|remote|hybrid|expense|expenses|reimbursement|travel|"
    r"receipt|receipts|salary|salaries|payroll|conduct|policy|policies|hr|"
    r"manager|employee|employees|onboarding|benefit|benefits|stipend|ticket|tickets|helpdesk|"
    r"relocation|resignation|notice\s+period|appraisal|holiday|holidays|attendance"
    r")\b",
    re.IGNORECASE,
)

_IT_SCOPE_RE = re.compile(
    r"\b("
    r"vpn|password|passwords|reset|sso|mfa|laptop|laptops|macbook|thinkpad|monitor|monitors|"
    r"device|devices|asset|assets|hardware|software|install|installation|docker|license|licenses|"
    r"wifi|wi-fi|network|it|account|locked|access|security|certificate|ticket|tickets|"
    r"badge|outlook|slack|zoom|email|keyboard|mouse|charger|headset"
    r")\b",
    re.IGNORECASE,
)


def classify_scope_deterministic(text: str) -> ScopeLabel:
    """Word-boundary heuristic returning HR, IT, or OTHER."""
    normalized = normalize_user_text(text)
    if _HR_SCOPE_RE.search(normalized):
        return "HR"
    if _IT_SCOPE_RE.search(normalized):
        return "IT"
    return "OTHER"


def classify_scope(
    text: str,
    *,
    use_llm: bool = True,
    recent_context: list[str] | None = None,
) -> ScopeLabel:
    """Classify a user message as HR, IT, or OTHER using LLM classifier when enabled."""
    normalized = normalize_user_text(text)
    if use_llm:
        verdict = run_llm_guardrail(normalized, recent_context=recent_context)
        if verdict is not None:
            return verdict.scope
    return classify_scope_deterministic(normalized)
