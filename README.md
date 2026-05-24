# WorkOS Pair Engineer

An AI pair engineer prototype for the Careem WorkOS challenge. It reviews short code snippets through a sequential agent workflow: context understanding, design review, test strategy, refactor proposal, and final PR-style summary.

The app is intentionally small and forward-deployable: it can run in deterministic mock mode for screenshots, or use an OpenAI-compatible call when `OPENAI_API_KEY` is available.

## Submission

- Prototype: `https://github.com/sandivya/careem_pair_engineer/tree/develop`
- Dataset: no external dataset. The repo uses self-created dummy snippets only.
- Demo mode: deterministic mock responses, so reviewers can run it without API credentials.
- Output artifact: the app can export PR-ready Markdown and schema-validated JSON.
- CI: offline evals and compile checks run on pushes and pull requests to `develop`.

## Why This Fits The Challenge

The prototype shows how an AI teammate can work alongside developers by detecting design flaws, proposing tests, and suggesting safer refactors. Instead of returning one generic review, it decomposes the task into specialized agents that mirror how a senior engineer thinks through code quality.

## Architecture

```mermaid
flowchart LR
    A[Code + Intent] --> B[Understand]
    B --> C[Design Risks]
    C --> D[Test Plan]
    D --> E[Refactor]
    E --> F[PR Summary]
    A --> G[Static Signals]
    G --> H[Risk Metrics]
    F --> I[Markdown Export]
```

## Screenshots

![Code input and agent workflow](docs/screenshots/01_input.png)

![Review output with risk metrics and export](docs/screenshots/02_review.png)

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Optional live LLM mode:

```bash
export OPENAI_API_KEY=your_key
export OPENAI_MODEL=gpt-4o-mini
streamlit run app.py
```

Without `OPENAI_API_KEY`, the app uses deterministic mock responses.

## Demo Flow

1. Open the app.
2. Select `Python: messy pricing logic`.
3. Click `Use Demo Snippet`.
4. Click `Run Pair Engineer`.
5. Review the five tabs: Understand, Design Risks, Test Plan, Refactor, and PR Summary.
6. Export the review as Markdown.

## Data

No public dataset is required. The prototype uses self-created dummy snippets that mimic common enterprise engineering problems: pricing logic, API handlers, validation, side effects, and utility functions.

## Lightweight Evaluation

| Demo snippet | Expected findings | Prototype behavior |
| --- | --- | --- |
| Python messy pricing logic | Hidden mutation, bare exception handling, hardcoded rules, missing tests | Flags mutation and silent failure, proposes pricing tests, exports a refactor |
| TypeScript API handler | Weak validation, coupled DB/email side effects, status-code issues | Flags unvalidated `req.body`, status-code risk, timestamp stability, and notification policy |
| Python cleaner utility | Avoid over-criticizing good code | Gives low-risk feedback and focuses on locking behavior with tests |

## Production Hardening Path

This prototype intentionally stays small, but the next production-minded steps are clear:

- Add repository and PR-diff ingestion with GitHub/GitLab permissions.
- Combine LLM analysis with static analyzers such as Ruff, mypy, ESLint, and Semgrep.
- Expand schema validation from review packets to per-agent model outputs with retry handling.
- Persist review decisions, human feedback, and eval results.
- Add tenant isolation, authentication, audit logs, rate limits, and source-code privacy controls.
- Validate refactors by running tests or sandboxed checks before suggesting them as safe.

## 100-Word Summary

I built an AI Pair Engineer prototype that helps developers improve code before and during review. The assistant uses a sequential agent workflow: one agent summarizes intent, another detects design flaws, a test strategist proposes high-value tests, a refactor agent suggests safer code, and a final reviewer condenses everything into a human-review checklist. I used self-created Python and TypeScript examples that mimic realistic business logic and integration problems. The goal is not to replace engineers, but to give them a practical AI teammate that catches maintainability risks, improves test coverage, and accelerates iteration while keeping humans in control.

## Limitations

- This is a prototype, not a production review system.
- Mock mode is heuristic and designed for reliable demos.
- Live LLM quality depends on the configured provider and model.
- A production version should add repository context, static analysis, evals, privacy controls, and audit logging.
