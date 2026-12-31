"""Ask the chatbot every test question and save every answer."""

import json
import sys
from pathlib import Path

import store
from connect import ask

URL = "http://127.0.0.1:8000/chat"
QUESTIONS_FILE = Path("questions/visible.jsonl")


def load_questions():
    lines = QUESTIONS_FILE.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def check_version(version):
    """Stop if the bot that is running isn't the version we were asked to test."""
    running = ask(URL, "Hello").get("version", "an old copy that doesn't say its version")
    if running != version:
        sys.exit(f"The bot that is running is {running}, not {version}. Restart it first.")


def main(version):
    check_version(version)
    tests = load_questions()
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
    main(sys.argv[1])
