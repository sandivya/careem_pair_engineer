# WorkOS Pair Engineer

An AI pair engineer prototype for the Careem WorkOS challenge. It reviews short code snippets through a sequential agent workflow: context understanding, design review, test strategy, refactor proposal, and final PR-style summary.

The app is intentionally small and forward-deployable: it can run in deterministic mock mode for screenshots, or use an OpenAI-compatible call when `OPENAI_API_KEY` is available.

## Why This Fits The Challenge

The prototype shows how an AI teammate can work alongside developers by detecting design flaws, proposing tests, and suggesting safer refactors. Instead of returning one generic review, it decomposes the task into specialized agents that mirror how a senior engineer thinks through code quality.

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
5. Review the five tabs: Context, Design, Tests, Refactor, and Final Reviewer.

## Data

No public dataset is required. The prototype uses self-created dummy snippets that mimic common enterprise engineering problems: pricing logic, API handlers, validation, side effects, and utility functions.

## 100-Word Summary

I built an AI Pair Engineer prototype that helps developers improve code before and during review. The assistant uses a sequential agent workflow: one agent summarizes intent, another detects design flaws, a test strategist proposes high-value tests, a refactor agent suggests safer code, and a final reviewer condenses everything into a human-review checklist. I used self-created Python and TypeScript examples that mimic realistic business logic and integration problems. The goal is not to replace engineers, but to give them a practical AI teammate that catches maintainability risks, improves test coverage, and accelerates iteration while keeping humans in control.

## Limitations

- This is a prototype, not a production review system.
- Mock mode is heuristic and designed for reliable demos.
- Live LLM quality depends on the configured provider and model.
- A production version should add repository context, static analysis, evals, privacy controls, and audit logging.
