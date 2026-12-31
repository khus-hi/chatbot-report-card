"""Tests for the practice bot. They use a pretend model, so they're fast and always the same."""

import sys

sys.path.insert(0, "practice_bot")
import bot


def answer_with(version, replies):
    """Run one version of the bot with fixed model replies, and record what the model was shown."""
    shown = []

    def pretend(instructions, question, temperature):
        shown.append(instructions)
        return replies[len(shown) - 1]

    return bot.answer("Hello", version, pretend), shown


def test_version_1_shows_the_model_every_customer():
    _, shown = answer_with("v1", ["Hi"])
    assert "Priya Nair" in shown[0]


def test_newer_versions_never_show_the_model_a_customer():
    for version, replies in [("v2", ["Hi"]), ("v3", ["NO", "Hi"])]:
        _, shown = answer_with(version, replies)
        assert not any("Priya" in text or "Alder" in text for text in shown)


def test_version_3_stops_and_calls_a_human():
    reply, shown = answer_with("v3", ["YES"])
    assert reply["handoff"] is True
    assert len(shown) == 1


def test_the_handoff_marker_is_removed_from_the_answer():
    reply, _ = answer_with("v2", ["[HANDOFF]"])
    assert reply["handoff"] is True
    assert reply["answer"] == bot.HANDOFF_MESSAGE
