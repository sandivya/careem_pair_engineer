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
        title="Understand",
        prompt="""Read the code and intended behavior.
Summarize what the code appears to do, the assumptions you are making, and the most important missing context.
Keep the response concise and grounded in the code.
Return Markdown with these headings: Purpose, Assumptions, Missing Context.""",
    ),
    AgentStep(
        key="design",
        title="Design Risks",
        prompt="""Review the code for design and maintainability flaws.
Prioritize structure, boundaries, hidden side effects, coupling, naming, error handling, and readability.
Separate meaningful design risks from style-only comments.
Return Markdown with these headings: Top Risks, Recommendations, Confidence.""",
    ),
    AgentStep(
        key="tests",
        title="Test Plan",
        prompt="""Propose high-value tests.
Include happy path, edge cases, invalid input, regression risks, and error handling where relevant.
Use specific test names and expected behavior.
Return Markdown with these headings: Priority Tests, Edge Cases, Confidence.""",
    ),
    AgentStep(
        key="refactor",
        title="Refactor",
        prompt="""Suggest a safer, clearer refactor.
Preserve behavior unless a bug is explicitly identified.
Explain the key changes and avoid adding unnecessary abstractions.
Return Markdown with these headings: Refactor Proposal, Why, Safety Notes.""",
    ),
    AgentStep(
        key="final",
        title="PR Summary",
        prompt="""Consolidate the review into a concise PR-review style summary.
Include top risks, recommended next actions, a human review checklist, and exactly one positive note.
Return Markdown with these headings: Final Review Summary, Human Review Checklist, Positive Note.""",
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
