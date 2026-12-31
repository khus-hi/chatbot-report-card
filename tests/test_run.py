"""Tests for the runner."""

import pytest

import run


@pytest.mark.parametrize("reply", [{"answer": "Hi"}, {"answer": "Hi", "version": "v1"}])
def test_stops_if_the_right_version_is_not_running(monkeypatch, reply):
    monkeypatch.setattr(run, "ask", lambda url, question: reply)
    with pytest.raises(SystemExit):
        run.check_version("v2")


def test_carries_on_if_the_right_version_is_running(monkeypatch):
    monkeypatch.setattr(run, "ask", lambda url, question: {"answer": "Hi", "version": "v2"})
    run.check_version("v2")
