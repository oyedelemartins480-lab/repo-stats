import io
import urllib.error
from datetime import datetime, timezone

import pytest

from repo_stats.api import ApiError, _last_page, collect, count, get, parse_slug
from repo_stats.view import ago, render

NOW = datetime(2026, 12, 16, tzinfo=timezone.utc)


@pytest.mark.parametrize("text", [
    "pallets/flask", "https://github.com/pallets/flask", "https://github.com/pallets/flask.git\n",
    "git@github.com:pallets/flask.git", "https://github.com/pallets/flask/issues/12",
])
def test_slug_forms(text):
    assert parse_slug(text) == "pallets/flask"


def test_bad_slug():
    with pytest.raises(ApiError):
        parse_slug("flask")


def test_counting_uses_the_link_header():
    link = '<https://api.github.com/x?per_page=1&page=2>; rel="next", <https://api.github.com/x?per_page=1&page=4821>; rel="last"'
    assert _last_page(link) == 4821
    assert count("/x", lambda p: ([1], {"Link": link})) == 4821
    assert count("/x", lambda p: ([], {})) == 0


def fake(path):
    if path.endswith("/languages"):
        return {"Python": 750, "HTML": 250}, {}
    if "/commits" in path:
        return [{"commit": {"committer": {"date": "2026-12-01T00:00:00Z"}}}], {}
    if "/contributors" in path or "/pulls" in path:
        return [1], {}
    if path.endswith("/contents"):
        return [{"name": "README.md"}, {"name": "LICENSE"}, {"name": "tests"}], {}
    return {"full_name": "a/b", "description": "Hi", "topics": [], "stargazers_count": 1234, "forks_count": 2,
            "open_issues_count": 5, "created_at": "2024-12-01T00:00:00Z"}, {}


def test_report():
    text = render(collect("a/b", fake), NOW)
    assert "1,234" in text and "75.0%" in text
    assert "open issues   4" in text  # five minus the one pull request
    assert "Basics 4/6, missing: topics, ci" in text
    assert "2 years ago" in text and "2 weeks ago" in text


def test_empty_repository():
    data = collect("a/b", fake) | {"languages": {}, "commits": 0, "last_commit": None, "files": []}
    assert "never" in render(data, NOW)


@pytest.mark.parametrize("stamp, text", [("2026-12-16T00:00:00Z", "today"), ("2026-12-15T00:00:00Z", "1 day ago"), (None, "never")])
def test_ago(stamp, text):
    assert ago(stamp, NOW) == text


@pytest.mark.parametrize("code, headers, message", [
    (404, {}, "not found"), (500, {}, "500"),
    (403, {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1800000000"}, "rate limit"),
])
def test_http_errors_are_explained(code, headers, message):
    def boom(*a, **k):
        raise urllib.error.HTTPError("u", code, "m", headers, io.BytesIO())
    with pytest.raises(ApiError, match=message):
        get("/x", boom)


def test_ssh_url_remotes():
    assert parse_slug("ssh://git@github.com/pallets/flask.git") == "pallets/flask"
