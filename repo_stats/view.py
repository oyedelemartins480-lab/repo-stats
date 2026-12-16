"""Turn the collected facts into text."""
from __future__ import annotations

from datetime import datetime, timezone

BAR = 40


def ago(stamp: str | None, now: datetime) -> str:
    if not stamp:
        return "never"
    days = (now - datetime.fromisoformat(stamp.replace("Z", "+00:00"))).days
    if days < 1:
        return "today"
    for size, unit in ((365, "year"), (30, "month"), (7, "week"), (1, "day")):
        if days >= size:
            n = days // size
            return f"{n} {unit}{'s' if n > 1 else ''} ago"
    raise AssertionError


def checks(data: dict) -> list[tuple[str, bool]]:
    files = data["files"]
    return [
        ("description", bool(data["repo"].get("description"))),
        ("topics", bool(data["repo"].get("topics"))),
        ("readme", any(f.startswith("readme") for f in files)),
        ("licence", any(f.startswith(("license", "licence", "copying")) for f in files)),
        ("tests", any(f in ("test", "tests", "spec", "__tests__") for f in files)),
        ("ci", ".github" in files or ".gitlab-ci.yml" in files),
    ]


def render(data: dict, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    r = data["repo"]
    out = [r["full_name"]]
    if r.get("description"):
        out.append(r["description"])
    out.append("")
    # GitHub counts pull requests as issues, so take them back out.
    issues = max(0, r["open_issues_count"] - data["open_prs"])
    for label, value in (
        ("stars", f"{r['stargazers_count']:,}"), ("forks", f"{r['forks_count']:,}"),
        ("open issues", f"{issues:,}"), ("open PRs", f"{data['open_prs']:,}"),
        ("commits", f"{data['commits']:,}"), ("contributors", f"{data['contributors']:,}"),
        ("created", ago(r["created_at"], now)), ("last commit", ago(data["last_commit"], now)),
    ):
        out.append(f"  {label:<14}{value}")

    total = sum(data["languages"].values())
    if total:
        out.append("")
        ranked = sorted(data["languages"].items(), key=lambda kv: -kv[1])
        for name, size in ranked[:5]:
            share = size / total
            out.append(f"  {name:<14}{'█' * max(1, round(share * BAR)):<{BAR}} {share:6.1%}")

    results = checks(data)
    missing = [name for name, ok in results if not ok]
    out.append("")
    out.append(f"  Basics {len(results) - len(missing)}/{len(results)}" + (f", missing: {', '.join(missing)}" if missing else ""))
    return "\n".join(out)
