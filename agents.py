"""Sequential agent prompts and orchestration."""

from __future__ import annotations

from dataclasses import dataclass

from llm import AgentName, call_llm


@dataclass(frozen=True)
class AgentStep:
    key: AgentName
    title: str
    prompt: str


AGENT_STEPS = [
    AgentStep(
        key="context",
        title="Context Agent",
        prompt="""Read the code and intended behavior.
Summarize what the code appears to do, the assumptions you are making, and the most important missing context.
Keep the response concise and grounded in the code.""",
    ),
    AgentStep(
        key="design",
        title="Design Review Agent",
        prompt="""Review the code for design and maintainability flaws.
Prioritize structure, boundaries, hidden side effects, coupling, naming, error handling, and readability.
Separate meaningful design risks from style-only comments.""",
    ),
    AgentStep(
        key="tests",
        title="Test Strategist Agent",
        prompt="""Propose high-value tests.
Include happy path, edge cases, invalid input, regression risks, and error handling where relevant.
Use specific test names and expected behavior.""",
    ),
    AgentStep(
        key="refactor",
        title="Refactor Agent",
        prompt="""Suggest a safer, clearer refactor.
Preserve behavior unless a bug is explicitly identified.
Explain the key changes and avoid adding unnecessary abstractions.""",
    ),
    AgentStep(
        key="final",
        title="Final Reviewer Agent",
        prompt="""Consolidate the review into a concise PR-review style summary.
Include top risks, recommended next actions, a human review checklist, and exactly one positive note.""",
    ),
]


def run_pair_engineer(code: str, language: str, intent: str) -> dict[str, str]:
    """Run all agent steps in order."""
    outputs: dict[str, str] = {}
    prior_context = ""

    for step in AGENT_STEPS:
        full_prompt = f"""{step.prompt}

Language:
{language}

Intended behavior:
{intent or "Not provided"}

Code:
```{language.lower()}
{code}
```

Prior agent context:
{prior_context or "None"}
"""
        output = call_llm(step.key, full_prompt, code, language, intent)
        outputs[step.key] = output
        prior_context += f"\n\n## {step.title}\n{output}"

    return outputs

