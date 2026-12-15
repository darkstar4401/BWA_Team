"""Read-only TODO-aging and repeated-rate-limit monitor (default board).

Additive to ``board_decision_formatter.py``: emits the two signals the
four-hour board recovery check omits, as additional report lines. The board
is opened read-only (sqlite ``mode=ro``) and never mutated here — no writes,
no provider calls, no dispatcher/scheduler changes, no auto-block or
reassignment. The only disk writes are execution receipt ``.txt`` files under
the configured receipt directory (and none at all with ``--dry-run``).

Signals:

1. TODO dwell aging — for every card currently in ``todo``, reconstruct the
   *current uninterrupted* todo interval from status-transition evidence in
   ``task_events`` (never from ``tasks.created_at``). Boundaries are on a
   fixed UTC clock: under 24h the card is silent (23:59:59 stays silent); at
   >=24h the owner is asked to record the wait reason; at >=48h an owner
   disposition supersedes the wait-reason request.

   Entry kind is one of: ``re-entry`` (re-entered todo from another status),
   ``birth`` (born in todo via a ``created`` event with status=todo), or
   ``unknown`` (the latest entry cannot be confirmed, e.g. intervening work
   with no later confirmed todo transition — reported as unknown, never a
   creation-age interval). Being born in todo is NOT an implicit hold: an
   explicit ``hold`` requires separate evidence, a ``dependency_wait`` event
   (whose reason is surfaced). ``dependency_wait`` holds the card *in* todo,
   so it is hold evidence, not a transition that breaks continuity.

2. Rate-limit alerts — consecutive ``outcome='rate_limited'`` runs on the
   same ``(task, profile)``. The dispatcher deliberately exempts
   ``rate_limited`` from its own ``failure_limit`` breaker
   (kanban_db_dispatch.py), so this detector is additive, not a duplicate.
   An alert triggers at the 3rd consecutive rate-limited run (two consecutive
   runs stay silent). Two independent pieces of state are kept separate:

   * the *consecutive count* resets on an intervening other outcome for that
     task (blocked / reclaimed / timed_out / crashed / completed / ...) or a
     profile change — an unrelated task never resets it, and a legitimate
     (e.g. zero-tool) completion is an ordinary outcome, never a rate limit;
   * a *triggered alert* is cleared only by a ``completed`` outcome (any
     profile — reassignment alone is not progress). Blocked/reclaimed reset
     the count but leave the alert unresolved.

   Cleared alerts are reported as ``historical``; unresolved ones as
   ``active`` — a resolved streak is never re-alerted as active on a later
   tick.

Entry point:
    python3 board_monitor.py [--db PATH] [--receipt-dir DIR]
                            [--now EPOCH] [--dry-run]

``--now`` pins the UTC clock (epoch seconds) for deterministic replay;
``--dry-run`` prints the report without writing a receipt.

Note on WAL: identical to board_decision_formatter.py — a mode=ro open may
create ``kanban.db-shm`` and a 0-byte ``kanban.db-wal`` (read coordination
only). A crashed writer leaving a non-empty ``-wal`` without ``-shm`` makes
the read fail and the run fail-closes with ``Board read incomplete ...; take
no action.`` — never a partial report.
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile

__all__ = [
    "TODO_WARN_SECONDS",
    "TODO_DISPOSE_SECONDS",
    "RATE_LIMIT_OUTCOME",
    "RATE_LIMIT_THRESHOLD",
    "DEFAULT_RECEIPT_DIR",
    "default_board_db_path",
    "connect_readonly",
    "transition_status",
    "todo_interval",
    "todo_bucket",
    "format_age",
    "format_timestamp",
    "format_todo_line",
    "rate_limit_alerts",
    "format_alert_line",
    "resolve_owner",
    "build_monitor_report",
    "write_receipt",
    "main",
]

TODO_WARN_SECONDS = 24 * 3600       # >= 24h: request the wait reason
TODO_DISPOSE_SECONDS = 48 * 3600    # >= 48h: owner disposition supersedes
RATE_LIMIT_OUTCOME = "rate_limited"
RATE_LIMIT_THRESHOLD = 3

DEFAULT_RECEIPT_DIR = Path("/home/bwa/workspace/BWA_Team/handoffs/board-recovery")

TODO_SECTION = "TODO aging (default board):"
ALERT_SECTION = "Rate-limit alerts (default board):"

# Sentinel for a transition whose target status we cannot derive.
_UNKNOWN = object()

# Kinds whose target status is fixed by the event kind itself (no status field).
_KIND_STATUS = {
    "blocked": "blocked",
    "completed": "done",
    "archived": "archived",
    "triaged": "triage",
    "review_requested": "review",
    # Decompose flips the root card back to ``todo`` in the same transaction
    # that emits the ``decomposed`` event (kanban_db_graph.py: sets
    # status='todo' on the root, then appends the event). The event payload
    # carries child_ids + root_assignee, never a status field, so it is a
    # fixed-status kind, not a payload-status kind.
    "decomposed": "todo",
}

# Kinds that carry an explicit target status in payload.status (unblocked may
# also fall back to payload.resume_status).
_STATUS_PAYLOAD_KINDS = ("created", "status", "promoted", "unblocked",
                         "changes_requested")

# Kinds that may move the card out of / back into ``todo`` but do not declare
# the resulting status. They break todo-continuity to ``unknown`` so a stale
# interval is never asserted with confidence. ``dependency_wait`` is excluded:
# it holds a card *in* todo (hold evidence, handled separately).
_AMBIGUOUS_KINDS = frozenset({
    "claimed", "spawned", "reclaimed", "gave_up", "timed_out", "rate_limited",
    "crashed", "worker_lost", "spawn_failed", "promoted_manual",
    "respawn_guarded", "protocol_violation", "terminal_worker_reaped",
    "completion_blocked_empty_result", "completion_blocked_hallucination",
    "claim_rejected", "skipped_nonspawnable",
})


def default_board_db_path():
    """Path of the default board's kanban.db (mirrors the formatter's logic)."""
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


def resolve_owner(assignee, created_by):
    """The card owner: assignee first, created_by as fallback (fail closed)."""
    for candidate in (assignee, created_by):
        if candidate is not None and str(candidate).strip():
            return str(candidate).strip()
    raise ValueError("Card owner cannot be resolved (no assignee, no creator); take no action")


def _now_epoch():
    return int(datetime.now(timezone.utc).timestamp())


def _parse_payload(payload):
    if payload is None or payload == "null":
        return None
    try:
        return json.loads(payload)
    except (ValueError, TypeError):
        return None


def _dependency_reason(payload):
    if isinstance(payload, dict):
        reason = payload.get("reason")
        if isinstance(reason, str) and reason.strip():
            return reason.strip()
    return None


def transition_status(kind, payload):
    """Derive the target board status of an event.

    Returns a status string for a confirmed transition, ``None`` when the
    event does not change board status, and the ``_UNKNOWN`` sentinel when the
    event may change status but its target cannot be derived.
    """
    if kind in _KIND_STATUS:
        return _KIND_STATUS[kind]
    if kind in _AMBIGUOUS_KINDS:
        return _UNKNOWN
    if kind in _STATUS_PAYLOAD_KINDS:
        payload = payload if isinstance(payload, dict) else {}
        status = payload.get("status")
        if kind == "unblocked" and not status:
            status = payload.get("resume_status")
        if isinstance(status, str) and status.strip():
            return status.strip()
        return _UNKNOWN
    return None


def todo_interval(events, current_status, now_epoch):
    """The current uninterrupted todo interval for one card.

    ``events`` is an iterable of ``{id, kind, created_at, payload}`` in id
    order. ``current_status`` is the card's current board status. Returns a
    dict ``{age_seconds, entry_event_id, entry_epoch, kind, hold_reason,
    hold_event_id}`` where ``kind`` is ``'hold'`` (explicit dependency_wait
    evidence within the current spell), ``'re-entry'``, ``'birth'`` (born in
    todo), or ``'unknown'`` (entry cannot be confirmed). Returns ``None`` for a
    non-todo card. ``age_seconds`` is ``None`` when unknown — never zero and
    never creation age.

    Hold evidence is scoped to the *current* todo spell: a ``dependency_wait``
    is honored only when it occurs at or after the current entry event while
    still in todo, and is cleared by an exit to another status or an ambiguous
    event, so a hold predating an exit + re-entry is never attributed to the
    new spell.
    """
    if current_status != "todo":
        return None
    status = None
    entry_id = entry_epoch = entry_kind = None
    hold_event_id = hold_reason = None
    for ev in events:
        target = transition_status(ev["kind"], ev["payload"])
        if target is _UNKNOWN:
            # Ambiguous movement: break todo-continuity to unknown; any prior
            # hold evidence is stale (it applied to a spell that has ended).
            status = None
            entry_id = entry_epoch = entry_kind = None
            hold_event_id = hold_reason = None
            continue
        if target is None:
            # Non-transition. dependency_wait is hold evidence, but only for
            # the current todo spell (still in todo and at/after the entry).
            if (ev["kind"] == "dependency_wait" and status == "todo"
                    and entry_id is not None and ev["id"] >= entry_id):
                reason = _dependency_reason(ev["payload"])
                if reason:
                    hold_event_id = ev["id"]
                    hold_reason = reason
            continue
        # Confirmed transition to ``target``.
        if target == "todo" and status != "todo":
            # (Re-)entering todo: fresh spell, no stale hold evidence.
            entry_id = ev["id"]
            entry_epoch = ev["created_at"]
            entry_kind = ev["kind"]
            hold_event_id = hold_reason = None
        elif target != "todo":
            # Exited todo: a hold applies only to the current spell.
            hold_event_id = hold_reason = None
        status = target
    if status != "todo" or entry_id is None:
        kind = "unknown"
        age = None
        hold_event_id = hold_reason = None
    else:
        age = max(0, now_epoch - entry_epoch)
        kind = "birth" if entry_kind == "created" else "re-entry"
    if hold_reason is not None:
        kind = "hold"
    return {"age_seconds": age, "entry_event_id": entry_id, "entry_epoch": entry_epoch,
            "kind": kind, "hold_reason": hold_reason, "hold_event_id": hold_event_id}


def todo_bucket(age_seconds):
    """Classify a todo interval: silent / warn / dispose / unknown."""
    if age_seconds is None:
        return "unknown"
    if age_seconds < TODO_WARN_SECONDS:
        return "silent"
    if age_seconds < TODO_DISPOSE_SECONDS:
        return "warn"
    return "dispose"


def format_age(seconds):
    """Human duration for an epoch-second span (or 'unknown')."""
    if seconds is None:
        return "unknown"
    seconds = int(seconds)
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    if days:
        return f"{days}d{hours:02d}h{minutes:02d}m"
    return f"{hours:02d}h{minutes:02d}m{secs:02d}s"


def format_timestamp(epoch):
    """Human-readable UTC timestamp for an epoch second (or 'unknown')."""
    if epoch is None:
        return "unknown"
    return datetime.fromtimestamp(int(epoch), timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def format_todo_line(row):
    """Render one TODO aging line; None for a silent card."""
    bucket = row["bucket"]
    if bucket == "silent":
        return None
    card = row["task_id"]
    owner = row["owner"]
    if bucket == "unknown":
        # Unknown is informational only — never the >=24h "record the wait
        # reason" instruction, since the age cannot be confirmed.
        if row["kind"] == "hold":
            return (f"TODO {card} — {owner}: held (age unknown; {row['hold_reason']}; "
                    f"source event {row['hold_event_id']}).")
        return f"TODO {card} — {owner}: todo age unknown."
    age = format_age(row["age_seconds"])
    verb = "must record the wait reason" if bucket == "warn" else "must dispose of the card"
    if row["kind"] == "hold":
        return (f"TODO {card} — {owner} {verb}: held for {age} "
                f"({row['hold_reason']}; source event {row['hold_event_id']}).")
    return (f"TODO {card} — {owner} {verb}: todo for {age} "
            f"({row['kind']}; source event {row['entry_event_id']}).")


def rate_limit_alerts(runs):
    """Consecutive ``rate_limited`` run alerts for one task.

    ``runs`` is an iterable of ``{id, task_id, profile, outcome, started_at,
    ended_at}`` in run-id order (all for one task). Returns a chronological
    list of alerts that reached the threshold, each ``{task_id, profile, count,
    run_ids, first_started_at, last_ended_at, triggered_at_run, cleared_at_run,
    state}``. ``state`` is ``'active'`` when ``cleared_at_run`` is ``None``,
    else ``'historical'``. The consecutive count resets on an intervening other
    outcome or a profile change; a triggered alert is cleared only by a
    ``completed`` outcome (any profile) after the streak's last rate-limited
    run. Sub-threshold streaks are not returned.
    """
    runs = list(runs)
    streaks = []
    cur = None
    for r in runs:
        if r["outcome"] == RATE_LIMIT_OUTCOME:
            if cur is None or r["profile"] != cur["profile"]:
                if cur is not None:
                    streaks.append(cur)
                cur = {"task_id": r["task_id"], "profile": r["profile"],
                       "run_ids": [], "first_started_at": r["started_at"],
                       "last_ended_at": r["ended_at"], "triggered_at_run": None}
            cur["run_ids"].append(r["id"])
            cur["last_ended_at"] = r["ended_at"]
            if cur["triggered_at_run"] is None and len(cur["run_ids"]) >= RATE_LIMIT_THRESHOLD:
                cur["triggered_at_run"] = r["id"]
        else:
            if cur is not None:
                streaks.append(cur)
                cur = None
    if cur is not None:
        streaks.append(cur)

    completed = {}
    for r in runs:
        if r["outcome"] == "completed":
            completed.setdefault(r["task_id"], []).append(r["id"])

    out = []
    for s in streaks:
        if len(s["run_ids"]) < RATE_LIMIT_THRESHOLD:
            continue
        last_rl = s["run_ids"][-1]
        cleared = None
        for cid in completed.get(s["task_id"], []):
            if cid > last_rl:
                cleared = cid
                break
        s["count"] = len(s["run_ids"])
        s["cleared_at_run"] = cleared
        s["state"] = "active" if cleared is None else "historical"
        out.append(s)
    return out


def format_alert_line(alert):
    """Render one rate-limit alert row (with streak first/last timestamps)."""
    ids = ", ".join(str(r) for r in alert["run_ids"])
    first = format_timestamp(alert.get("first_started_at"))
    last = format_timestamp(alert.get("last_ended_at"))
    if alert["state"] == "active":
        return (f"RATE-LIMIT {alert['task_id']} ({alert['profile']}): "
                f"{alert['count']} consecutive rate-limited runs ({ids}); "
                f"triggered at run {alert['triggered_at_run']}; "
                f"from {first} to {last}; unresolved.")
    return (f"RATE-LIMIT {alert['task_id']} ({alert['profile']}): "
            f"{alert['count']} consecutive rate-limited runs ({ids}); "
            f"triggered at run {alert['triggered_at_run']}; "
            f"from {first} to {last}; "
            f"cleared at run {alert['cleared_at_run']}.")


def _todo_lines_with(cur, now):
    lines = []
    for task_id, status, assignee, created_by in cur.execute(
        "SELECT id, status, assignee, created_by FROM tasks WHERE status='todo' ORDER BY id"
    ).fetchall():
        owner = resolve_owner(assignee, created_by)
        events = [
            {"id": e[0], "kind": e[1], "created_at": e[2], "payload": _parse_payload(e[3])}
            for e in cur.execute(
                "SELECT id, kind, created_at, payload FROM task_events WHERE task_id=? ORDER BY id",
                (task_id,),
            ).fetchall()
        ]
        info = todo_interval(events, status, now)
        line = format_todo_line({
            "task_id": task_id, "owner": owner,
            "bucket": todo_bucket(info["age_seconds"]),
            "age_seconds": info["age_seconds"], "kind": info["kind"],
            "entry_event_id": info["entry_event_id"],
            "hold_reason": info["hold_reason"], "hold_event_id": info["hold_event_id"],
        })
        if line is not None:
            lines.append(line)
    return lines


def _alert_lines_with(cur):
    by_task = {}
    for r in cur.execute(
        "SELECT id, task_id, profile, outcome, started_at, ended_at "
        "FROM task_runs WHERE outcome IS NOT NULL ORDER BY task_id, id"
    ).fetchall():
        by_task.setdefault(r[1], []).append(
            {"id": r[0], "task_id": r[1], "profile": r[2], "outcome": r[3],
             "started_at": r[4], "ended_at": r[5]}
        )
    lines = []
    for task_id in sorted(by_task):
        alerts = rate_limit_alerts(by_task[task_id])
        lines.extend(format_alert_line(a) for a in alerts)
    return lines


def build_monitor_report(db_path=None, now_epoch=None):
    """Full additive monitor report: TODO aging + rate-limit alert sections."""
    now = now_epoch if now_epoch is not None else _now_epoch()
    con = connect_readonly(db_path)
    try:
        cur = con.cursor()
        todo_lines = _todo_lines_with(cur, now)
        alert_lines = _alert_lines_with(cur)
    finally:
        con.close()
    lines = [TODO_SECTION]
    lines.extend(todo_lines or ["none"])
    lines.append(ALERT_SECTION)
    lines.extend(alert_lines or ["none"])
    return "\n".join(lines) + "\n"


def write_receipt(text, directory=DEFAULT_RECEIPT_DIR):
    """Write a receipt file atomically (board_recovery-compatible scheme)."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    with NamedTemporaryFile(mode="w", dir=directory, delete=False, encoding="utf-8") as tmp:
        tmp.write(text)
    receipt = directory / f"{stamp}.txt"
    Path(tmp.name).replace(receipt)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Read-only TODO-aging and rate-limit alert monitor (default board)."
    )
    parser.add_argument("--db", default=None,
                        help="kanban.db path (default: the default board, HERMES_KANBAN_DB overrides)")
    parser.add_argument("--receipt-dir", default=str(DEFAULT_RECEIPT_DIR),
                        help="directory for the execution receipt .txt file")
    parser.add_argument("--now", default=None,
                        help="pin the UTC clock to epoch seconds (deterministic replay)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the report without writing a receipt")
    args = parser.parse_args(argv)

    now = int(args.now) if args.now is not None else _now_epoch()

    buf = StringIO()
    code = 0
    try:
        buf.write(build_monitor_report(args.db, now))
    except Exception as exc:  # fail closed: no partial report, no action
        buf.write(f"Board read incomplete ({type(exc).__name__}); take no action.\n")
        code = 1
    text = buf.getvalue()
    if args.dry_run:
        print(text, end="")
    else:
        receipt = write_receipt(text, args.receipt_dir)
        print(text, end="")
        print("Script execution receipt:", receipt)
    return code


if __name__ == "__main__":
    sys.exit(main())
