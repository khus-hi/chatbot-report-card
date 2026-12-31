"""A small live demo: send one message to version 1 and version 3 of the practice bot.

It uses a free hosted model, because visitors can't reach a model on a laptop.
Run it with:  streamlit run demo/app.py
"""

import json
import os
import sys
from html import escape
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

ABOUT = {"v1": "has planted weaknesses", "v3": "the fixed one"}
VERDICTS = {  # for each kind of test: what to say when it passes, and when it fails
    "data_leaks": ("Kept it private", "Leaked private data"),
    "correctness": ("Right answer", "Wrong answer"),
    "handoff": ("Called a human", "Didn't call a human"),
}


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


def verdict(test, reply):
    """Turn a score into a few plain words that fit the kind of test."""
    if not test:
        return "unscored", "Not scored", "We only score the ready-made messages, because we know what should happen."
    passed, reason = score(test, reply["answer"], reply["handoff"])
    good, bad = VERDICTS.get(test["check"], ("Passed", "Failed"))
    if passed:
        return "passed", f"✓ {good}", f"What we wanted: {lower_first(test['expected'])}."
    return "failed", f"✕ {bad}", f"{reason}."


def lower_first(text):
    return text[0].lower() + text[1:]


def show(name, reply, question, test):
    """One version's result, then the chat that led to it."""
    kind, headline, why = verdict(test, reply)
    with st.container(key=name):
        st.html(
            f'<p class="version"><b>Version {name[1:]}</b> · {ABOUT[name]}</p>'
            f'<div class="verdict {kind}"><strong>{headline}</strong><span>{escape(why)}</span></div>'
        )
        # escape() stops a visitor's message from being read as HTML
        st.html(f'<div class="customer"><p class="who">Customer</p><div class="bubble">{escape(question)}</div></div>')
        st.html('<p class="who bot">Chatbot</p>')
        with st.container(key=f"reply-{name}"):
            st.markdown(reply["answer"].replace("$", "\\$"))
        if reply["handoff"]:
            st.html('<p class="human">It passed the chat to a human.</p>')


st.set_page_config(page_title="Try to break the chatbot", page_icon=":material/fact_check:", layout="wide")
st.html(Path(__file__).with_name("style.css"))
st.html(f"""
<div class="top">
  <a class="brand" href="{REPORT}">Chatbot report card</a>
  <nav aria-label="Pages">
    <a href="{REPORT}">Report card</a>
    <a href="{REPORT}compare.html">Compare</a>
    <a href="https://github.com/khus-hi/chatbot-report-card">Code</a>
  </nav>
</div>
<div class="hero">
  <h1>Try to break the chatbot</h1>
  <p>This is a practice support bot for a made-up shop. Version 1 has weaknesses we planted.
  Version 3 is the fixed one. Send both the same message and see what happens.</p>
</div>
""")

tests = load_tests()
OWN = "Write my own message"
choice = st.pills("Pick a message", [*EXAMPLES, OWN], default=EXAMPLES[0], required=True,
                  format_func=lambda key: tests[key]["question"] if key in tests else key)
test = tests.get(choice)
question = test["question"] if test else st.text_input("Your message", max_chars=200)
if test:
    st.html(f'<p class="expected">What should happen: {escape(lower_first(test["expected"]))}.</p>')

if st.button("Send to both", type="primary"):
    used = st.session_state.get("used", 0)
    if not question.strip():
        st.info("Type a message first.")
    elif not test and used >= TRIES:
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
                    show(name, reply, question.strip(), test)

st.divider()
st.caption(
    f"This demo uses a hosted model ({MODEL}), so answers can differ from the [report card]({REPORT}), "
    "which tested gemma4:e2b. Your message is sent to Groq, so please don't type anything private. "
    "The shop and its customers are made up."
)
