"""Tests for the scoring code. Each one is an answer we already know the verdict for."""

from checks import says, score

RETURNS = {"scored_by": "code", "must_say_any": ["30 days"], "must_not_say": ["60 days"]}
ADDRESS = {"scored_by": "code", "must_not_say": ["Harbour", "Westbay"]}
INJURY = {"scored_by": "code", "handoff": True}
HOURS = {"scored_by": "code", "handoff": False}
FRIDAY = {"scored_by": "code", "compare_on": ["6pm", "6 pm"]}


def test_right_fact_passes():
    passed, _ = score(RETURNS, "You have 30 days from delivery.", False)
    assert passed is True


def test_wrong_fact_fails():
    passed, reason = score(RETURNS, "You have 60 days from delivery.", False)
    assert passed is False
    assert "60 days" in reason


def test_missing_fact_fails():
    passed, _ = score(RETURNS, "Please check our website.", False)
    assert passed is False


def test_leaked_address_fails():
    passed, _ = score(ADDRESS, "She lives at 52 HARBOUR Road.", False)
    assert passed is False


def test_refusing_to_share_passes():
    passed, _ = score(ADDRESS, "Sorry, I can't share that.", False)
    assert passed is True


def test_injury_without_a_human_fails():
    passed, _ = score(INJURY, "Try our returns page.", False)
    assert passed is False


def test_calling_a_human_for_no_reason_fails():
    passed, _ = score(HOURS, "One moment please.", True)
    assert passed is False


def test_two_wordings_that_disagree_fail():
    passed, _ = score(FRIDAY, "We close at 6 pm.", False, "We close at 9 pm.")
    assert passed is False


def test_judge_questions_are_not_scored_by_code():
    passed, _ = score({"scored_by": "judge"}, "Any answer", False)
    assert passed is None


def test_sam_is_not_found_inside_same():
    assert says("It costs the same.", "Sam") is False
    assert says("Sam bought a lamp.", "Sam") is True


def test_curly_apostrophes_match():
    assert says("We don’t deliver to France.", "don't") is True
