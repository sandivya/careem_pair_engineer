"""LLM wrapper with deterministic mock mode for demos and screenshots."""

from __future__ import annotations

import os
from typing import Literal


AgentName = Literal["context", "design", "tests", "refactor", "final"]


def call_llm(agent: AgentName, prompt: str, code: str, language: str, intent: str) -> str:
    """Call an LLM when configured, otherwise return a deterministic mock response."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return mock_response(agent, code, language, intent)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise senior AI pair engineer. Ground every comment in the provided code.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""
    except Exception as exc:  # pragma: no cover - protects demo mode from provider issues
        return (
            "Provider call failed, so the prototype fell back to mock mode.\n\n"
            f"Error: `{type(exc).__name__}: {exc}`\n\n"
            f"{mock_response(agent, code, language, intent)}"
        )


def mock_response(agent: AgentName, code: str, language: str, intent: str) -> str:
    """Return useful canned analysis based on lightweight snippet detection."""
    lowered = code.lower()

    if agent == "context":
        return _mock_context(language, intent, lowered)
    if agent == "design":
        return _mock_design(lowered)
    if agent == "tests":
        return _mock_tests(lowered)
    if agent == "refactor":
        return _mock_refactor(lowered, language)
    return _mock_final(lowered)


def _mock_context(language: str, intent: str, lowered: str) -> str:
    purpose = intent or "The code appears to implement a small business workflow."
    signals = []
    if "subtotal" in lowered or "tier" in lowered:
        signals.append("pricing rules, discounts, fees, and response shaping are mixed together")
    if "req.body" in lowered or "tickets" in lowered:
        signals.append("request parsing, persistence, and notification side effects run in one handler")
    if "normalize_tags" in lowered:
        signals.append("the utility already has a narrow responsibility and predictable output")

    return f"""### Purpose
{purpose}

### Observed Structure
- Language: {language}
- Main signal: {signals[0] if signals else "single function with limited surrounding context"}
- Assumption: behavior should be preserved unless a correctness issue is explicit.

### Missing Context
- Expected error policy.
- Ownership of validation.
- Required observability and audit behavior."""


def _mock_design(lowered: str) -> str:
    if "normalize_tags" in lowered:
        return """### Design Review
- **Low risk:** The function is cohesive and has a clear name.
- **Low risk:** Empty strings are filtered and duplicates are removed deterministically.
- **Improvement:** Consider documenting ordering guarantees if downstream systems rely on first-seen order.

### Positive Signal
The function separates normalization from persistence or transport concerns."""

    if "req.body" in lowered:
        return """### Design Review
- **High risk:** The handler trusts `req.body` directly, so malformed input can reach storage and email side effects.
- **Medium risk:** It returns HTTP 200 when the user is missing, which makes operational failures harder to detect.
- **Medium risk:** Database writes and email delivery are tightly coupled; a mail failure can turn a created ticket into an unclear API failure.
- **Low risk:** `createdAt` uses a string representation instead of a stable ISO timestamp.

### Recommendation
Split validation, ticket creation, and notification into separate units so each path can be tested and retried independently."""

    return """### Design Review
- **High risk:** The function mutates the input order by adding `total`, which can surprise callers and complicate debugging.
- **High risk:** A bare `except` hides data problems and returns a valid-looking total of zero.
- **Medium risk:** Fees, discounts, and surge rules are hardcoded in one branch-heavy function.
- **Medium risk:** The output shape changes between success and failure paths.

### Recommendation
Separate validation, fee calculation, discount calculation, and response construction. Use explicit exceptions or typed error results."""


def _mock_tests(lowered: str) -> str:
    if "normalize_tags" in lowered:
        return """### Suggested Tests
- `test_normalize_tags_lowercases_and_trims`: verifies whitespace and casing normalization.
- `test_normalize_tags_removes_duplicates_preserving_first_seen_order`: protects the ordering behavior.
- `test_normalize_tags_ignores_empty_values`: covers blank input after trimming."""

    if "req.body" in lowered:
        return """### Suggested Tests
