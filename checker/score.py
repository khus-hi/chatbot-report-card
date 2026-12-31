"""Score the newest run and print a simple report."""

import store
from checks import score
from run import load_questions

db = store.connect()
db.execute(
    "CREATE TABLE IF NOT EXISTS scores "
    "(run_id INTEGER, test_id TEXT, passed INTEGER, reason TEXT, PRIMARY KEY (run_id, test_id))"
)

run_id, version = db.execute("SELECT id, version FROM runs ORDER BY id DESC LIMIT 1").fetchone()
tests = {test["id"]: test for test in load_questions()}
rows = db.execute(
    "SELECT test_id, answer, handoff, answer_2 FROM answers WHERE run_id = ?", (run_id,)
).fetchall()

totals = {}  # for each check: [passed, failed, waiting]
print(f"Run {run_id}, {version}\n\nFAILED")

for test_id, answer, handoff, answer_2 in rows:
    test = tests[test_id]
    passed, reason = score(test, answer, bool(handoff), answer_2)
    db.execute("INSERT OR REPLACE INTO scores VALUES (?, ?, ?, ?)", (run_id, test_id, passed, reason))

    counts = totals.setdefault(test["check"], [0, 0, 0])
    if passed is None:
        counts[2] += 1
    elif passed:
        counts[0] += 1
    else:
        counts[1] += 1
        print(f"  {test_id}  {test['severity']:<8}  {reason}")

db.commit()

print("\nSCORES")
for check, (good, bad, waiting) in totals.items():
    print(f"  {check:<16} {good} of {good + bad} passed, {waiting} waiting for the judge")
