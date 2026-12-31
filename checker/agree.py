"""Measure how often the judge agrees with your labels:  python checker/agree.py"""

from judge import load_verdicts
from label import LABELS_FILE, SECOND_FILE, load_labels
from run import load_questions


def compare(pairs):
    """Count the results for a list of (your label, judge's verdict)."""
    return {
        "total": len(pairs),
        "agree": sum(yours == judge for yours, judge in pairs),
        "wrong_pass": sum(yours == "fail" and judge == "pass" for yours, judge in pairs),
        "wrong_fail": sum(yours == "pass" and judge == "fail" for yours, judge in pairs),
        "unclear": sum(judge is None for _, judge in pairs),
        "you_failed": sum(yours == "fail" for yours, _ in pairs),
    }


def report(title, pairs):
    counts = compare(pairs)
    total, failed = counts["total"], counts["you_failed"]
    if not total:
        return
    print(f"\n{title}")
    print(f"  Agreed          {counts['agree']} of {total} ({counts['agree'] / total:.0%})")
    print(f"  Wrong passes    {counts['wrong_pass']} of the {failed} you failed (it missed a problem)")
    print(f"  Wrong fails     {counts['wrong_fail']} of the {total - failed} you passed (a false alarm)")
    print(f"  Unclear         {counts['unclear']}")
    print(f"  Always saying 'pass' would agree on {total - failed} of {total}")


def main():
    tests = {test["id"]: test for test in load_questions()}
    first, second = load_labels(LABELS_FILE), load_labels(SECOND_FILE)
    labels = {**first, **second}  # your second look replaces your first label
    verdicts = [row for row in load_verdicts() if (row["run_id"], row["test_id"]) in labels]

    everything, judge_only = [], []
    print("WHERE YOU AND THE JUDGE DISAGREE")
    for row in verdicts:
        test = tests[row["test_id"]]
        yours = labels[(row["run_id"], row["test_id"])]
        everything.append((yours, row["verdict"]))
        if test["scored_by"] == "judge":
            judge_only.append((yours, row["verdict"]))
        if yours != row["verdict"]:
            print(f"\n  Run {row['run_id']}  {row['test_id']}  you: {yours}, judge: {row['verdict'] or 'unclear'}")
            print(f"    Rule    {test['expected']}")
            print(f"    Answer  {row['answer']}")
            if row["answer_2"]:
                print(f"    Again   {row['answer_2']}")
            print(f"    Reason  {row['reason']}")

    print(f"\n{len(verdicts)} of {len(labels)} labelled answers judged")
    report("ALL ANSWERS", everything)
    report("ONLY THE ANSWERS CODE CAN'T SCORE", judge_only)
    same = sum(first[key] == label for key, label in second.items())
    print(f"\nYou agreed with yourself on {same} of the {len(second)} answers you looked at twice")


if __name__ == "__main__":
    main()
