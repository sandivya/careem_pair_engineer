"""Lightweight static analysis used before the LLM-style review."""

from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class StaticFinding:
    rule_id: str
    severity: str
    message: str


def analyze_code(code: str, language: str) -> list[StaticFinding]:
    """Run deterministic, local checks that complement the agent review."""
    if language == "Python":
        return _analyze_python(code)
    return _analyze_text(code)


def _analyze_python(code: str) -> list[StaticFinding]:
    findings: list[StaticFinding] = []
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [
            StaticFinding(
                rule_id="python.syntax",
                severity="high",
                message=f"Python parser failed at line {exc.lineno}: {exc.msg}.",
            )
        ]

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                StaticFinding(
                    rule_id="python.bare-except",
                    severity="high",
                    message="Bare except hides operational failures and should be replaced with explicit exception handling.",
                )
            )
        if isinstance(node, ast.FunctionDef):
            if node.returns is None:
                findings.append(
                    StaticFinding(
                        rule_id="python.missing-return-type",
                        severity="medium",
                        message=f"`{node.name}` has no return type annotation.",
                    )
                )
            for arg in node.args.args:
                if arg.annotation is None:
                    findings.append(
                        StaticFinding(
                            rule_id="python.missing-arg-type",
                            severity="low",
                            message=f"`{node.name}` argument `{arg.arg}` has no type annotation.",
                        )
                    )
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if _is_total_mutation(target):
                    findings.append(
                        StaticFinding(
                            rule_id="python.input-mutation",
                            severity="high",
                            message="The function appears to mutate an input object by assigning `total` into a dictionary.",
                        )
                    )
    return _dedupe(findings)


def _analyze_text(code: str) -> list[StaticFinding]:
    lowered = code.lower()
    findings: list[StaticFinding] = []
    checks = [
        (
            "web.unvalidated-body",
            "high",
            "Request body is used directly; add an explicit validation boundary.",
            "req.body" in lowered,
        ),
        (
            "web.status-code",
            "medium",
            "The handler returns HTTP 200 for a failed lookup; use a status code that matches the outcome.",
            "status(200)" in lowered and "ok: false" in lowered,
        ),
        (
            "web.side-effect-coupling",
            "medium",
            "Database and email side effects are coupled in one request path.",
            "db." in lowered and "email." in lowered,
        ),
        (
            "web.timestamp-format",
            "low",
            "Use ISO timestamps instead of locale-dependent string timestamps.",
            "tostring()" in lowered,
        ),
    ]
    for rule_id, severity, message, present in checks:
        if present:
            findings.append(StaticFinding(rule_id, severity, message))
    return findings


def _is_total_mutation(target: ast.expr) -> bool:
    if not isinstance(target, ast.Subscript):
        return False
    key = target.slice
    return isinstance(key, ast.Constant) and key.value == "total"


def _dedupe(findings: list[StaticFinding]) -> list[StaticFinding]:
    seen: set[str] = set()
    unique: list[StaticFinding] = []
    for finding in findings:
        key = f"{finding.rule_id}:{finding.message}"
        if key not in seen:
            unique.append(finding)
            seen.add(key)
    return unique

