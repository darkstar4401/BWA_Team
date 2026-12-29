#!/usr/bin/env python3
"""Kanban board snapshot — run every 4 hours by cron.

Exports the board's task source (tasks, links, comments — not events or
attachment blobs) from the live Kanban DB read-only, scans it for
secret-like strings, and commits it to the `kanban/board-state` branch of
BWA_Team only when the content actually changed. Never touches main or
any PR branch, so snapshots never enter a release. One mechanical writer
(no agent session).
"""
import datetime
import json
import pathlib
import re
import sqlite3
import subprocess
import sys

DB_PATH = pathlib.Path("/home/bwa/.hermes/kanban/boards/bwa-rb01/kanban.db")
DB = DB_PATH.as_uri() + "?mode=ro"
WT = pathlib.Path("/home/bwa/workspace/BWA_Team-kanban-snapshots")
OUT = WT / "kanban"
BRANCH = "kanban/board-state"
SECRET_PATTERNS = [
    re.compile(p) for p in (
        r"sk-[A-Za-z0-9]{16,}",
        r"AKIA[0-9A-Z]{16}",
        r"ghp_[A-Za-z0-9]{30,}",
        r"github_pat_[A-Za-z0-9_]{30,}",
        r"xox[baprs]-[A-Za-z0-9-]{10,}",
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"Bearer\s+[A-Za-z0-9._-]{24,}",
    )
]


def rows(conn, sql):
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql)]


def git(*args, check=True):
    return subprocess.run(
        ["git", "-C", str(WT), *args], check=check, capture_output=True, text=True
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB, uri=True)
    data = {
        "tasks.json": rows(
            conn,
            "select id,title,status,assignee,priority,completion_contract,"
            "created_by,created_at,started_at,completed_at,body "
            "from tasks order by id",
        ),
        "links.json": rows(
            conn,
            "select parent_id,child_id from task_links order by parent_id,child_id",
        ),
        "comments.json": rows(
            conn,
            "select id,task_id,author,created_at,body from task_comments order by id",
        ),
    }
    blob = json.dumps(data, ensure_ascii=True)
    hits = sorted(
        {m.group(0)[:14] + "..." for rx in SECRET_PATTERNS for m in rx.finditer(blob)}
    )
    if hits:
        print("SECRET-LIKE MATCHES — snapshot aborted, nothing committed:", hits)
        sys.exit(1)

    for name, payload in data.items():
        (OUT / name).write_text(
            json.dumps(payload, ensure_ascii=True, indent=1) + "\n"
        )

    git("add", "-A", "kanban", "scripts")
    changed = git(
        "diff", "--cached", "--quiet", "--", "kanban/tasks.json",
        "kanban/links.json", "kanban/comments.json", check=False,
    )
    if changed.returncode == 0:
        git("reset", "--", "kanban/manifest.json", check=False)
        subprocess.run(
            ["git", "-C", str(WT), "checkout", "--", "kanban/manifest.json"],
            capture_output=True,
        )
        print("no board changes since last snapshot")
        return

    manifest = {
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "counts": {k: len(v) for k, v in data.items()},
        "source_db": str(DB_PATH),
        "branch": BRANCH,
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    )
    git("add", "-A", "kanban")
    c = manifest["counts"]
    git("commit", "-m",
        f"kanban snapshot {manifest['generated_at']} — "
        f"tasks {c['tasks.json']}, links {c['links.json']}, comments {c['comments.json']}")
    push = git("push", "origin", BRANCH, check=False)
    if push.returncode != 0:
        print("committed locally; push failed:", push.stderr.strip()[:300])
        sys.exit(2)
    print("snapshot committed and pushed:", git("rev-parse", "--short", "HEAD").stdout.strip())


if __name__ == "__main__":
    main()
