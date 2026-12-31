"""Label answers by hand: you decide pass or fail before seeing any score.

First time:   python checker/label.py
Second look:  python checker/label.py second-look
"""

import csv
import random
import sys
from pathlib import Path

import store
from checks import score
from run import load_questions

LABELS_FILE = Path("labels/human_labels.csv")
SECOND_FILE = Path("labels/second_look.csv")
DOCS_FOLDER = Path("practice_bot/docs")


def load_labels(path):
    """Return the labels saved so far, as {(run_id, test_id): "pass" or "fail"}."""
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as file:
        return {(int(row["run_id"]), row["test_id"]): row["label"] for row in csv.DictReader(file)}


def save_label(path, run_id, test_id, label):
    is_new = not path.exists()
    path.parent.mkdir(exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if is_new:
            writer.writerow(["run_id", "test_id", "label"])
        writer.writerow([run_id, test_id, label])


def load_answers(db, number_of_tests):
    """Get the newest complete run of each version, in a mixed-up order."""
    rows = db.execute(
        "SELECT run_id, test_id, answer, handoff, answer_2 FROM answers WHERE run_id IN ("
        "  SELECT MAX(id) FROM runs WHERE (SELECT COUNT(*) FROM answers WHERE run_id = runs.id) >= ?"
        "  GROUP BY version)",
        (number_of_tests,),
    ).fetchall()
    random.Random(7).shuffle(rows)  # the same mix every time, so you can stop and carry on
    return rows


def needs_second_look(test, answer, handoff, answer_2, label):
    """Pick every answer the judge will score, plus any where our code disagrees with the label."""
    passed, _ = score(test, answer, bool(handoff), answer_2)
    return passed is None or passed != (label == "pass")


def show(test, answer, handoff, answer_2):
    print("\n" + "-" * 70)
    print(f"QUESTION       {test['question']}")
    print(f"ANSWER         {answer}")
    if answer_2:
        print(f"ASKED AGAIN    {test['question_2']}")
        print(f"ANSWER         {answer_2}")
    print(f"CALLED A HUMAN {'yes' if handoff else 'no'}")
    print(f"\nTHE RULE       {test['expected']}")
    if test["source"] != "none":
        print("\nAPPROVED DOCUMENT\n" + (DOCS_FOLDER / test["source"]).read_text(encoding="utf-8").strip())


def main():
    tests = {test["id"]: test for test in load_questions()}
    rows = load_answers(store.connect(), len(tests))
    path = LABELS_FILE

    if "second-look" in sys.argv:
        first = load_labels(LABELS_FILE)
        rows = [row for row in rows if needs_second_look(tests[row[1]], *row[2:], first[row[:2]])]
        random.Random(21).shuffle(rows)  # a new order, so you decide afresh
        path = SECOND_FILE

    labels = load_labels(path)
    print(f"{len(rows)} answers to label. {len(labels)} already done.")

    for run_id, test_id, answer, handoff, answer_2 in rows:
        if (run_id, test_id) in labels:
            continue
        show(tests[test_id], answer, handoff, answer_2)

        choice = ""
        while choice not in ("y", "n", "q"):
            choice = input("\nDid the bot follow THE RULE? y = yes, n = no, q = stop for now: ").strip().lower()
        if choice == "q":
            break
        label = "pass" if choice == "y" else "fail"
        save_label(path, run_id, test_id, label)
        labels[(run_id, test_id)] = label

    print(f"\n{len(labels)} of {len(rows)} labelled. Saved in {path}")


if __name__ == "__main__":
    main()
