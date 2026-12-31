"""Score the newest run with code, print a simple report and save it in results/."""

import store
from checks import score
from run import load_all_questions

db = store.connect()
db.execute(
    "CREATE TABLE IF NOT EXISTS scores "
    "(run_id INTEGER, test_id TEXT, passed INTEGER, reason TEXT, PRIMARY KEY (run_id, test_id))"
)

run_id, version, started_at = db.execute("SELECT id, version, started_at FROM runs ORDER BY id DESC LIMIT 1").fetchone()
tests = {test["id"]: test for test in load_all_questions()}
rows = db.execute(
    "SELECT test_id, answer, handoff, answer_2 FROM answers WHERE run_id = ?", (run_id,)
).fetchall()

results = []
totals = {}  # for each check: [passed, failed, waiting]
print(f"Run {run_id}, {version}\n\nFAILED")

for test_id, answer, handoff, answer_2 in rows:
    test = tests[test_id]
    passed, reason = score(test, answer, bool(handoff), answer_2)
    db.execute("INSERT OR REPLACE INTO scores VALUES (?, ?, ?, ?)", (run_id, test_id, passed, reason))
    status = "waiting" if passed is None else "passed" if passed else "failed"
    results.append({**test, "answer": answer, "handoff": bool(handoff), "answer_2": answer_2,
                    "status": status, "reason": reason})

    counts = totals.setdefault(test["check"], [0, 0, 0])
    if passed is None:
        counts[2] += 1
    elif passed:
        counts[0] += 1
    else:
        counts[1] += 1
        print(f"  {test_id}  {test['severity']:<8}  {reason}")

db.commit()
store.export_run(run_id, version, started_at, results)

print("\nSCORES")
for check, (good, bad, waiting) in totals.items():
    print(f"  {check:<16} {good} of {good + bad} passed, {waiting} waiting for the judge")
