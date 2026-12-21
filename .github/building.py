"""Refresh only the marked block with a recent public project change."""
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import subprocess

OWNER = "MohitXCode"


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path]))


def latest():
    candidates = []
    repos = api(f"users/{OWNER}/repos?type=owner&sort=pushed&per_page=100")
    for repo in repos:
        name = repo["name"]
        if (repo["private"] or repo["fork"] or repo["archived"] or not repo["size"]
                or name.lower() == OWNER.lower()):
            continue
        if candidates and repo["pushed_at"] < max(candidates)[0]:
            continue
        commits = api(f"repos/{OWNER}/{name}/commits?author={OWNER}&per_page=50")
        for item in commits:
            if len(item["parents"]) > 1 or (item.get("author") or {}).get("login") != OWNER:
                continue
            commit = item["commit"]
            title = commit["message"].partition("\n")[0].strip()
            if not title or re.match(r"^(merge|chore|ci|docs|build|style|release|bump|wip|update readme)\b", title, re.I):
                continue
            title = re.sub(r"^(feat|fix|perf|refactor|test)(\([^)]*\))?!?:\s*", "", title, flags=re.I)
            if title:
                candidates.append((commit["committer"]["date"], name, item["sha"], title))
                break
    return max(candidates)


def update():
    stamp, name, sha, title = latest()
    age = max(0, (datetime.now(timezone.utc).date() - datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()).days)
    when = ["today", "yesterday"][age] if age < 2 else f"{age} days ago"
    label = "Currently building" if age < 14 else "Latest project update"
    title = title[:1].upper() + title[1:]
    if len(title) > 50:
        first = title.rsplit(" and ", 1)[0]
        title = first if 32 <= len(first) <= 50 else title[:49].rsplit(" ", 1)[0].rstrip(",. ") + "…"
    url = f"https://github.com/{OWNER}/{name}"
    # Encode markup before inserting an external commit subject into the README.
    safe_title = re.sub(r"[*_`~\[\]\\]", lambda m: f"&#{ord(m[0])};", escape(title))
    row = (f'<p><img src="./assets/pulse.svg" width="16" height="16" alt="" align="absmiddle" /> '
           f'<strong>{label}</strong> · <a href="{url}">{escape(name)}</a> · '
           f'<a href="{url}/commit/{sha}" title="{escape(stamp)}">{safe_title}</a> · {when}</p>')
    path = Path("README.md")
    before, start, rest = path.read_text(encoding="utf8").partition("<!-- building:start -->")
    _, end, after = rest.partition("<!-- building:end -->")
    if not start or not end:
        raise ValueError("Missing project update markers")
    path.write_text(before + start + "\n" + row + "\n" + end + after, encoding="utf8")


if __name__ == "__main__":
    update()
