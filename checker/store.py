"""Save test runs in one SQLite file."""

import sqlite3
from datetime import datetime, timezone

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
