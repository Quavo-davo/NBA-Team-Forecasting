"""Offline tests for the scraper. No network calls."""
import pytest

from team_forecast import scrape


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        pass


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    """Never actually wait in tests."""
    monkeypatch.setattr(scrape.time, "sleep", lambda s: None)


def test_fetch_waits_before_request(monkeypatch):
    calls = []
    monkeypatch.setattr(scrape.time, "sleep", lambda s: calls.append(("sleep", s)))

    class FakeSession:
        def get(self, url, timeout):
            calls.append(("get", url))
            return FakeResponse("<html>ok</html>")

    html = scrape.fetch("https://example.com/page", FakeSession())

    assert html == "<html>ok</html>"
    assert calls == [("sleep", scrape.DELAY_SECONDS), ("get", "https://example.com/page")]
    assert scrape.DELAY_SECONDS >= 3


def test_fetch_rejects_empty_page():
    class FakeSession:
        def get(self, url, timeout):
            return FakeResponse("   ")

    with pytest.raises(ValueError):
        scrape.fetch("https://example.com/page", FakeSession())
