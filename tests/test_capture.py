import pytest
import requests

import archiveis
from archiveis import api
from archiveis.api import cli


class FakeResponse:
    """A minimal stand-in for `requests.Response`."""

    def __init__(
        self, url="https://archive.md/", content=b"", headers=None, history=()
    ):
        self.url = url
        self.content = content
        self.headers = headers or {}
        self.history = list(history)
        self.status_code = 200
        self.text = ""

    def raise_for_status(self):
        return None


@pytest.fixture
def fake_site(monkeypatch):
    """Replace `requests.get` and `requests.post` and record the calls."""
    calls = {"get": [], "post": []}
    state = {
        "post_response": FakeResponse(headers={"Location": "https://archive.md/abc"})
    }
    home = FakeResponse(content=b'<input name="submitid" value="XYZ">')

    def fake_get(url, **kwargs):
        calls["get"].append((url, kwargs))
        return home

    def fake_post(url, **kwargs):
        calls["post"].append((url, kwargs))
        return state["post_response"]

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setattr(requests, "post", fake_post)
    return calls, state


@pytest.mark.unit
def test_capture_location_header(fake_site):
    calls, _ = fake_site
    assert archiveis.capture("http://www.example.com/") == "https://archive.md/abc"
    url, kwargs = calls["post"][0]
    assert url == "https://archive.md/submit/"
    assert kwargs["data"] == {
        "url": "http://www.example.com/",
        "anyway": 1,
        "submitid": "XYZ",
    }


@pytest.mark.unit
def test_capture_refresh_header(fake_site):
    _, state = fake_site
    state["post_response"] = FakeResponse(
        headers={"Refresh": "0;url=https://archive.md/r"}
    )
    assert archiveis.capture("http://www.example.com/") == "https://archive.md/r"


@pytest.mark.unit
def test_capture_history(fake_site):
    _, state = fake_site
    hop = FakeResponse(headers={"Location": "https://archive.md/h"})
    state["post_response"] = FakeResponse(history=[hop])
    assert archiveis.capture("http://www.example.com/") == "https://archive.md/h"


@pytest.mark.unit
def test_capture_no_memento(fake_site):
    _, state = fake_site
    state["post_response"] = FakeResponse()
    with pytest.raises(Exception, match="No memento"):
        archiveis.capture("http://www.example.com/")


@pytest.mark.unit
def test_capture_proxies(fake_site):
    calls, _ = fake_site
    proxies = {"https": "http://proxy.example.com:8080"}
    archiveis.capture("http://www.example.com/", proxies=proxies)
    assert calls["get"][1][1]["proxies"] == proxies
    assert calls["post"][0][1]["proxies"] == proxies


@pytest.mark.unit
def test_cli(fake_site):
    from click.testing import CliRunner

    result = CliRunner().invoke(cli, ["-ua", "tester", "http://www.example.com/"])
    assert result.exit_code == 0
    assert result.output == "https://archive.md/abc\n"
    assert api.requests is requests


@pytest.mark.live
def test_capture_live():
    """Calls archive.is for real. Run with `make test-live`."""
    archive_url = archiveis.capture("http://www.example.com/")
    assert archive_url.startswith("https://archive.")
