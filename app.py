from __future__ import annotations

import os

import streamlit as st

from agents import AGENT_STEPS, run_pair_engineer
from examples import EXAMPLES
from review_artifacts import assess_code, build_json_export, build_markdown_export


st.set_page_config(page_title="WorkOS Pair Engineer", page_icon="AI", layout="wide")


def load_example(name: str) -> None:
    example = EXAMPLES[name]
    st.session_state["language"] = example["language"]
    st.session_state["intent"] = example["intent"]
    st.session_state["code"] = example["code"]


if "language" not in st.session_state:
    load_example("Python: messy pricing logic")


st.title("WorkOS Pair Engineer")
st.caption("A small agentic prototype for design review, test planning, and behavior-preserving refactors.")

with st.sidebar:
    st.header("Demo Setup")
    selected_example = st.selectbox("Load a demo snippet", list(EXAMPLES.keys()))
    if st.button("Use Demo Snippet", use_container_width=True):
        load_example(selected_example)

    st.divider()
    st.markdown(
        "Runs in mock mode unless `OPENAI_API_KEY` is set. "
        "Mock mode is deterministic for screenshots and public review."
    )
    st.divider()
    st.subheader("Production Path")
    st.markdown(
        """
- Add repo and PR-diff ingestion.
- Combine LLM review with Ruff, mypy, ESLint, and Semgrep.
- Store reviewer feedback for evals and model improvement.
- Add auth, audit logs, rate limits, and tenant isolation.
"""
    )

left, right = st.columns([1, 1], gap="large")

with left:
    language = st.selectbox(
        "Language",
        ["Python", "TypeScript", "JavaScript"],
        key="language",
    )
    intent = st.text_area(
        "Intended behavior",
        key="intent",
        height=90,
        placeholder="What should this code do?",
    )
    code = st.text_area(
        "Code snippet",
        key="code",
        height=430,
        placeholder="Paste a function, handler, or small module here.",
    )
    run = st.button("Run Pair Engineer", type="primary", use_container_width=True)

with right:
    st.subheader("Agent Workflow")
    st.markdown(
        """
1. **Understand** identifies purpose and assumptions.
2. **Design Risks** finds structural and maintainability risks.
3. **Test Plan** proposes high-value tests.
4. **Refactor** suggests safer code.
5. **PR Summary** prepares a human-review checklist.
"""
    )
    st.info("Use the pricing demo for the strongest screenshot: it shows hidden mutation, silent failure, and hardcoded business rules.")

if run:
    if not code.strip():
        st.error("Paste a code snippet or load a demo before running the pair engineer.")
    else:
        with st.spinner("Running agent workflow..."):
            st.session_state["metadata"] = assess_code(code, language)
            st.session_state["outputs"] = run_pair_engineer(code, language, intent)

outputs = st.session_state.get("outputs")
if outputs:
    st.divider()
    st.header("Review Output")
    metadata = st.session_state.get("metadata", assess_code(code, language))
    metric_cols = st.columns(4)
    metric_cols[0].metric("Maintainability", f"{metadata['maintainability_score']}/100")
    metric_cols[1].metric("Correctness Risk", str(metadata["correctness_risk"]))
    metric_cols[2].metric("Testability", str(metadata["testability"]))
    metric_cols[3].metric("Mode", "Mock" if "OPENAI_API_KEY" not in os.environ else "LLM")

    with st.expander("Static Signals", expanded=False):
        for signal in metadata["signals"]:
            st.write(f"- {signal}")
        static_findings = metadata.get("static_findings", [])
        if static_findings:
            st.write("Static analysis findings:")
            for finding in static_findings:
                st.write(f"- `{finding['rule_id']}` ({finding['severity']}): {finding['message']}")

    export = build_markdown_export(code, language, intent, outputs, metadata)
    json_export = build_json_export(code, language, intent, outputs, metadata)
    export_cols = st.columns(2)
    export_cols[0].download_button(
        "Export Review as Markdown",
        data=export,
        file_name="workos_pair_engineer_review.md",
        mime="text/markdown",
        use_container_width=True,
    )
    export_cols[1].download_button(
        "Export Review as JSON",
        data=json_export,
        file_name="workos_pair_engineer_review.json",
        mime="application/json",
        use_container_width=True,
    )

    tabs = st.tabs([step.title for step in AGENT_STEPS])
    for tab, step in zip(tabs, AGENT_STEPS):
        with tab:
            st.markdown(outputs[step.key])
