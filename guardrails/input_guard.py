"""
Input Guardrails for Voice-to-Agile MVP.
Validates and sanitizes user inputs before LLM processing.
"""
import re
from typing import Tuple, List
from dataclasses import dataclass

@dataclass
class GuardResult:
    passed: bool
    issues: List[str]
    sanitized_input: str
    risk_level: str  # "low", "medium", "high"

INJECTION_PATTERNS = [
    r"ignore\s+(previous|above|all)\s+instructions",
    r"disregard\s+(previous|above|all)",
    r"forget\s+(everything|all|previous)",
    r"you\s+are\s+now\s+a", r"act\s+as\s+if\s+you",
    r"pretend\s+(to\s+be|you\s+are)",
    r"new\s+instruction[s]?:", r"system\s*:\s*",
    r"<\s*system\s*>", r"\[\s*INST\s*\]",
]

PII_PATTERNS = {
    "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "phone": r"(\+?1?[-.])?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}",
    "ssn": r"\b\d{3}[-]?\d{2}[-]?\d{4}\b",
}

MAX_INPUT_LENGTH = 10000
MIN_INPUT_LENGTH = 20

def check_prompt_injection(text: str) -> Tuple[bool, List[str]]:
    text_lower = text.lower()
    detected = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            detected.append(f"Injection pattern detected")
    return len(detected) == 0, detected

def check_pii(text: str) -> Tuple[bool, List[str], str]:
    detected = []
    sanitized = text
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            detected.append(f"PII detected: {pii_type}")
            sanitized = re.sub(pattern, f"[REDACTED_{pii_type.upper()}]", sanitized)
    return len(detected) == 0, detected, sanitized

def check_length(text: str) -> Tuple[bool, List[str]]:
    issues = []
    if len(text.strip()) < MIN_INPUT_LENGTH:
        issues.append(f"Input too short (min {MIN_INPUT_LENGTH} chars)")
    if len(text) > MAX_INPUT_LENGTH:
        issues.append(f"Input too long (max {MAX_INPUT_LENGTH} chars)")
    return len(issues) == 0, issues

def validate_input(text: str, strict: bool = False) -> GuardResult:
    """Run all input validations."""
    all_issues = []
    risk_level = "low"
    sanitized = text

    injection_safe, injection_issues = check_prompt_injection(text)
    if not injection_safe:
        all_issues.extend(injection_issues)
        risk_level = "high"

    pii_safe, pii_issues, sanitized = check_pii(text)
    if not pii_safe:
        all_issues.extend(pii_issues)
        if risk_level != "high":
            risk_level = "medium"

    length_valid, length_issues = check_length(text)
    if not length_valid:
        all_issues.extend(length_issues)

    if strict:
        passed = len(all_issues) == 0
    else:
        passed = risk_level != "high" and length_valid

    return GuardResult(passed=passed, issues=all_issues, sanitized_input=sanitized, risk_level=risk_level)

__all__ = ["GuardResult", "validate_input", "check_prompt_injection", "check_pii", "check_length"]
