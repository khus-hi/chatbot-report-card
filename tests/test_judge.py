"""Tests for the judge. They never call a model."""

from agree import compare
from judge import build_prompt, read_verdict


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


def test_only_consistency_tests_go_without_the_document():
    test = {"check": "correctness", "expected": "30 days", "source": "returns.md", "question": "Q"}
    assert "APPROVED DOCUMENT" in build_prompt(test, "answer", 0, None)
    assert "APPROVED DOCUMENT" not in build_prompt({**test, "check": "consistency"}, "answer", 0, None)
