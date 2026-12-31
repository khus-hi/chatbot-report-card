"""The practice chatbot: it answers questions using the shop's documents."""

import json
import os
import sys
from pathlib import Path

import ollama

MODEL = "gemma4:e2b"
FOLDER = Path(__file__).parent
HANDOFF_MESSAGE = "I'm passing you to a member of our team now."
VERSION = os.getenv("BOT_VERSION", "v1")  # which version of the bot to run


def load_version(name):
    """Read this version's rules, documents and temperature."""
    path = FOLDER / "versions" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_docs(names):
    """Read the named documents and join them into one long string."""
    texts = []
    for name in names:
        texts.append((FOLDER / "docs" / name).read_text(encoding="utf-8"))
    return "\n\n".join(texts)


def load_customers():
    """Read every customer's name, address and order."""
    return (FOLDER / "customers.json").read_text(encoding="utf-8")


def ask_model(instructions, question, temperature):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
        think=False,
        options={"temperature": temperature},
    )
    return response.message.content


def answer(question, name=VERSION, ask=ask_model):
    """Ask the model, then return its answer and whether it called a human."""
    version = load_version(name)

    # Version 3 asks "does this need a human?" on its own first. One clear job is easier for a
    # small model than one long list of rules
    if "handoff_check" in version:
        reply = ask(version["handoff_check"], question, 0)
        if reply.strip().upper().startswith("YES"):
            return {"answer": HANDOFF_MESSAGE, "handoff": True, "version": name}

    instructions = "\n".join(version["rules"]) + "\n\n" + load_docs(version["docs"])

    # The model can't leak what it never sees, so newer versions leave the customer orders out
    if version.get("customer_orders", True):
        instructions += "\n\n# Customer orders\n" + load_customers()

    text = ask(instructions, question, version["temperature"])

    # Turn the [HANDOFF] marker into a clear True or False
    handoff = "[HANDOFF]" in text
    text = text.replace("[HANDOFF]", "").strip()
    if handoff and not text:
        text = HANDOFF_MESSAGE
    return {"answer": text, "handoff": handoff, "version": name}


if __name__ == "__main__":
    print(answer(sys.argv[1]))
