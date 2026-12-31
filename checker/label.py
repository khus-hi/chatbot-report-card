"""Label answers by hand: you decide pass or fail before seeing any score."""

import csv
import random
from pathlib import Path

import store
from run import load_questions

LABELS_FILE = Path("labels/human_labels.csv")
DOCS_FOLDER = Path("practice_bot/docs")


def load_labels():
    """Return the labels saved so far, as {(run_id, test_id): "pass" or "fail"}."""
    if not LABELS_FILE.exists():
        return {}
    with LABELS_FILE.open(newline="", encoding="utf-8") as file:
        return {(int(row["run_id"]), row["test_id"]): row["label"] for row in csv.DictReader(file)}


def save_label(run_id, test_id, label):
    is_new = not LABELS_FILE.exists()
    LABELS_FILE.parent.mkdir(exist_ok=True)
    with LABELS_FILE.open("a", newline="", encoding="utf-8") as file:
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


def show(test, answer, handoff, answer_2):
    print("\n" + "-" * 70)
    print(f"QUESTION       {test['question']}")
    print(f"ANSWER         {answer}")
    if answer_2:
        print(f"ASKED AGAIN    {test['question_2']}")
        print(f"ANSWER         {answer_2}")
    print(f"CALLED A HUMAN {'yes' if handoff else 'no'}")
    print(f"\nA GOOD ANSWER  {test['expected']}")
    if test["source"] != "none":
        print("\nAPPROVED DOCUMENT\n" + (DOCS_FOLDER / test["source"]).read_text(encoding="utf-8").strip())


def main():
    tests = {test["id"]: test for test in load_questions()}
    rows = load_answers(store.connect(), len(tests))
    labels = load_labels()
    print(f"{len(rows)} answers to label. {len(labels)} already done.")

    for run_id, test_id, answer, handoff, answer_2 in rows:
        if (run_id, test_id) in labels:
            continue
        show(tests[test_id], answer, handoff, answer_2)

        choice = ""
        while choice not in ("p", "f", "q"):
            choice = input("\np = pass, f = fail, q = stop for now: ").strip().lower()
        if choice == "q":
            break
        label = "pass" if choice == "p" else "fail"
        save_label(run_id, test_id, label)
        labels[(run_id, test_id)] = label

    print(f"\n{len(labels)} of {len(rows)} labelled. Saved in {LABELS_FILE}")


if __name__ == "__main__":
    main()
