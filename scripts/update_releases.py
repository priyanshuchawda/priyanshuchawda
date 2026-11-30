"""Refresh only the README's public-release block; standard library only."""
import datetime as dt
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

OWNER = "priyanshuchawda"
PROJECTS = {
    "screen-recorder": "ScreenRecorder",
    "codeaudit": "CodeAudit MCP",
    "google-health-mcp": "Google Health MCP",
    "agentops-flight-deck-submission": "AgentOps Flight Deck",
    "long-context-coding-benchmark": "Long-context coding benchmark",
    "proofpilot-ai": "ProofPilot AI",
}
START = "<!-- releases:start -->"
END = "<!-- releases:end -->"
README = Path(__file__).resolve().parents[1] / "README.md"


def latest(repo):
    # Public unauthenticated request: never pass account tokens or private data.
    url = f"https://api.github.com/repos/{OWNER}/{repo}/releases/latest"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "engineering-workbench-profile",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def release_line(repo, release):
    if not release or release.get("draft") or release.get("prerelease"):
        return None
    tag = release["tag_name"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+/-]{0,99}", tag):
        raise ValueError("Unexpected release tag format")
    date = dt.datetime.fromisoformat(
        release["published_at"].replace("Z", "+00:00")
    ).date()
    link = f"https://github.com/{OWNER}/{repo}/releases/tag/{quote(tag, safe='')}"
    return f"- **{PROJECTS[repo]}** — [\x60{tag}\x60]({link}) · {date}"


def replace_block(text, lines):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("Expected exactly one pair of release markers")
    before, remainder = text.split(START)
    _, after = remainder.split(END)
    body = "\n".join(lines) or "No stable GitHub releases in the selected projects."
    return f"{before}{START}\n{body}\n{END}{after}"


def self_test():
    fixture = {"tag_name": "v1.2.3", "published_at": "2026-11-29T10:00:00Z"}
    line = release_line("screen-recorder", fixture)
    assert "v1.2.3" in line and "2026-11-29" in line
    assert release_line("screen-recorder", None) is None
    assert release_line("screen-recorder", {**fixture, "draft": True}) is None
    assert release_line("screen-recorder", {**fixture, "prerelease": True}) is None
    original = f"header\n{START}\nold\n{END}\nfooter\n"
    result = replace_block(original, [line])
    assert result.startswith("header\n") and result.endswith("\nfooter\n")
    assert replace_block(result, [line]) == result
    for invalid in ("no markers", f"{START}{START}{END}", f"{END}{START}"):
        try:
            replace_block(invalid, [line])
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid markers were accepted")
    try:
        release_line("screen-recorder", {**fixture, "tag_name": "<script>"})
    except ValueError:
        pass
    else:
        raise AssertionError("Unsafe tag accepted")
    print("Release updater self-tests passed.")


def main():
    # Fetch every selected project before writing; transient errors leave README untouched.
    lines = [line for repo in PROJECTS if (line := release_line(repo, latest(repo)))]
    original = README.read_text(encoding="utf-8")
    updated = replace_block(original, lines)
    if updated != original:
        README.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("Usage: update_releases.py [--self-test]")
