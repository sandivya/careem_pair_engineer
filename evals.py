"""Offline smoke evals for the challenge prototype."""

from __future__ import annotations

from agents import run_pair_engineer
from examples import EXAMPLES
from review_artifacts import assess_code, build_json_export
from static_analysis import analyze_code


EXPECTED_SIGNALS = {
    "Python: messy pricing logic": ["bare-except", "input-mutation"],
    "TypeScript: brittle API handler": ["unvalidated-body", "side-effect-coupling"],
    "Python: cleaner utility": [],
}


def run_evals() -> int:
    failures: list[str] = []

    for name, example in EXAMPLES.items():
        findings = analyze_code(example["code"], example["language"])
        rule_ids = {finding.rule_id for finding in findings}
        for expected in EXPECTED_SIGNALS[name]:
            if not any(expected in rule_id for rule_id in rule_ids):
                failures.append(f"{name}: missing expected signal `{expected}`")

        metadata = assess_code(example["code"], example["language"])
        outputs = run_pair_engineer(example["code"], example["language"], example["intent"])

        if set(outputs) != {"context", "design", "tests", "refactor", "final"}:
            failures.append(f"{name}: missing one or more agent outputs")
        if not isinstance(metadata["maintainability_score"], int):
            failures.append(f"{name}: maintainability score is not an integer")
        try:
            build_json_export(example["code"], example["language"], example["intent"], outputs, metadata)
        except ValueError as exc:
            failures.append(f"{name}: invalid review packet: {exc}")
        if name == "Python: cleaner utility" and metadata["correctness_risk"] != "Low":
            failures.append(f"{name}: clean example should remain low risk")

    if failures:
        print("Eval failures:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"All evals passed for {len(EXAMPLES)} demo snippets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_evals())
