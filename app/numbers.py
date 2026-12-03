"""Number grounding: every percentage in an answer must appear in the forecast data or the user's words."""

import re

PCT = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|percent\b)")


def _norm(v: str) -> str:
    return f"{float(v):g}"


def percentages(text: str) -> set[str]:
    return {_norm(m) for m in PCT.findall(text or "")}


def ungrounded(answer: str, sources: list[str]) -> list[str]:
    """Percentages in the answer that appear in none of the sources."""
    allowed: set[str] = set()
    for s in sources:
        allowed |= percentages(s)
    return sorted(percentages(answer) - allowed, key=float)
