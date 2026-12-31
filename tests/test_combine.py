"""Tests for how code, the judge and hand labels combine into one result."""

from combine import add_judge_scores


def final_status(verdict, labels, status="waiting", answer="A"):
    run = {"run": 1, "results": [{"id": "M-01", "status": status, "answer": answer, "reason": ""}]}
    judged = {"run_id": 1, "test_id": "M-01", "answer": "A", "verdict": verdict, "reason": "Why"}
    add_judge_scores(run, [judged], labels)
    return run["results"][0]["status"]


def test_the_judge_scores_what_code_could_not():
    assert final_status("fail", {}) == "failed"


def test_a_person_overrules_the_judge():
    assert final_status("fail", {(1, "M-01"): "pass"}) == "passed"


def test_the_judge_never_changes_a_code_score():
    assert final_status("fail", {(1, "M-01"): "fail"}, status="passed") == "passed"


def test_an_unclear_or_mismatched_verdict_keeps_waiting():
    assert final_status(None, {}) == "waiting"
    assert final_status("pass", {}, answer="Something else") == "waiting"
