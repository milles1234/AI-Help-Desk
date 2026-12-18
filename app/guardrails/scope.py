"""Scope enforcement classifier restricting queries to HR and IT helpdesk topics."""

from typing import Literal

ScopeLabel = Literal["HR", "IT", "OTHER"]

_HR_KEYWORDS = {
    "leave", "casual", "sick", "earned", "carry forward", "vacation", "pto", "sabbatical",
    "wfh", "work from home", "remote", "hybrid", "expense", "reimbursement", "travel",
    "receipt", "salary", "payroll", "conduct", "policy", "hr", "manager", "employee",
    "onboarding", "benefit", "stipend", "ticket", "helpdesk",
}

_IT_KEYWORDS = {
    "vpn", "password", "reset", "sso", "mfa", "laptop", "macbook", "thinkpad", "monitor",
    "device", "asset", "hardware", "software", "install", "docker", "license", "wifi",
    "network", "it", "account", "locked", "access", "security", "certificate", "ticket",
}


def classify_scope(text: str) -> ScopeLabel:
    """Classify a user message as HR, IT, or OTHER.

    TODO: Replace/augment keyword heuristic with a fast structured LLM classifier
    returning `HR`, `IT`, or `OTHER` for ambiguous queries.
    """
    lowered = text.lower()
    if any(keyword in lowered for keyword in _HR_KEYWORDS):
        return "HR"
    if any(keyword in lowered for keyword in _IT_KEYWORDS):
        return "IT"
    return "OTHER"
