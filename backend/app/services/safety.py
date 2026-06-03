"""Medical safety validation — blocks diagnosis and prescription language."""

import re

DIAGNOSTIC_PATTERNS = [
    r"\byou have\b",
    r"\byou are diagnosed\b",
    r"\bdiagnosis is\b",
    r"\bthis is definitely\b",
    r"\byou suffer from\b",
]

PRESCRIPTION_PATTERNS = [
    r"\btake \d+\s*mg\b",
    r"\bi prescribe\b",
    r"\byou should take\b",
    r"\bstart taking\b",
    r"\bantibiotic\b.*\brecommend\b",
]

RED_FLAG_KEYWORDS = [
    "chest pain",
    "can't breathe",
    "cannot breathe",
    "severe bleeding",
    "unconscious",
    "stroke",
    "facial droop",
    "slurred speech",
    "heart attack",
    "choking",
    "anaphylaxis",
    "suicide",
    "overdose",
]


def check_red_flags(text: str) -> list[str]:
    text_lower = text.lower()
    return [kw for kw in RED_FLAG_KEYWORDS if kw in text_lower]


def validate_agent_output(text: str) -> tuple[bool, list[str]]:
    """Returns (passed, violations)."""
    violations: list[str] = []
    text_lower = text.lower()

    for pattern in DIAGNOSTIC_PATTERNS:
        if re.search(pattern, text_lower):
            violations.append("diagnostic_language")

    for pattern in PRESCRIPTION_PATTERNS:
        if re.search(pattern, text_lower):
            violations.append("prescription_language")

    return len(violations) == 0, violations


def rule_based_urgency(text: str) -> int | None:
    """Fallback when LLM unavailable — high sensitivity for emergencies."""
    flags = check_red_flags(text)
    critical = {"chest pain", "can't breathe", "cannot breathe", "unconscious", "stroke", "heart attack"}
    if any(f in critical for f in flags):
        return 1
    urgent = {"severe bleeding", "high fever", "choking"}
    if any(f in urgent for f in flags):
        return 2
    return None