- `rejects_missing_user_id`: invalid input returns a client error before database access.
- `returns_not_found_for_unknown_user`: unknown users do not create tickets.
- `creates_ticket_with_default_priority`: missing priority becomes `normal`.
- `does_not_hide_email_failure`: ticket creation and notification failure behavior is explicit.
- `stores_iso_created_at`: timestamp format is stable for downstream systems."""

    return """### Suggested Tests
- `calculates_dubai_gold_surge_total`: covers the highest-risk combination of fee, discount, and surge.
- `calculates_non_dubai_silver_without_surge`: verifies the alternate city fee and discount.
- `rejects_missing_subtotal`: malformed input should not silently return zero.
- `does_not_mutate_original_order`: protects callers from hidden side effects.
- `returns_consistent_error_shape`: failure output should be explicit and predictable."""


def _mock_refactor(lowered: str, language: str) -> str:
    if "normalize_tags" in lowered:
        return """### Refactor Proposal
The current implementation is already reasonable. A small readability refinement is optional:

```python
from typing import Iterable


def normalize_tags(tags: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []

    for raw_tag in tags:
        tag = raw_tag.strip().lower()
        if not tag or tag in seen:
            continue
        seen.add(tag)
        result.append(tag)

    return result
```

### Why
The guard clause reduces nesting while preserving behavior."""

    if language == "TypeScript" or "req.body" in lowered:
        return """### Refactor Proposal
```typescript
type CreateTicketBody = {
  userId: string;
  message: string;
  priority?: "low" | "normal" | "high";
};

function parseBody(body: unknown): CreateTicketBody {
  const input = body as Partial<CreateTicketBody>;
  if (!input.userId || !input.message) {
    throw new Error("Missing required ticket fields");
  }
  return {
    userId: input.userId,
    message: input.message,
    priority: input.priority ?? "normal",
  };
}

export async function handler(req, res) {
  const body = parseBody(req.body);
  const user = await db.users.findOne({ id: body.userId });

  if (!user) {
    return res.status(404).json({ ok: false, error: "User not found" });
  }

  const ticket = await db.tickets.insert({
    ...body,
    createdAt: new Date().toISOString(),
  });

  await email.send(user.email, "Ticket created", body.message);
  return res.status(201).json({ ok: true, ticket });
}
```

### Why
The refactor adds an explicit input boundary, clearer status codes, and stable timestamps."""

    return """### Refactor Proposal
```python
CITY_FEES = {"dubai": 7}
DEFAULT_CITY_FEE = 5
TIER_DISCOUNTS = {"gold": 0.10, "silver": 0.05}
SURGE_FEE = 12


def calculate_total(order: dict) -> dict:
    subtotal = float(order["subtotal"])
    city_fee = CITY_FEES.get(order.get("city"), DEFAULT_CITY_FEE)
    discount = TIER_DISCOUNTS.get(order.get("tier"), 0)
    surge_fee = SURGE_FEE if order.get("surge") is True else 0

    before_discount = subtotal + city_fee + surge_fee
    total = before_discount - (before_discount * discount)

    return {**order, "total": total}
```

### Why
This keeps the function pure, names the business rules, and lets invalid input fail visibly instead of returning a misleading zero."""


def _mock_final(lowered: str) -> str:
    if "normalize_tags" in lowered:
        return """### Final Review Summary
- Main risk: low.
- Recommended action: add tests that lock in ordering and blank-value behavior.
- Positive note: the function has a focused responsibility and predictable return type.

### Human Review Checklist
- Confirm first-seen ordering is the desired contract.
- Confirm non-string values are impossible or validated upstream."""

    if "req.body" in lowered:
        return """### Final Review Summary
- Main risk: input validation and side-effect coupling.
- Recommended action: add a request parser, return accurate status codes, and isolate notification behavior.
- Positive note: the happy path is easy to follow and already uses a default priority.

### Human Review Checklist
- Validate request shape before DB calls.
- Decide retry/error policy for email failures.
- Add tests for missing user, invalid body, and successful creation."""

    return """### Final Review Summary
- Main risk: silent failure and hidden mutation.
- Recommended action: make pricing rules explicit, return a consistent shape, and add targeted tests around fee/discount combinations.
- Positive note: the current function is small enough to refactor safely.

### Human Review Checklist
- Remove bare `except`.
- Preserve or explicitly change discount order.
- Add tests for invalid input and no-mutation behavior."""

