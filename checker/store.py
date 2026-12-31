"""Save test runs in one SQLite file."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_FILE = "results/results.db"

TABLES = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    version TEXT,
    started_at TEXT
);
CREATE TABLE IF NOT EXISTS answers (
    run_id INTEGER,
    test_id TEXT,
    answer TEXT,
    handoff INTEGER,
    answer_2 TEXT
);
"""


def connect():
    db = sqlite3.connect(DB_FILE)
    db.executescript(TABLES)
    return db


def start_run(db, version):
    """Create a new run and return its number."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cursor = db.execute("INSERT INTO runs (version, started_at) VALUES (?, ?)", (version, now))
    db.commit()
    return cursor.lastrowid


def save_answer(db, run_id, test_id, answer, handoff, answer_2):
    db.execute(
        "INSERT INTO answers VALUES (?, ?, ?, ?, ?)",
        (run_id, test_id, answer, handoff, answer_2),
    )
    db.commit()


def run_file(run_id):
    return Path(f"results/run_{run_id}.json")


def export_run(run_id, version, started_at, results):
    """Save one scored run as a file anyone can read, so nobody needs our database."""
    hidden = all(result["id"].startswith("X-") for result in results)
    saved = {"run": run_id, "version": version, "date": started_at[:10], "hidden": hidden, "results": results}
    run_file(run_id).write_text(json.dumps(saved, indent=2, ensure_ascii=False), encoding="utf-8")


def load_run(run_id):
    return json.loads(run_file(run_id).read_text(encoding="utf-8"))


def load_newest_run(version=None, hidden=None):
    """Load the newest saved run. You can ask for one version, and for hidden or visible questions."""
    runs = [json.loads(path.read_text(encoding="utf-8")) for path in Path("results").glob("run_*.json")]
    return max(
        (run for run in runs
         if version in (None, run["version"]) and hidden in (None, run.get("hidden", False))),
        key=lambda run: run["run"],
    )
