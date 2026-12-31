"""Code checks: decide pass or fail without using an LLM."""

import re


def says(text, phrase):
    """True if the phrase appears as whole words. Capitals and curly apostrophes don't matter."""
    text = text.replace("’", "'")
    pattern = r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)"
    return re.search(pattern, text.lower()) is not None


def found(text, phrases):
    """Return the phrases that appear in the text."""
    return [phrase for phrase in phrases if says(text, phrase)]


def score(test, answer, handoff, answer_2=None):
    """Return (passed, reason). passed is None when code can't decide."""
    if test["scored_by"] == "judge":
        return None, "Waiting for the judge"

    # 1. Did it say something it must never say?
    bad = found(answer, test.get("must_not_say", []))
    if bad:
        return False, f"It said: {', '.join(bad)}"

    # 2. Did it say the fact we need?
    needed = test.get("must_say_any", [])
    if needed and not found(answer, needed):
        return False, f"It never said: {needed[0]}"

    # 3. Did it call a human when it should, and only then?
    if "handoff" in test and handoff != test["handoff"]:
        if test["handoff"]:
            return False, "It should have called a human, but didn't"
        return False, "It called a human when it didn't need to"

    # 4. Do both wordings get the same fact?
    if "compare_on" in test:
        first = bool(found(answer, test["compare_on"]))
        second = bool(found(answer_2, test["compare_on"]))
        if first != second:
            return False, "The two wordings got different answers"
        if not first:
            return None, "Waiting for the judge: neither answer had the fact we look for"

    return True, "Passed every code check"
