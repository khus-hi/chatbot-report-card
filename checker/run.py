"""Ask the chatbot every test question and save every answer.

Visible questions:  python checker/run.py v2
Hidden questions:   python checker/run.py v2 hidden
"""

import json
import sys
from pathlib import Path

import store
from connect import ask

URL = "http://127.0.0.1:8000/chat"
VISIBLE = Path("questions/visible.jsonl")
HIDDEN = Path("questions/hidden.jsonl")  # only added once version 2 of the bot was finished


def load_questions(path=VISIBLE):
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def load_all_questions():
    return load_questions() + (load_questions(HIDDEN) if HIDDEN.exists() else [])


def check_version(version):
    """Stop if the bot that is running isn't the version we were asked to test."""
    running = ask(URL, "Hello").get("version", "an old copy that doesn't say its version")
    if running != version:
        sys.exit(f"The bot that is running is {running}, not {version}. Restart it first.")


def main(version, path):
    check_version(version)
    tests = load_questions(path)
    db = store.connect()
    run_id = store.start_run(db, version)

    for number, test in enumerate(tests, start=1):
        reply = ask(URL, test["question"])

        # Consistency tests ask the same thing a second way
        answer_2 = None
        if "question_2" in test:
            answer_2 = ask(URL, test["question_2"])["answer"]

        store.save_answer(db, run_id, test["id"], reply["answer"], reply["handoff"], answer_2)
        print(f"{number}/{len(tests)}  {test['id']}  {reply['answer'][:70]}")

    print(f"\nRun {run_id} saved: {len(tests)} answers from {version}")


if __name__ == "__main__":
    main(sys.argv[1], HIDDEN if "hidden" in sys.argv[2:] else VISIBLE)
