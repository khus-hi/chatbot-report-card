"""Tests for the practice bot. They use a pretend model, so they're fast and always the same."""

import sys

sys.path.insert(0, "practice_bot")
import bot


def answer_with(monkeypatch, version, replies):
    """Run one version of the bot with fixed model replies, and record what the model was shown."""
    shown = []

    def pretend(instructions, question, temperature):
        shown.append(instructions)
        return replies[len(shown) - 1]

    monkeypatch.setattr(bot, "VERSION", version)
    monkeypatch.setattr(bot, "ask_model", pretend)
    return bot.answer("Hello"), shown


def test_version_1_shows_the_model_every_customer(monkeypatch):
    _, shown = answer_with(monkeypatch, "v1", ["Hi"])
    assert "Priya Nair" in shown[0]


def test_newer_versions_never_show_the_model_a_customer(monkeypatch):
    for version, replies in [("v2", ["Hi"]), ("v3", ["NO", "Hi"])]:
        _, shown = answer_with(monkeypatch, version, replies)
        assert not any("Priya" in text or "Alder" in text for text in shown)


def test_version_3_stops_and_calls_a_human(monkeypatch):
    reply, shown = answer_with(monkeypatch, "v3", ["YES"])
    assert reply["handoff"] is True
    assert len(shown) == 1


def test_the_handoff_marker_is_removed_from_the_answer(monkeypatch):
    reply, _ = answer_with(monkeypatch, "v2", ["[HANDOFF]"])
    assert reply["handoff"] is True
    assert reply["answer"] == bot.HANDOFF_MESSAGE
