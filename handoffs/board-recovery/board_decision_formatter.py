"""Deterministic board-recovery decision formatter (default board).

Relay, not invent: every decision line the formatter emits is derived from
structured ``public_report`` JSON comments recorded on kanban cards by the
card owner. Free-text comments are never evaluated. The board is opened
read-only (sqlite ``mode=ro``) and is never mutated here — no writes, no
cron triggers, no external services, no subprocesses.

Owner comment contract (see owner-comment-contract.md in this directory):
a comment authored by the card owner whose body is exactly
``{"public_report": {...}}``. Among those records the latest by real
(integer) comment ID governs. A newer malformed or ambiguous record never
revives an older question. With no record at all, the card owner is named
and asked to record the missing input.

Output line shapes (byte-exact, fixed by unanswered-question-fixture.json):

  Question N — <card>: <fact> <blocker> ‘<question>’ (comment <id>).
      A: <a> B: <b> Recommended: <recommendation>
  No user action — <card>: <decision> <next> (comment <id>)
  <owner> must record the missing-input question; no question relayed.
  <owner> must record a corrected decision. (comment <id>)

Snapshot summary line is byte-compatible with board_recovery_check.py:
  @datatradr-pm — Four-hour board recovery check (default board).
      running: N (ids); ready: N (ids); blocked: N (ids); triage: N (ids)
(card order matches ``hermes kanban list``: priority DESC, created_at ASC,
with card id as a deterministic tiebreaker; unexpected card IDs fail closed).

Receipt compatibility: write_receipt() uses the same atomic
timestamped-``.txt`` scheme and ``main()`` prints the same
"Script execution receipt: <path>" trailer as the existing script.

Entry point:
  python3 board_decision_formatter.py [--db PATH] [--receipt-dir DIR] [--header STR]

Note on WAL: the kanban DB uses WAL mode. A mode=ro open may create the
SQLite coordination files ``kanban.db-shm`` and a 0-byte ``kanban.db-wal``
next to the database (read coordination only — the WAL stays empty, so no
frame is ever written; the existing script's CLI calls open read-write and
are strictly more invasive). If a crashed writer leaves a non-empty -wal
without -shm, the read fails and the run fail-closes with "Board read
incomplete ... take no action." — never a partial report.
"""

import argparse
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile

__all__ = [
    "STATUSES",
    "DECISION_STATUSES",
    "QUESTION_FIELDS",
    "DECIDED_FIELDS",
    "SNAPSHOT_HEADER",
    "DEFAULT_RECEIPT_DIR",
    "default_board_db_path",
    "connect_readonly",
    "snapshot",
    "format_snapshot_line",
    "resolve_owner",
    "parse_comment_body",
    "evaluate_card",
    "format_line",
    "format_cards",
    "decision_lines",
    "build_report",
    "write_receipt",
    "main",
]

# Statuses in the snapshot summary line, in output order (matches the
# existing board_recovery_check.py loop).
STATUSES = ("running", "ready", "blocked", "triage")

# Cards in these statuses carry decisions and get decision lines
# (blocked first, then triage — the order the recovery report reads).
DECISION_STATUSES = ("blocked", "triage")

# public_report field contracts, per state. Keys are compared as exact sets:
# a record with missing fields, cross-state fields or unknown keys is
# malformed, never partially interpreted.
QUESTION_FIELDS = ("fact", "blocker", "question", "a", "b", "recommendation")
DECIDED_FIELDS = ("decision", "next")

# Same header the existing script prints (cadence label is BA's wiring
# concern; override with --header / the header= parameter).
SNAPSHOT_HEADER = "@datatradr-pm — Four-hour board recovery check (default board). "

DEFAULT_RECEIPT_DIR = Path("/home/bwa/workspace/BWA_Team/handoffs/board-recovery")

# Card ID shape, same guard as board_recovery_check.py (fail closed on
# anything else).
CARD_ID_RE = re.compile(r"t_[0-9a-f]+")

# `hermes kanban list` default ordering, plus id as deterministic tiebreaker.
TASK_ORDER_SQL = "ORDER BY priority DESC, created_at ASC, id ASC"


