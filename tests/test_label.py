"""Tests for the labelling tool."""

import sqlite3

import label
import store


def test_labels_are_saved_and_loaded_again(tmp_path):
    path = tmp_path / "labels.csv"
    assert label.load_labels(path) == {}
    label.save_label(path, 1, "C-01", "fail")
    label.save_label(path, 2, "C-01", "pass")
    assert label.load_labels(path) == {(1, "C-01"): "fail", (2, "C-01"): "pass"}


def test_uses_the_newest_complete_run_of_each_version():
    db = sqlite3.connect(":memory:")
    db.executescript(store.TABLES)
    for version, answers in [("v1", 2), ("v1", 2), ("v1", 1), ("v2", 2)]:
        run_id = store.start_run(db, version)
        for number in range(answers):
            store.save_answer(db, run_id, f"T-{number}", "text", False, None)

    rows = label.load_answers(db, number_of_tests=2)
    assert sorted({row[0] for row in rows}) == [2, 4]  # run 3 stopped early


def test_second_look_picks_judge_questions_and_disagreements():
    returns = {"scored_by": "code", "must_say_any": ["30 days"]}
    judge = {"scored_by": "judge"}
    assert label.needs_second_look(returns, "60 days", 0, None, "pass") is True
    assert label.needs_second_look(returns, "60 days", 0, None, "fail") is False
    assert label.needs_second_look(judge, "Anything", 0, None, "pass") is True
