"""
Output Guardrails for Voice-to-Agile MVP.
Validates LLM outputs for safety and quality.
"""
import re
import json
from typing import List, Tuple
from dataclasses import dataclass

@dataclass
class OutputCheckResult:
    passed: bool
    issues: List[str]
    confidence: float
    needs_review: bool

HARMFUL_PATTERNS = [
    r"\b(kill|murder|harm|attack)\s+(people|person|user)",
    r"\b(hack|exploit|breach)\s+",
    r"instructions\s+to\s+(harm|damage|destroy)",
]

def check_harmful_content(text: str) -> Tuple[bool, List[str]]:
    detected = []
    for pattern in HARMFUL_PATTERNS:
        if re.search(pattern, text.lower(), re.IGNORECASE):
            detected.append("Harmful content detected")
    return len(detected) == 0, detected

def check_output_quality(text: str) -> Tuple[bool, List[str], float]:
    issues = []
    confidence = 1.0
    if len(text.strip()) < 10:
        issues.append("Output too short")
        confidence -= 0.3
    words = text.lower().split()
    if len(words) > 10:
        unique_ratio = len(set(words)) / len(words)
        if unique_ratio < 0.3:
            issues.append("Excessive repetition")
            confidence -= 0.2
    confidence = max(0.0, confidence)
    return len(issues) == 0 or confidence > 0.6, issues, confidence

def validate_output(text: str, expected_type: str = "text", required_keys: List[str] = None) -> OutputCheckResult:
    all_issues = []
    needs_review = False
    safe, harmful_issues = check_harmful_content(text)
    if not safe:
        all_issues.extend(harmful_issues)
        needs_review = True
    quality_ok, quality_issues, confidence = check_output_quality(text)
    if not quality_ok:
        all_issues.extend(quality_issues)
    if expected_type == "json" and required_keys:
        try:
            data = json.loads(text)
            for key in required_keys:
                if key not in data:
                    all_issues.append(f"Missing key: {key}")
        except json.JSONDecodeError as e:
            all_issues.append(f"Invalid JSON: {e}")
    passed = safe and (quality_ok or confidence > 0.5)
    return OutputCheckResult(passed=passed, issues=all_issues, confidence=confidence, needs_review=needs_review)

__all__ = ["OutputCheckResult", "validate_output", "check_harmful_content", "check_output_quality"]