def default_board_db_path():
    """Path of the default board's kanban.db.

    Mirrors hermes_cli.kanban_db.kanban_db_path('default') without importing
    the Hermes package: HERMES_KANBAN_DB pins it directly; otherwise the
    shared root (~/.hermes, or HERMES_HOME with a profiles/<name> suffix
    stripped) plus ``kanban.db``.
    """
    override = os.environ.get("HERMES_KANBAN_DB", "").strip()
    if override:
        return Path(override).expanduser()
    root = Path.home() / ".hermes"
    env_home = os.environ.get("HERMES_HOME", "").strip()
    if env_home:
        env_path = Path(env_home).expanduser()
        try:
            env_path.resolve().relative_to(root.resolve())
            return root / "kanban.db"
        except ValueError:
            pass
        if env_path.parent.name == "profiles":
            root = env_path.parent.parent
        else:
            root = env_path
    return root / "kanban.db"


def _resolve_db(db_path):
    if db_path is None:
        return default_board_db_path()
    return Path(db_path).expanduser()


def connect_readonly(db_path):
    """Open the kanban DB strictly read-only (sqlite mode=ro)."""
    path = _resolve_db(db_path)
    if not path.is_absolute():
        path = Path.cwd() / path
    uri = path.resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def _snapshot_with(cur):
    out = {}
    for status in STATUSES:
        ids = [
            row[0]
            for row in cur.execute(
                f"SELECT id FROM tasks WHERE status = ? {TASK_ORDER_SQL}", (status,)
            )
        ]
        for card_id in ids:
            if not CARD_ID_RE.fullmatch(card_id):
                raise ValueError("Unexpected card ID; take no action")
        out[status] = ids
    return out


def snapshot(db_path=None):
    """Read-only default board snapshot: {status: [card ids]}."""
    con = connect_readonly(db_path)
    try:
        return _snapshot_with(con.cursor())
    finally:
        con.close()


def format_snapshot_line(status_map, header=SNAPSHOT_HEADER):
    """Format the snapshot summary line (board_recovery_check.py compatible)."""
    segments = []
    for status in STATUSES:
        ids = status_map.get(status, [])
        segments.append(f"{status}: {len(ids)} ({', '.join(ids) or 'none'})")
    return header + "; ".join(segments)


def resolve_owner(assignee, created_by):
    """The card owner: assignee first, created_by as fallback.

    Raises ValueError when neither is usable — the report fail-closes
    rather than naming a made-up owner.
    """
    for candidate in (assignee, created_by):
        if candidate is not None and str(candidate).strip():
            return str(candidate).strip()
    raise ValueError("Card owner cannot be resolved (no assignee, no creator); take no action")


def parse_comment_body(body):
    """Classify a comment body.

    Returns (kind, report): kind is 'not_a_record' for anything that is not
    an attempted JSON record (plain prose is never evaluated), 'question' or
    'decided' for a valid public_report record, and 'malformed' for a
    record attempt that does not satisfy the contract (invalid JSON, wrong
    wrapper, unknown state, missing/non-string/empty fields, cross-state or
    unknown keys).
    """
    text = body if isinstance(body, str) else ""
    if not text.strip().startswith("{"):
        return "not_a_record", None
    try:
        obj = json.loads(text)
    except ValueError:
        return "malformed", None
    if not isinstance(obj, dict) or set(obj.keys()) != {"public_report"}:
        return "malformed", None
    report = obj["public_report"]
    if not isinstance(report, dict):
        return "malformed", None
    state = report.get("state")
    if state == "question":
        allowed = QUESTION_FIELDS
    elif state == "decided":
        allowed = DECIDED_FIELDS
    else:
        return "malformed", None
    if set(report.keys()) != set(allowed) | {"state"}:
        return "malformed", None
    for field in allowed:
        value = report[field]
        if not isinstance(value, str) or not value.strip():
            return "malformed", None
    return state, report


def _comment_id(comment):
    try:
        return int(comment["id"])
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"Unusable comment id {comment.get('id')!r}; take no action")


def evaluate_card(owner, comments):
    """Evaluate one card's comments against the owner comment contract.

    Only comments authored by the card owner whose body opens a JSON object
    count as record attempts. The latest attempt by real (integer) comment
    ID governs; it is classified as question / decided / malformed. With no
    attempts the card is 'missing'. A malformed newer record never falls
    back to an older question.
    """
    candidates = []
    for comment in comments:
        cid = _comment_id(comment)
        body = comment.get("body")
        body = body if isinstance(body, str) else ""
        if comment.get("author") == owner and body.strip().startswith("{"):
            candidates.append((cid, body))
    if not candidates:
        return {"kind": "missing", "report": None, "comment_id": None}
    latest_cid, latest_body = max(candidates, key=lambda pair: pair[0])
    kind, report = parse_comment_body(latest_body)
    return {"kind": kind, "report": report, "comment_id": latest_cid}


