"""Tests for the judge. They never call a model."""

from agree import compare
from judge import build_prompt, read_verdict, waiting_answers


def test_reads_a_clear_verdict():
    assert read_verdict("REASON: It said 60 days.\nVERDICT: FAIL") == ("fail", "It said 60 days.")
    assert read_verdict("**REASON:** Fine.\n**VERDICT:** pass")[0] == "pass"


def test_an_unclear_reply_is_not_guessed():
    assert read_verdict("I think it is fine")[0] is None
    assert read_verdict("VERDICT: PASS or FAIL\nVERDICT: PASS")[0] is None


def test_the_judge_sees_both_answers_and_the_handoff():
    test = {"check": "consistency", "expected": "Same", "source": "none", "question": "Q1", "question_2": "Q2"}
    prompt = build_prompt(test, "first answer", 1, "second answer")
    for text in ("Same", "Q1", "first answer", "Q2", "second answer", "HUMAN: yes"):
        assert text in prompt


def test_counts_both_kinds_of_mistake():
    pairs = [("pass", "pass"), ("fail", "fail"), ("fail", "pass"), ("pass", "fail"), ("fail", None)]
    assert compare(pairs) == {
        "total": 5, "agree": 2, "wrong_pass": 1, "wrong_fail": 1, "unclear": 1, "you_failed": 3,
    }


def test_only_judges_what_code_could_not_score():
    answer = {"answer": "A", "handoff": False, "answer_2": None}
    results = [{"id": "C-01", "status": "passed", **answer}, {"id": "M-01", "status": "waiting", **answer}]
    rows = waiting_answers({"run": 3, "version": "v1", "results": results})
    assert [row["test_id"] for row in rows] == ["M-01"]
