"""A very small GitHub client."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com"


class ApiError(Exception):
    pass


def parse_slug(text: str) -> str:
    """Accept owner/name, a web address or a git remote."""
    m = re.fullmatch(r"(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?(?:/.*)?", text.strip())
    if not m:
        raise ApiError(f"'{text}' does not look like owner/name")
    return f"{m.group(1)}/{m.group(2)}"


def _last_page(link: str | None) -> int | None:
    m = re.search(r'[?&]page=(\d+)[^>]*>; rel="last"', link or "")
    return int(m.group(1)) if m else None


def get(path: str, opener=urllib.request.urlopen) -> tuple[object, dict]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "repo-stats"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with opener(urllib.request.Request(API + path, headers=headers), timeout=15) as res:
            body = res.read()
            return json.loads(body) if body else [], dict(res.headers)
    except urllib.error.HTTPError as err:
        if err.code == 404:
            raise ApiError("not found (it may be private; set GITHUB_TOKEN)") from err
        if err.code == 409:  # GitHub's answer for a repository with no commits
            return [], {}
        if err.code in (403, 429) and err.headers.get("X-RateLimit-Remaining") == "0":
            reset = datetime.fromtimestamp(int(err.headers["X-RateLimit-Reset"]), timezone.utc).astimezone()
            raise ApiError(f"rate limit reached, try again at {reset:%H:%M} or set GITHUB_TOKEN") from err
        raise ApiError(f"GitHub answered {err.code}") from err
    except (urllib.error.URLError, TimeoutError) as err:
        raise ApiError(f"could not reach GitHub ({getattr(err, 'reason', err)})") from err


def count(path: str, fetch=get) -> int:
    """Count a list without downloading it: ask for pages of one, read the last page number."""
    items, headers = fetch(f"{path}{'&' if '?' in path else '?'}per_page=1")
    link = next((v for k, v in headers.items() if k.lower() == "link"), None)
    return _last_page(link) or len(items)


def collect(slug: str, fetch=get) -> dict:
    repo, _ = fetch(f"/repos/{slug}")
    languages, _ = fetch(f"/repos/{slug}/languages")
    commits, _ = fetch(f"/repos/{slug}/commits?per_page=1")
    files, _ = fetch(f"/repos/{slug}/contents")
    return {
        "repo": repo,
        "languages": languages,
        "commits": count(f"/repos/{slug}/commits", fetch),
        "contributors": count(f"/repos/{slug}/contributors", fetch),
        "open_prs": count(f"/repos/{slug}/pulls?state=open", fetch),
        "last_commit": commits[0]["commit"]["committer"]["date"] if commits else None,
        "files": [f["name"].lower() for f in files],
    }
