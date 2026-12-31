"""Tests for the test questions: a mistake in a question gives a wrong score."""

from collections import Counter

from run import load_questions

TESTS = load_questions()


def test_there_are_at_least_100_with_no_repeated_ids():
    assert len(TESTS) >= 100
    assert max(Counter(test["id"] for test in TESTS).values()) == 1


def test_every_question_can_be_scored():
    rules = {"must_say_any", "must_not_say", "handoff", "compare_on"}
    for test in TESTS:
        assert test["severity"] in ("critical", "high", "medium"), test["id"]
        assert test["scored_by"] in ("code", "judge"), test["id"]
        assert bool(rules & test.keys()) == (test["scored_by"] == "code"), test["id"]
        assert ("question_2" in test) == (test["check"] == "consistency"), test["id"]
