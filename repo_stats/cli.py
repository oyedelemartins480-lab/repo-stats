"""Command line entry point."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

from .api import ApiError, collect, parse_slug
from .view import render


def current_repo() -> str:
    try:
        return subprocess.run(["git", "remote", "get-url", "origin"], check=True,
                              capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError):
        raise ApiError("not inside a git repository; pass owner/name") from None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="repo-stats", description="Facts about a GitHub repository.")
    ap.add_argument("repos", nargs="*", help="owner/name or a GitHub URL (default: the current folder's repo)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    code = 0
    for i, text in enumerate(a.repos or [None]):
        try:
            data = collect(parse_slug(text or current_repo()))
        except ApiError as err:
            print(f"repo-stats: {text or 'here'}: {err}", file=sys.stderr)
            code = 1
            continue
        if a.json:
            print(json.dumps(data, indent=2))
        else:
            print(("\n" if i else "") + render(data))
    return code


if __name__ == "__main__":
    sys.exit(main())