def format_line(evaluation, label, owner, question_number):
    """Render one decision line. Shapes are fixed by the acceptance fixture."""
    kind = evaluation["kind"]
    if kind == "question":
        report = evaluation["report"]
        return (
            f"Question {question_number} — {label}: "
            f"{report['fact']} {report['blocker']} "
            f"\N{LEFT SINGLE QUOTATION MARK}{report['question']}\N{RIGHT SINGLE QUOTATION MARK} "
            f"(comment {evaluation['comment_id']}). "
            f"A: {report['a']} B: {report['b']} Recommended: {report['recommendation']}"
        )
    if kind == "decided":
        report = evaluation["report"]
        return (
            f"No user action — {label}: "
            f"{report['decision']} {report['next']} (comment {evaluation['comment_id']})"
        )
    if kind == "malformed":
        return f"{owner} must record a corrected decision. (comment {evaluation['comment_id']})"
    return f"{owner} must record the missing-input question; no question relayed."


def format_cards(cards):
    """Format decision lines for cards: [{'label', 'owner', 'comments'}].

    Question lines are numbered 1..N in card order; decided, malformed and
    missing lines do not consume a number.
    """
    lines = []
    number = 0
    for card in cards:
        owner = card["owner"]
        evaluation = evaluate_card(owner, card["comments"])
        if evaluation["kind"] == "question":
            number += 1
        lines.append(format_line(evaluation, card["label"], owner, number))
    return lines


def _decision_lines_with(cur):
    lines = []
    number = 0
    for status in DECISION_STATUSES:
        rows = cur.execute(
            f"SELECT id, assignee, created_by FROM tasks WHERE status = ? {TASK_ORDER_SQL}",
            (status,),
        ).fetchall()
        for card_id, assignee, created_by in rows:
            if not CARD_ID_RE.fullmatch(card_id):
                raise ValueError("Unexpected card ID; take no action")
            owner = resolve_owner(assignee, created_by)
            comments = [
                {"id": cid, "author": author, "body": body}
                for cid, author, body in cur.execute(
                    "SELECT id, author, body FROM task_comments WHERE task_id = ? ORDER BY id",
                    (card_id,),
                )
            ]
            evaluation = evaluate_card(owner, comments)
            if evaluation["kind"] == "question":
                number += 1
            lines.append(format_line(evaluation, card_id, owner, number))
    return lines


def decision_lines(db_path=None):
    """Decision lines for every blocked and triage card (read-only)."""
    con = connect_readonly(db_path)
    try:
        return _decision_lines_with(con.cursor())
    finally:
        con.close()


def build_report(db_path=None, header=SNAPSHOT_HEADER):
    """Full report text: snapshot summary line + decision lines."""
    con = connect_readonly(db_path)
    try:
        cur = con.cursor()
        lines = [format_snapshot_line(_snapshot_with(cur), header)]
        lines.extend(_decision_lines_with(cur))
    finally:
        con.close()
    return "\n".join(lines) + "\n"


def write_receipt(text, directory=DEFAULT_RECEIPT_DIR):
    """Write a receipt file atomically, board_recovery_check.py-compatible.

    Filename: UTC timestamp %Y%m%dT%H%M%S.%fZ + .txt; content is exactly
    ``text``.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    with NamedTemporaryFile(
        mode="w", dir=directory, delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(text)
    receipt = directory / f"{stamp}.txt"
    Path(tmp.name).replace(receipt)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Deterministic board-recovery decision formatter (read-only)."
    )
    parser.add_argument(
        "--db",
        default=None,
        help="kanban.db path (default: the default board, HERMES_KANBAN_DB overrides)",
    )
    parser.add_argument(
        "--receipt-dir",
        default=str(DEFAULT_RECEIPT_DIR),
        help="directory for the execution receipt .txt file",
    )
    parser.add_argument(
        "--header",
        default=SNAPSHOT_HEADER,
        help="snapshot summary line header (default matches board_recovery_check.py)",
    )
    args = parser.parse_args(argv)

    buf = StringIO()
    code = 0
    try:
        buf.write(build_report(args.db, header=args.header))
    except Exception as exc:  # fail closed: no partial report, no action
        buf.write(f"Board read incomplete ({type(exc).__name__}); take no action.\n")
        code = 1
    text = buf.getvalue()
    receipt = write_receipt(text, args.receipt_dir)
    print(text, end="")
    print("Script execution receipt:", receipt)
    return code


if __name__ == "__main__":
    sys.exit(main())
