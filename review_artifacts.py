"""Review metadata, lightweight checks, and export helpers."""

from __future__ import annotations

from datetime import datetime, timezone


def assess_code(code: str, language: str) -> dict[str, object]:
    """Return deterministic review metadata for UI scoring and guardrails."""
    lowered = code.lower()
    findings: list[str] = []
    score = 90

    checks = [
        ("bare exception handling", "except:" in lowered, 18),
        ("hidden input mutation", "[\"total\"]" in lowered or "['total']" in lowered, 16),
        ("unvalidated request body", "req.body" in lowered, 18),
        ("mixed persistence and notification side effects", "db." in lowered and "email." in lowered, 14),
        ("hardcoded business rules", any(token in lowered for token in ["gold", "silver", "surge", "dubai"]), 12),
        ("missing visible type boundary", language in {"Python", "JavaScript"} and "def " in lowered and "->" not in lowered, 8),
    ]

    for label, present, penalty in checks:
        if present:
            findings.append(label)
            score -= penalty

    score = max(20, score)
    correctness_risk = _risk_label(score, high_below=55, medium_below=75)
    maintainability = _score_label(score)
    testability = _score_label(max(20, score - (10 if "side effects" in " ".join(findings) else 0)))

    return {
        "maintainability_score": score,
        "maintainability": maintainability,
        "correctness_risk": correctness_risk,
        "testability": testability,
        "signals": findings or ["focused code path"],
    }


def build_markdown_export(
    code: str,
    language: str,
    intent: str,
    outputs: dict[str, str],
    metadata: dict[str, object],
) -> str:
    """Build a copy-ready review artifact for PR comments or submission docs."""
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    sections = [
        "# WorkOS Pair Engineer Review",
        "",
        f"- Generated at: `{generated_at}`",
        f"- Language: `{language}`",
        f"- Intended behavior: {intent or 'Not provided'}",
        f"- Maintainability score: `{metadata['maintainability_score']}/100`",
        f"- Correctness risk: `{metadata['correctness_risk']}`",
        f"- Testability: `{metadata['testability']}`",
        "",
        "## Input Code",
        f"```{language.lower()}",
        code,
        "```",
        "",
    ]

    labels = {
        "context": "Understand",
        "design": "Design Risks",
        "tests": "Test Plan",
        "refactor": "Refactor",
        "final": "PR Summary",
    }
    for key, title in labels.items():
        if key in outputs:
            sections.extend([f"## {title}", outputs[key], ""])

    return "\n".join(sections).strip() + "\n"


def _risk_label(score: int, high_below: int, medium_below: int) -> str:
    if score < high_below:
        return "High"
    if score < medium_below:
        return "Medium"
    return "Low"


def _score_label(score: int) -> str:
    if score >= 80:
        return "Strong"
    if score >= 60:
        return "Moderate"
    return "Needs attention"

