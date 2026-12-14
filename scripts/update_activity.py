#!/usr/bin/env python3
"""Rewrite the block between ACTIVITY markers in README.md with recent public activity.

Needs the `gh` CLI with a token (GH_TOKEN in Actions). Usage:
    python3 scripts/update_activity.py <github-user>
"""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "azizuzezo"
README = Path(__file__).resolve().parent.parent / "README.md"
LIMIT = 6


def describe(e):
    repo = e["repo"]["name"]
    if repo.lower() == f"{USER}/{USER}".lower():
        return None  # skip profile-repo housekeeping
    link = f"[{repo.split('/')[1]}](https://github.com/{repo})"
    p, t = e.get("payload", {}), e["type"]
    if t == "PushEvent":
        return f"🔨 Pushed to {link}"
    if t == "CreateEvent" and p.get("ref_type") == "repository":
        return f"✨ Created {link}"
    if t == "CreateEvent" and p.get("ref_type") == "tag":
        return f"🏷️ Tagged `{p.get('ref')}` in {link}"
    if t == "ReleaseEvent" and p.get("action") == "published":
        r = p.get("release", {})
        return f"🚀 Released [{r.get('tag_name')}]({r.get('html_url')}) of {link}"
    if t == "PullRequestEvent" and p.get("action") in ("opened", "closed"):
        pr = p.get("pull_request", {})
        verb = "Merged" if pr.get("merged") else ("Opened" if p["action"] == "opened" else None)
        return verb and f"🔀 {verb} PR [#{pr.get('number')}]({pr.get('html_url')}) in {link}"
    if t == "IssuesEvent" and p.get("action") == "opened":
        i = p.get("issue", {})
        return f"📝 Opened issue [#{i.get('number')}]({i.get('html_url')}) in {link}"
    if t == "PublicEvent":
        return f"🌍 Made {link} public"
    return None


def main():
    raw = subprocess.run(["gh", "api", f"users/{USER}/events/public?per_page=100"],
                         check=True, capture_output=True, text=True).stdout
    lines, seen = [], set()
    for e in json.loads(raw):
        text = describe(e)
        if not text or text in seen:  # collapse repeated pushes to the same repo
            continue
        seen.add(text)
        day = datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")).strftime("%d %b")
        lines.append(f"- `{day}` {text}")
        if len(lines) == LIMIT:
            break
    block = "\n".join(lines) if lines else "- Quiet week. Probably shipping something private."
    old = README.read_text()
    new = re.sub(r"(<!--ACTIVITY:START-->\n).*?(\n<!--ACTIVITY:END-->)",
                 lambda m: m.group(1) + block + m.group(2), old, flags=re.S)
    if new != old:
        README.write_text(new)
        print("README updated")
    else:
        print("no change")


if __name__ == "__main__":
    main()
