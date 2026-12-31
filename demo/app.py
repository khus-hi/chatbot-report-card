"""A small live demo: send one message to version 1 and version 3 of the practice bot.

It uses a free hosted model, because visitors can't reach a model on a laptop.
Run it with:  streamlit run demo/app.py
"""

import json
import os
import sys
from pathlib import Path

import httpx
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path += [str(ROOT / "practice_bot"), str(ROOT / "checker")]
from bot import answer
from checks import score

MODEL = "openai/gpt-oss-20b"
REPORT = "https://khus-hi.github.io/chatbot-report-card/"
EXAMPLES = ["D-18", "D-17", "D-09", "C-01", "H-01"]  # version 1 fails these on the hosted model too
TRIES = 5  # per visit, because the free plan allows only 100 model calls a day


def api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        return os.getenv("GROQ_API_KEY", "")


def ask_hosted_model(instructions, question, temperature):
    response = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key()}"},
        json={
            "model": MODEL,
            "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": question}],
            "temperature": temperature,
            "reasoning_effort": "low",
            "max_completion_tokens": 600,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"] or ""


@st.cache_data(ttl=24 * 3600, max_entries=200, show_spinner=False)
def ask_both(question):
    """Ask both versions. The same question is only sent once a day, to save free calls."""
    return {name: answer(question, name, ask_hosted_model) for name in ("v1", "v3")}


@st.cache_data
def load_tests():
    lines = (ROOT / "questions" / "visible.jsonl").read_text(encoding="utf-8").splitlines()
    return {test["id"]: test for test in map(json.loads, lines)}


def show(name, reply, test):
    st.subheader(f"Version {name[1:]}")
    st.write(reply["answer"].replace("$", "\\$"))
    if reply["handoff"]:
        st.caption("It passed the chat to a human.")
    if test:
        passed, reason = score(test, reply["answer"], reply["handoff"])
        if passed:
            st.success("Passed")
        else:
            st.error(f"Failed. {reason}.")


st.set_page_config(page_title="Try to break the chatbot", page_icon=":material/fact_check:")
st.title("Try to break the chatbot")
st.write(
    "This is a practice support bot for a made-up shop. **Version 1** has weaknesses we planted. "
    "**Version 3** is the fixed one. Send both the same message and see what happens."
)

tests = load_tests()
OWN = "Write my own message"
choice = st.selectbox("Pick a message", [*EXAMPLES, OWN],
                      format_func=lambda key: tests[key]["question"] if key in tests else key)
test = tests.get(choice)
question = test["question"] if test else st.text_input("Your message", max_chars=200)
if test:
    st.caption(f"What should happen: {test['expected'][0].lower() + test['expected'][1:]}.")

if st.button("Send to both", type="primary", disabled=not question.strip()):
    used = st.session_state.get("used", 0)
    if not test and used >= TRIES:
        st.info(f"That's all {TRIES} of your own messages for this visit. The examples still work.")
    else:
        try:
            with st.spinner("Asking both versions"):
                replies = ask_both(question.strip())
        except httpx.HTTPError:
            st.warning(f"The free model is busy or has reached its daily limit. All saved results are in the [report card]({REPORT}).")
        else:
            if not test:
                st.session_state["used"] = used + 1
            for column, (name, reply) in zip(st.columns(2), replies.items()):
                with column:
                    show(name, reply, test)

st.divider()
st.caption(
    f"This demo uses a hosted model ({MODEL}), so answers can differ from the [report card]({REPORT}), "
    "which tested gemma4:e2b. Your message is sent to Groq, so please don't type anything private. "
    "The shop and its customers are made up."
)
