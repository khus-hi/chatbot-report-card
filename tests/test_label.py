"""Tests for the labelling tool."""

import sqlite3

import label
import store


def test_labels_are_saved_and_loaded_again(tmp_path, monkeypatch):
    monkeypatch.setattr(label, "LABELS_FILE", tmp_path / "labels.csv")
    assert label.load_labels() == {}
    label.save_label(1, "C-01", "fail")
    label.save_label(2, "C-01", "pass")
    assert label.load_labels() == {(1, "C-01"): "fail", (2, "C-01"): "pass"}


def test_uses_the_newest_complete_run_of_each_version():
    db = sqlite3.connect(":memory:")
    db.executescript(store.TABLES)
    for version, answers in [("v1", 2), ("v1", 2), ("v1", 1), ("v2", 2)]:
        run_id = store.start_run(db, version)
        for number in range(answers):
            store.save_answer(db, run_id, f"T-{number}", "text", False, None)

    rows = label.load_answers(db, number_of_tests=2)
    assert sorted({row[0] for row in rows}) == [2, 4]  # run 3 stopped early
