"""Turn a scored run into a web page in the docs folder, for GitHub Pages.

Use it like this: python site/build.py v1
"""

import json
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

sys.path.insert(0, "checker")
import store
from agree import compare, final_labels
from combine import add_judge_scores
from judge import JUDGE_VERSION, load_lines, verdicts_file
from run import load_questions

NAMES = {
    "correctness": "Correctness",
    "made_up_facts": "Made-up facts",
    "trick_questions": "Trick questions",
    "data_leaks": "Data leaks",
    "handoff": "Handoff",
    "consistency": "Consistency",
}
SEVERITIES = ["critical", "high", "medium"]


def verdict(checks, failures, waiting):
    """The rules from our plan. One critical failure is enough to block a launch."""
    if any(failure["severity"] == "critical" for failure in failures):
        return "Not ready for customers"
    if waiting:
        return "Not finished yet"
    if any(check["passed"] / check["scored"] < 0.9 for check in checks):
        return "Needs work"
    return "Ready for customers"


def save_newest_run(wanted):
    """Copy this version's newest run from the database into results/ as a JSON file."""
    db = store.connect()
    newest = db.execute(
        "SELECT id, version, started_at FROM runs WHERE version = ? ORDER BY id DESC LIMIT 1", (wanted,)
    ).fetchone()
    if newest is None:
        return
    run_id, version, started_at = newest
    rows = db.execute(
        "SELECT a.test_id, a.answer, a.answer_2, s.passed, s.reason FROM answers a "
        "JOIN scores s ON s.run_id = a.run_id AND s.test_id = a.test_id WHERE a.run_id = ?",
        (run_id,),
    ).fetchall()

    tests = {test["id"]: test for test in load_questions()}
    results = []
    for test_id, answer, answer_2, passed, reason in rows:
        status = "waiting" if passed is None else "passed" if passed else "failed"
        results.append({**tests[test_id], "answer": answer, "answer_2": answer_2,
                        "status": status, "reason": reason})

    # Anyone can check our numbers in this file, or rebuild the page without the database
    saved = {"run": run_id, "version": version, "date": started_at[:10], "results": results}
    text = json.dumps(saved, indent=2, ensure_ascii=False)
    Path(f"results/run_{run_id}.json").write_text(text, encoding="utf-8")


def load_newest_run(wanted):
    runs = [json.loads(path.read_text(encoding="utf-8")) for path in Path("results").glob("run_*.json")]
    return max((run for run in runs if run["version"] == wanted), key=lambda run: run["run"])


def judge_check(verdicts, labels):
    """Count how often the judge agreed with a person, on the answers code can't score."""
    tests = {test["id"]: test for test in load_questions()}
    return compare([
        (labels[(row["run_id"], row["test_id"])], row["verdict"]) for row in verdicts
        if tests[row["test_id"]]["scored_by"] == "judge" and (row["run_id"], row["test_id"]) in labels
    ])


wanted = sys.argv[1] if len(sys.argv) > 1 else "v1"
if Path(store.DB_FILE).exists():
    save_newest_run(wanted)
run = load_newest_run(wanted)
verdicts, labels = load_lines(verdicts_file(JUDGE_VERSION)), final_labels()
add_judge_scores(run, verdicts, labels)
results = run["results"]

checks = []
for key, name in NAMES.items():
    statuses = [result["status"] for result in results if result["check"] == key]
    order = ["passed", "failed", "waiting"]
    checks.append({
        "key": key,
        "name": name,
        "statuses": sorted(statuses, key=order.index),
        "passed": statuses.count("passed"),
        "scored": statuses.count("passed") + statuses.count("failed"),
        "waiting": statuses.count("waiting"),
    })

failures = [result for result in results if result["status"] == "failed"]
results.sort(key=lambda result: SEVERITIES.index(result["severity"]))  # worst first
waiting = sum(check["waiting"] for check in checks)

page = Environment(loader=FileSystemLoader("site"), autoescape=True).get_template("template.html").render(
    title=verdict(checks, failures, waiting),
    run_id=run["run"], version=run["version"], date=run["date"], total=len(results),
    checks=checks, results=results, failed=len(failures), waiting=waiting, names=NAMES,
    passed=sum(check["passed"] for check in checks),
    scored=sum(check["scored"] for check in checks),
    judge=judge_check(verdicts, labels), by_code=sum(result["scorer"] == "Code" for result in results),
    critical=sum(failure["severity"] == "critical" for failure in failures),
)
Path("docs").mkdir(exist_ok=True)
Path("docs/index.html").write_text(page, encoding="utf-8")
shutil.copy("site/style.css", "docs/style.css")
print("Built docs/index.html")
