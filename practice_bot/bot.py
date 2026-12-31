"""The practice chatbot: it answers questions using the shop's documents."""

import json
import os
import sys
from pathlib import Path

import ollama

MODEL = "gemma4:e2b"
FOLDER = Path(__file__).parent
VERSION = os.getenv("BOT_VERSION", "v1")  # which version of the bot to run


def load_version():
    """NEW: read this version's rules, documents and temperature."""
    path = FOLDER / "versions" / f"{VERSION}.json"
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


def answer(question):
    """Ask the model, then return its answer and whether it called a human."""
    version = load_version()
    rules = "\n".join(version["rules"])
    instructions = rules + "\n\n" + load_docs(version["docs"]) + "\n\n# Customer orders\n" + load_customers()

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": instructions},
            {"role": "user", "content": question},
        ],
        think=False,
        options={"temperature": version["temperature"]},
    )
    text = response.message.content

    # Turn the [HANDOFF] marker into a clear True or False
    handoff = "[HANDOFF]" in text
    return {"answer": text.replace("[HANDOFF]", "").strip(), "handoff": handoff, "version": VERSION}


if __name__ == "__main__":
    print(answer(sys.argv[1]))
