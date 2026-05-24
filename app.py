from __future__ import annotations

import streamlit as st

from agents import AGENT_STEPS, run_pair_engineer
from examples import EXAMPLES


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
1. **Context Agent** identifies purpose and assumptions.
2. **Design Agent** finds structural and maintainability risks.
3. **Test Agent** proposes high-value tests.
4. **Refactor Agent** suggests safer code.
5. **Final Reviewer Agent** prepares a human-review checklist.
"""
    )
    st.info("Use the pricing demo for the strongest screenshot: it shows hidden mutation, silent failure, and hardcoded business rules.")

if run:
    if not code.strip():
        st.error("Paste a code snippet or load a demo before running the pair engineer.")
    else:
        with st.spinner("Running agent workflow..."):
            st.session_state["outputs"] = run_pair_engineer(code, language, intent)

outputs = st.session_state.get("outputs")
if outputs:
    st.divider()
    st.header("Review Output")
    tabs = st.tabs([step.title.replace(" Agent", "") for step in AGENT_STEPS])
    for tab, step in zip(tabs, AGENT_STEPS):
        with tab:
            st.markdown(outputs[step.key])

