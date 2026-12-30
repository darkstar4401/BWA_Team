"""Existing four-hour reporter: read-only bwa-rb01 exception handovers.

One consistent SQLite snapshot; local UTC receipts precede checkpoint commits.
Keep the reviewed staged-receipt recovery and TODO event reconciliation. The
first observation is an explicit baseline handover, not an invented incident.
Later unchanged observations write receipts but emit no scheduler payload.

Only @datatradr-pm may be addressed. Receipt publication proves observation only;
room delivery, recipient response, authorized action and outcome need separate
native scheduler/room/source evidence. No operational actions occur here.

Use --db and --receipt-dir only for isolated fixtures. --dry-run writes nothing.
Installation and job routing are separate parent-owned operations; see
ACTIVATION_WORKFLOW.md. Prior implementation/review history remains in Git.
"""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import stat
import sys
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import board_monitor as bm  # noqa: E402  (reviewed logic, reused verbatim)

__all__ = [
    "DEFAULT_RECEIPT_DIR",
    "STATE_FILENAME",
    "todo_flow_section",
    "dwell_lines",
    "rate_limit_lines",
    "wip_lines",
    "build_report",
    "load_state",
    "save_state",
    "main",
]

BOARD = "bwa-rb01"
DEFAULT_DB = Path("/home/bwa/.hermes/kanban/boards/bwa-rb01/kanban.db")
DEFAULT_RECEIPT_DIR = Path("/home/bwa/workspace/BWA_Team/handoffs/board-recovery/bwa-rb01")
MENTION_PREFIX = "@datatradr-pm — Four-hour board recovery check (bwa-rb01). "
SNAPSHOT_STATUSES = ("running", "ready", "blocked", "triage", "todo", "review", "scheduled")
TERMINAL_STATUSES = {"done", "archived"}
SAFETY_INSTRUCTIONS = (
    "Read-only observation, not authorization. Verify current evidence and "
    "existing claims before any decision. Preserve single-writer ownership, "
    "dependencies, human/security holds and protected-operation consent. "
    "Never retry or release work merely for age or rate limits. Default "
    "coordinates; datatradr-dashboard and datatradr-newsletter-backend retain "
    "their repository ownership. Do not revive archived work or expand scope. "
    "Reply with verified findings, an authorized disposition or a concrete "
    "blocker; distinguish response, action and verified outcome."
)

STATE_FILENAME = "board_recovery_state.json"
ID_PATTERN = re.compile(r"t_[0-9a-f]+")

FLOW_SECTION = "TODO flow (bwa-rb01):"
DWELL_SECTION = "TODO aging (bwa-rb01):"
ALERT_SECTION = "Rate-limit alerts (bwa-rb01):"


# --------------------------------------------------------------------------
# Inert rendering of board-derived text (finding 1)
# --------------------------------------------------------------------------

def _inert(value):
    """Render a board-derived value as inert single-line text.

    Mention routing must resolve only the literal Hermes prefix, so every
    board-derived string is flattened to a single line (no newlines) and any
    ``@`` that would start a mention token is de-fanged to ``(at)``. No
    status, creator, assignee, hold reason, profile or task id may resolve a
    recipient or break the report into extra lines.
    """
    if value is None:
        return ""
    return " ".join(str(value).split()).replace("@", "(at)")


def _confirmed_event(ev):
    """Normalize ``scheduled`` onto the reviewed payload-status form.

    ``board_monitor.transition_status`` maps fixed/status kinds but not
    ``scheduled`` (``kanban_db.schedule_task`` parks a card in ``scheduled``
    and emits ``scheduled`` with a ``{'reason': ...}`` payload). Rewriting it
    as a ``status`` transition to ``scheduled`` makes both the flow and the
    dwell treat it as the confirmed exit it is.
    """
    if ev.get("kind") != "scheduled":
        return ev
    normalized = dict(ev)
    normalized["kind"] = "status"
    payload = dict(ev["payload"]) if isinstance(ev.get("payload"), dict) else {}
    payload["status"] = payload.get("status") or "scheduled"
    normalized["payload"] = payload
    return normalized


# --------------------------------------------------------------------------
# Checkpoint state
# --------------------------------------------------------------------------

def _validate_state(state):
    """Reject incomplete v2 evidence at both committed and pending boundaries."""
    def text_or_null(value):
        return value is None or isinstance(value, str)

    def rows(value, types):
        return isinstance(value, list) and all(
            isinstance(row, list) and len(row) == len(types)
            and all(type(item) is expected for item, expected in zip(row, types))
            for row in value)

    malformed = "Malformed checkpoint; retain evidence"
    if (not isinstance(state, dict)
            or type(state.get("event_watermark")) is not int
            or not isinstance(state.get("todo_ids"), list)
            or not all(isinstance(tid, str) for tid in state["todo_ids"])
            or type(state.get("run_watermark")) is not int
            or type(state.get("emit")) is not bool
            or not isinstance(state.get("board"), str)
            or not isinstance(state.get("source_db"), str)
            or not isinstance(state.get("recorded_at"), str)
            or not isinstance(state.get("receipt_sha256"), str)
            or not re.fullmatch(r"[0-9a-f]{64}", state["receipt_sha256"])):
        raise ValueError(malformed)
    signals = state.get("signals")
    if not isinstance(signals, dict) or not isinstance(signals.get("cards"), dict):
        raise ValueError(malformed)
    for container in (state, signals):
        if (not rows(container.get("active_alerts"), (str, str))
                or not rows(container.get("resolved_incidents"), (str, str, int, int))):
            raise ValueError(malformed)
    for tid, card in signals["cards"].items():
        if (not isinstance(tid, str) or not ID_PATTERN.fullmatch(tid)
                or not isinstance(card, dict)
                or not {"record", "hold", "dwell", "run"}.issubset(card)
                or not isinstance(card["record"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", card["record"])
                or not text_or_null(card["hold"])):
            raise ValueError(malformed)
        dwell, run = card["dwell"], card["run"]
        if dwell is not None and not (
                isinstance(dwell, list) and len(dwell) == 2
                and isinstance(dwell[0], str) and text_or_null(dwell[1])):
            raise ValueError(malformed)
        if run is not None and not (
                isinstance(run, list) and len(run) == 3 and type(run[0]) is int
                and text_or_null(run[1]) and text_or_null(run[2])):
            raise ValueError(malformed)
    return state


def load_state(receipt_dir):
    """Only absence establishes a new baseline; inaccessible/corrupt is unknown."""
    path = Path(receipt_dir) / STATE_FILENAME
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    return _validate_state(state)


def _stage_state(receipt_dir, state):
    """Write the checkpoint to a temp file (NOT yet committed)."""
    directory = Path(receipt_dir)
    directory.mkdir(parents=True, exist_ok=True)
    tmp = directory / f"{STATE_FILENAME}.tmp"
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    return tmp


def _commit_state(tmp):
    """Commit a staged checkpoint (atomic tempfile + replace)."""
    tmp.replace(tmp.parent / STATE_FILENAME)


def save_state(receipt_dir, state):
    """Write the checkpoint state atomically (tempfile + replace)."""
    _commit_state(_stage_state(receipt_dir, state))


def _pending_state_path(receipt_dir):
    """Path of the staged-but-not-yet-committed checkpoint, if any."""
    return Path(receipt_dir) / f"{STATE_FILENAME}.tmp"


def _find_matching_receipt(directory, receipt_sha):
    """Return the ``*.txt`` receipt whose content digest matches, or None.

    Enumerates the directory with ``os.scandir`` rather than ``Path.glob``
    so a directory that cannot be listed (EACCES) raises ``PermissionError``
    instead of being silently treated as empty.  Publication must never be
    inferred from a failed scan: if the directory cannot be enumerated the
    publication status is unknowable, so the caller must fail closed and
    retain the staged evidence.  An unreadable receipt likewise propagates
    (it cannot be ruled out as the exact published receipt).
    """
    with os.scandir(directory) as it:
        names = sorted(entry.name for entry in it
                       if entry.name.endswith(".txt"))
    for name in names:
        receipt = directory / name
        if hashlib.sha256(receipt.read_bytes()).hexdigest() == receipt_sha:
            return receipt
    return None


def _recover_pending_state(receipt_dir, expected_source=None):
    """Recover a checkpoint whose receipt was published but whose commit failed.

    A state-file ``replace`` failure (finding 2: the execution receipt was
    already durably published, but ``board_recovery_state.json`` still holds
    the previous watermark) leaves the staged ``.tmp`` on disk.  A fresh
    process would otherwise re-read the window and duplicate its events and
    clears.

    This adopts the pending state — but only when the exact published receipt
    (identified by the ``receipt_sha256`` recorded in the staged state) is on
    disk, proving local observation publication, NOT room delivery.  A watermark substring is NOT
    enough: a run whose only new work is a rate-limit clear shares the event
    watermark with an older receipt, so a substring match would falsely
    confirm an unpublished resolution.  When no exact receipt exists the
    staged file is stale (the process died before publication) and is
    discarded so the window is processed normally.  If the commit itself
    fails, the pending evidence is retained and the error propagates — the
    caller fail-closes and never re-processes the window.  Returns the
    adopted state dict, or None when there is nothing to recover.
    """
    pending = _pending_state_path(receipt_dir)
    try:
        pending_info = pending.stat()
    except (FileNotFoundError, NotADirectoryError):
        # Genuinely absent: no staged checkpoint to recover.
        return None
    # Any other OSError (EACCES, EIO, ...) propagates: an inaccessible
    # staged file means publication status is unknowable, so fail closed
    # and retain the evidence instead of treating the stat failure as
    # absence (Python 3.14's Path.is_file() swallows EACCES; do not rely
    # on that).
    if not stat.S_ISREG(pending_info.st_mode):
        return None
    # A malformed staged record does not prove nonpublication. Preserve it,
    # just like inaccessible evidence, before any receipt lookup or commit.
    state = _validate_state(json.loads(pending.read_text(encoding="utf-8")))
    if expected_source is not None and (
            state.get("board") != BOARD or state.get("source_db") != expected_source):
        raise ValueError("Pending checkpoint scope mismatch; retain evidence")
    receipt_sha = state.get("receipt_sha256")
    match = None
    if isinstance(receipt_sha, str) and receipt_sha:
        match = _find_matching_receipt(pending.parent, receipt_sha)
    if match is None:
        # No exact matching receipt: the window was never published (or the
        # staged state predates the exact-binding format); discard the staged
        # file and let the caller re-process the window normally.
        pending.unlink(missing_ok=True)
        return None
    # The exact receipt is on disk. Commit the pending state; if the commit
    # fails, retain the pending evidence and stop (do not re-process the
    # window — the raised OSError fail-closes the run).
    _commit_state(pending)
    return state


# --------------------------------------------------------------------------
# TODO event flow
# --------------------------------------------------------------------------

def _owner_bits(task_row):
    """'created by X; assignee Y' with explicit 'missing' placeholders."""
    creator = _inert(task_row.get("created_by"))
    assignee = _inert(task_row.get("assignee"))
    return (f"created by {creator or 'creator missing'}; "
            f"assignee {assignee or 'assignee missing'}")


def todo_flow_section(prev, task_rows, window_events, closing_ids, new_watermark):
    """Reconcile the todo flow between two checkpoints.

    ``prev`` is the checkpoint state dict (or None). ``task_rows`` maps card
    id -> {id, status, assignee, created_by}. ``window_events`` are the
    events with id > prev watermark, in id order. ``closing_ids`` is the
    todo id set of the current snapshot. Returns ``(lines, todo_ids,
    incomplete, cited_ids)``: the section lines (header first), the closing
    todo id set for the new state, whether history is incomplete, and the
    set of event ids cited by the entry/exit lines (so the dwell can avoid
    re-citing them — finding 4).

    Confirmed transitions are derived with the reviewed
    ``board_monitor.transition_status`` semantics (plus the ``scheduled``
    normalization); ambiguous kinds count as exits with reason ``unknown``
    when they break todo continuity. Each confirmed entry/exit event is
    cited exactly once.
    """
    tasks_by_id = task_rows
    opening_ids = set()
    old_watermark = 0
    if prev is not None:
        opening_ids = {t for t in prev.get("todo_ids", ()) if isinstance(t, str)}
        old_watermark = prev.get("event_watermark", 0)

    if prev is None or new_watermark < old_watermark:
        why = "no baseline" if prev is None else "event history shrank"
        header = (f"{FLOW_SECTION} opening unknown ({why}) — flow unknown; "
                  f"baseline established at event watermark {new_watermark} "
                  f"(closing {len(closing_ids)}).")
        return [header], sorted(closing_ids), False, set()
    closing_ids = set(closing_ids)
    derived: dict = {tid: "todo" for tid in opening_ids}  # status at checkpoint
    entries, exits = [], []
    counted_tasks = set()

    for raw_ev in window_events:
        ev = _confirmed_event(raw_ev)
        tid = ev["task_id"]
        target = bm.transition_status(ev["kind"], ev["payload"])
        status = derived.get(tid)
        if target is bm._UNKNOWN:
            if status == "todo":
                exits.append({"task_id": tid, "event_id": ev["id"],
                              "reason": "unknown", "kind": ev["kind"]})
                derived[tid] = None
            elif status is not None:
                derived[tid] = None
            counted_tasks.add(tid)
            continue
        if target is None:
            continue
        if target == "todo":
            if status != "todo":
                entries.append({
                    "task_id": tid, "event_id": ev["id"],
                    "kind": "new" if ev["kind"] == "created" else "re-entry",
                    "event_kind": ev["kind"],
                })
            derived[tid] = "todo"
        else:
            if status == "todo":
                exits.append({"task_id": tid, "event_id": ev["id"],
                              "reason": target, "kind": ev["kind"]})
            derived[tid] = target
        counted_tasks.add(tid)

    # Unconfirmed movements: status flips with no confirming event.
    incomplete = False
    for tid in sorted(closing_ids - opening_ids):
        if not any(e["task_id"] == tid for e in entries):
            entries.append({"task_id": tid, "event_id": None, "kind": "unknown"})
            incomplete = True
    for tid in sorted(opening_ids - closing_ids):
        if not any(x["task_id"] == tid for x in exits):
            exits.append({"task_id": tid, "event_id": None,
                          "reason": "unknown (no event)"})
            incomplete = True

    # Derived final todo membership must match the snapshot.
    for tid in counted_tasks | opening_ids | closing_ids:
        final = derived.get(tid)
        if (final == "todo") != (tid in closing_ids):
            incomplete = True

    net = len(closing_ids) - len(opening_ids)
    identity = (len(opening_ids) + len(entries) - len(exits))
    if identity != len(closing_ids):
        incomplete = True
    quality = ("history incomplete — treat as unknown" if incomplete
               else "history complete")
    header = (f"{FLOW_SECTION} opening {len(opening_ids)} "
              f"+ entries {len(entries)} - exits {len(exits)} "
              f"= closing {len(closing_ids)} — net {net} "
              f"(event watermark {old_watermark} -> {new_watermark}; {quality}).")

    lines = [header]
    for e in sorted(entries, key=lambda x: (x["event_id"] is None,
                                            x["event_id"] or 0, x["task_id"])):
        row = tasks_by_id.get(e["task_id"], {})
        tid = _inert(e["task_id"])
        if e["event_id"] is None:
            lines.append(f"Entered todo: {tid} "
                         f"(unknown entry — no confirmed event; "
                         f"{_owner_bits(row)}).")
        else:
            lines.append(f"Entered todo: {tid} ({e['kind']}; "
                         f"source event {e['event_id']}; "
                         f"{_owner_bits(row)}).")
    for x in sorted(exits, key=lambda y: (y["event_id"] is None,
                                          y["event_id"] or 0, y["task_id"])):
        row = tasks_by_id.get(x["task_id"], {})
        tid = _inert(x["task_id"])
        if x["event_id"] is None:
            lines.append(f"Exited todo: {tid} "
                         f"(exit reason: {_inert(x['reason'])}; {_owner_bits(row)}).")
        else:
            lines.append(f"Exited todo: {tid} "
                         f"(exit reason: {_inert(x['reason'])}; "
                         f"source event {x['event_id']}; {_owner_bits(row)}).")

    cited_ids = {e["event_id"] for e in entries + exits
                 if e["event_id"] is not None}
    return lines, sorted(closing_ids), incomplete, cited_ids


# --------------------------------------------------------------------------
# Reused monitor signals (dwell / rate-limit / owners / WIP)
# --------------------------------------------------------------------------

def _source_ref(event_id, cited_ids):
    """'source event N' unless N was already cited by the flow (finding 4)."""
    if event_id is None:
        return "entry unknown"
    if event_id in cited_ids:
        return "source event cited in flow above"
    return f"source event {event_id}"


def dwell_lines(cur, now, cited_ids=None):
    """TODO dwell 24h/48h/unknown lines plus missing-owner lines.

    ``cited_ids`` are the event ids already cited by the flow section of this
    report; a dwell line that would cite one of them renders the reference as
    already-cited instead, so each window event is cited at most once per
    report while the aging evidence (age/bucket) is retained (finding 4).

    A card with no assignee is reported as assignment-missing (the creator is
    retained as provenance, never substituted into the action slot — finding
    6); only a card with both assignee and creator missing is reported as
    owner-missing.
    """
    if cited_ids is None:
        cited_ids = set()
    lines = []
    for task_id, assignee, created_by in cur.execute(
        "SELECT id, assignee, created_by FROM tasks WHERE status='todo' ORDER BY id"
    ).fetchall():
        events = [
            _confirmed_event(
                {"id": e[0], "kind": e[1], "created_at": e[2],
                 "payload": bm._parse_payload(e[3])})
            for e in cur.execute(
                "SELECT id, kind, created_at, payload FROM task_events "
                "WHERE task_id=? ORDER BY id", (task_id,)).fetchall()
        ]
        info = bm.todo_interval(events, "todo", now)
        if info is None:  # defensive: card is filtered to status='todo'
            continue
        bucket = bm.todo_bucket(info["age_seconds"])
        assignee_name = _inert(assignee)
        creator_name = _inert(created_by)
        tid = _inert(task_id)
        if not assignee_name:
            # Missing assignment: the creator is provenance only, never the
            # person assigned the action (finding 6). Keep age/source intact.
            # For a held card the source is the current hold event (with its
            # inert reason), not the older birth entry — a NULL assignee must
            # not relabel the hold to the birth event.
            age = (f"{bm.format_age(info['age_seconds'])}, {bucket} bucket"
                   if info["age_seconds"] is not None else "age unknown")
            if info["kind"] == "hold":
                ref = (info["hold_event_id"] if info["hold_event_id"] is not None
                       else info["entry_event_id"])
                source = _source_ref(ref, cited_ids)
                reason = (_inert(info["hold_reason"])
                          if info["hold_reason"] else "hold")
                detail = f"{reason}; {source}"
            else:
                source = _source_ref(info["entry_event_id"], cited_ids)
                detail = f"{info['kind']}; {source}"
            if creator_name:
                lines.append(
                    f"TODO {tid} — assignee missing (created by "
                    f"{creator_name}): {age} ({detail}).")
            else:
                lines.append(
                    f"TODO {tid} — owner missing (no assignee, no "
                    f"creator): {age} ({detail}).")
            continue
        line = bm.format_todo_line({
            "task_id": tid, "owner": assignee_name, "bucket": bucket,
            "age_seconds": info["age_seconds"], "kind": info["kind"],
            "entry_event_id": info["entry_event_id"],
            "hold_reason": (_inert(info["hold_reason"])
                            if info["hold_reason"] else None),
            "hold_event_id": info["hold_event_id"],
        })
        if line is None:
            continue
        ref = (info["hold_event_id"] if info["kind"] == "hold"
               and info["hold_event_id"] is not None
               else info["entry_event_id"])
        if ref in cited_ids:
            line = line.replace(f"source event {ref}",
                                "source event cited in flow above")
        line = line.replace("must record the wait reason", "wait-reason threshold reached")
        line = line.replace("must dispose of the card", "disposition threshold reached (no automatic action)")
        lines.append(line)
    return lines


def _alert_line(alert, newly_cleared):
    ids = ", ".join(str(r) for r in alert["run_ids"])
    first = bm.format_timestamp(alert.get("first_started_at"))
    last = bm.format_timestamp(alert.get("last_ended_at"))
    task = _inert(alert["task_id"])
    profile = _inert(alert["profile"])
    if newly_cleared:
        tail = f"newly cleared at run {alert['cleared_at_run']}."
    elif alert["state"] == "active":
        tail = "unresolved (active)."
    else:
        tail = f"cleared at run {alert['cleared_at_run']}."
    return (f"RATE-LIMIT {task} ({profile}): "
            f"{alert['count']} consecutive rate-limited runs ({ids}); "
            f"triggered at run {alert['triggered_at_run']}; "
            f"from {first} to {last}; {tail}")


def rate_limit_lines(cur, prev):
    """Active and newly-cleared rate-limit alerts, each clear emitted once.

    Each alert is keyed by its (task, profile, triggered-at-run) incident
    identity, so distinct triggers that share a completion are preserved
    instead of collapsing to the last alert on the key.  An active alert is
    always reported unresolved.  A cleared alert is reported as newly cleared
    only when this exact (task, profile, trigger, clear) resolution was not
    already recorded in the previous checkpoint and a baseline exists — old
    history never floods on a missing baseline.  Returns ``(lines,
    active_keys, resolved_incidents)`` where each resolution is the
    four-tuple (task, profile, triggered_at_run, cleared_at_run).
    """
    prev_resolved = set()
    if prev:
        for item in prev.get("resolved_incidents", ()):
            if isinstance(item, (list, tuple)) and len(item) == 4:
                prev_resolved.add(
                    (str(item[0]), str(item[1]), item[2], item[3]))
    by_task = {}
    for r in cur.execute(
        "SELECT id, task_id, profile, outcome, started_at, ended_at "
        "FROM task_runs WHERE outcome IS NOT NULL "
        "AND task_id IN (SELECT id FROM tasks WHERE status NOT IN ('done','archived')) "
        "ORDER BY task_id, id"
    ).fetchall():
        by_task.setdefault(r[1], []).append(
            {"id": r[0], "task_id": r[1], "profile": r[2], "outcome": r[3],
             "started_at": r[4], "ended_at": r[5]}
        )
    lines, active, resolved = [], [], []
    for task_id in sorted(by_task):
        for alert in bm.rate_limit_alerts(by_task[task_id]):
            key = (str(alert["task_id"]), str(alert["profile"]))
            if alert["state"] == "active":
                lines.append(_alert_line(alert, False))
                active.append(list(key))
                continue
            cleared = alert["cleared_at_run"]
            if cleared is None:
                continue
            triggered = alert["triggered_at_run"]
            resolved.append([alert["task_id"], alert["profile"],
                             triggered, cleared])
            incident = (str(alert["task_id"]), str(alert["profile"]),
                        triggered, cleared)
            if prev is not None and incident not in prev_resolved:
                lines.append(_alert_line(alert, True))
    return lines, active, resolved


def wip_lines(task_rows):
    """Owners holding more than 2 running cards (WIP > 2).

    WIP counts the actual assignee only — the creator is never substituted
    into assignment or WIP accounting (finding 6), and an unassigned running
    card is counted under an explicit 'owner missing' bucket.
    """
    counts = {}
    for row in task_rows.values():
        if row.get("status") != "running":
            continue
        owner = _inert(row.get("assignee")).strip() or "owner missing"
        counts[owner] = counts.get(owner, 0) + 1
    return [f"WIP (bwa-rb01): {owner} has {n} running cards (>2)."
            for owner, n in sorted(counts.items()) if n > 2]


# --------------------------------------------------------------------------
# Report assembly
# --------------------------------------------------------------------------

def material_signals(cur, task_rows, now, active_alerts, resolved_incidents):
    """Semantic checkpoint: no wall clock, comment IDs or age-minute churn.

    Retain current nonterminal records, current holds, dwell buckets and latest
    run identity/outcome. Archival removes an incident; it never proves a cure.
    """
    cards = {}
    for tid, row in task_rows.items():
        if row["status"] in TERMINAL_STATUSES:
            continue
        events = [
            _confirmed_event({"id": e[0], "kind": e[1], "created_at": e[2],
                              "payload": bm._parse_payload(e[3])})
            for e in cur.execute(
                "SELECT id, kind, created_at, payload FROM task_events "
                "WHERE task_id=? ORDER BY id", (tid,)).fetchall()
        ]
        dwell = bm.todo_interval(events, row["status"], now)
        hold = None
        for ev in events:
            if bm.transition_status(ev["kind"], ev["payload"]) is not None:
                hold = None
            if ev["kind"] in ("blocked", "dependency_wait", "scheduled"):
                hold = bm._dependency_reason(ev["payload"])
        latest_run = cur.execute(
            "SELECT id, profile, outcome FROM task_runs WHERE task_id=? "
            "ORDER BY id DESC LIMIT 1", (tid,)).fetchone()
        cards[tid] = {
            "record": hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest(),
            "hold": hold,
            "dwell": [bm.todo_bucket(dwell["age_seconds"]), dwell["hold_reason"]]
                     if dwell else None,
            "run": list(latest_run) if latest_run else None,
        }
    return {"cards": cards, "active_alerts": sorted(active_alerts),
            "resolved_incidents": sorted(resolved_incidents)}


def build_report(cur, prev, now):
    """Build the full report from one consistent read-only snapshot.

    Returns ``(report_text, new_state)``. Raises on any read problem (the
    caller fail-closes). ``new_state`` is the checkpoint to persist.
    """
    task_rows = {}
    snapshot = {status: [] for status in SNAPSHOT_STATUSES}
    for tid, status, assignee, created_by, title, body in cur.execute(
        "SELECT id, status, assignee, created_by, title, body FROM tasks ORDER BY id"
    ).fetchall():
        if not ID_PATTERN.fullmatch(str(tid)):
            raise ValueError("Unexpected card ID; take no action")
        task_rows[tid] = {"id": tid, "status": status,
                          "assignee": assignee, "created_by": created_by,
                          "title": title, "body": body}
        if status in snapshot:
            snapshot[status].append(tid)

    max_event = cur.execute("SELECT MAX(id) FROM task_events").fetchone()[0]
    new_watermark = int(max_event) if max_event is not None else 0
    old_watermark = prev.get("event_watermark", 0) if prev else 0
    window_events = [
        {"id": e[0], "task_id": e[1], "kind": e[2],
         "payload": bm._parse_payload(e[3])}
        for e in cur.execute(
            "SELECT id, task_id, kind, payload FROM task_events "
            "WHERE id > ? ORDER BY id", (old_watermark,)).fetchall()
    ]

    flow_lines, todo_ids, incomplete, cited_ids = todo_flow_section(
        prev, task_rows, window_events, snapshot["todo"], new_watermark)
    aging = dwell_lines(cur, now, cited_ids)
    alerts, active_alerts, resolved_incidents = rate_limit_lines(cur, prev)
    wip = wip_lines(task_rows)

    # Unassigned ready/todo cards are flagged regardless of creator (finding 6).
    missing_assignee = sorted(
        tid for tid in sorted(snapshot["ready"]) + sorted(snapshot["todo"])
        if not (task_rows.get(tid, {}).get("assignee") or "").strip()
    )

    mention = MENTION_PREFIX + "; ".join(
        f"{status}: {len(ids)} ({', '.join(ids) or 'none'})"
        for status, ids in ((s, sorted(snapshot[s])) for s in SNAPSHOT_STATUSES)
    )
    if missing_assignee:
        mention += f"; missing-assignee: {', '.join(missing_assignee)}"

    signals = material_signals(cur, task_rows, now, active_alerts, resolved_incidents)
    prior_signals = prev["signals"] if prev is not None else None
    baseline = prev is None
    # Confirmed within-window movement matters even if the final state is equal.
    # Comment-only watermarks and elapsed age within a bucket are not changes.
    material = (baseline or signals != prior_signals or bool(cited_ids) or incomplete
                or new_watermark < old_watermark)
    reason = ("Initial baseline; earlier changes unknown. No incident invented."
              if baseline else "Material change since the previous observation."
              if material else "Unchanged observation; no handover requested.")
    lines = [mention if material else "Board recovery check (bwa-rb01).",
             "Observer: completed; board: bwa-rb01.", reason,
             "Scheduler execution: see native execution ledger; "
             "delivery, response, action and outcome: unverified."]
    # Include human-readable context for every card cited in the diagnostic receipt.
    relevant = {tid for tid, row in task_rows.items()
                if row["status"] not in TERMINAL_STATUSES}
    relevant.update(ev["task_id"] for ev in window_events if ev["id"] in cited_ids)
    if prior_signals is not None:
        relevant.update(set(prior_signals["cards"]) - set(signals["cards"]))
    for tid in sorted(relevant):
        row = task_rows.get(tid, {})
        lines.append(f"{_inert(tid)} — {_inert(row.get('title')) or 'title unavailable'}; "
                     f"Description: {_inert(row.get('body'))[:240] or 'unavailable'}; "
                     f"status: {_inert(row.get('status'))}; "
                     f"assignee: {_inert(row.get('assignee')) or 'missing'}.")
        current = signals["cards"].get(tid, {})
        prior = prior_signals["cards"].get(tid, {}) if prior_signals else {}
        if current.get("hold") is not None or prior.get("hold") != current.get("hold"):
            lines.append(f"Hold {_inert(tid)}: "
                         f"{_inert(current.get('hold'))[:240] or 'none recorded (not proof of resolution)'}.")
        if current.get("run") is not None:
            rid, profile, outcome = current["run"]
            lines.append(f"Latest run {_inert(tid)}: id {_inert(rid)}; "
                         f"profile {_inert(profile)[:120] or 'unknown'}; "
                         f"outcome {_inert(outcome)[:120] or 'unknown'}. "
                         "Recorded run evidence, not verified task outcome.")
    lines.extend(flow_lines)
    lines.append(DWELL_SECTION)
    lines.extend(aging or ["none"])
    lines.append(ALERT_SECTION)
    lines.extend(alerts or ["none"])
    lines.extend(wip)
    lines.append(SAFETY_INSTRUCTIONS)
    lines.append(f"Event watermark: {new_watermark}.")

    max_run = cur.execute("SELECT MAX(id) FROM task_runs").fetchone()[0]
    run_watermark = int(max_run) if max_run is not None else 0

    state = {
        "board": BOARD,
        "signals": signals,
        "emit": material,
        "event_watermark": new_watermark,
        "todo_ids": todo_ids,
        "active_alerts": sorted(active_alerts),
        "run_watermark": run_watermark,
        "resolved_incidents": sorted(resolved_incidents),
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return "\n".join(lines) + "\n", state


def _write_receipt(text, directory):
    """Atomic UTC-stamped receipt (reviewed board_monitor scheme)."""
    return bm.write_receipt(text, Path(directory))


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Four-hour board recovery check (bwa-rb01), "
                    "TODO event flow integrated. Read-only.")
    parser.add_argument("--db", default=str(DEFAULT_DB),
                        help="explicit bwa-rb01 DB; override only for isolated fixtures")
    parser.add_argument("--receipt-dir", default=str(DEFAULT_RECEIPT_DIR),
                        help="directory for the execution receipt .txt file "
                             "and the checkpoint state")
    parser.add_argument("--now", default=None,
                        help="pin the UTC clock to epoch seconds "
                             "(deterministic dwell replay)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the report without writing a receipt "
                             "or advancing the checkpoint")
    args = parser.parse_args(argv)

    now = int(args.now) if args.now is not None else bm._now_epoch()
    receipt_dir = Path(args.receipt_dir)
    prev = load_state(receipt_dir)
    if not args.dry_run:  # recovery commits; dry-run must never write
        recovered = _recover_pending_state(
            receipt_dir, str(Path(args.db).expanduser().resolve()))
        if recovered is not None:
            prev = recovered
    old_watermark = prev.get("event_watermark", 0) if prev else None
    buf = StringIO()
    try:
        source_db = str(Path(args.db).expanduser().resolve())
        if prev is not None:
            if prev.get("board") != BOARD or prev.get("source_db") != source_db:
                raise ValueError("Checkpoint scope mismatch; use a separate receipt directory")
        con = bm.connect_readonly(args.db)
        try:
            con.execute("BEGIN")  # one consistent read-only snapshot
            cur = con.cursor()
            report, state = build_report(cur, prev, now)
            state["source_db"] = source_db
        finally:
            con.close()
        buf.write(report)
    except Exception as exc:  # fail closed: no partial report, no checkpoint
        watermark = (f"{old_watermark} (checkpoint not advanced)"
                     if old_watermark is not None
                     else "unknown (checkpoint not advanced)")
        buf.write(f"Board read incomplete ({type(exc).__name__}); "
                  f"take no action.\nEvent watermark: {watermark}.\n")
        text = buf.getvalue()
        if not args.dry_run:
            receipt = _write_receipt(text, receipt_dir)
            print(text, end="")
            print("Script execution receipt:", receipt)
        else:
            print(text, end="")
        return 1

    if args.dry_run:
        print(buf.getvalue(), end="")
        return 0
    # Durable receipt publication first; the checkpoint is committed only
    # after the receipt is on disk. A publication failure leaves the
    # watermark untouched, so the next run re-reads the same window and
    # cites each event exactly once (finding 2). The report text is withheld
    # until the receipt is durable, so a failed publication never prints an
    # unpublished report and a retry cannot duplicate stdout (round-3
    # finding: .txt ENOSPC must not emit the report).
    text = buf.getvalue()
    state["receipt_sha256"] = hashlib.sha256(
        text.encode("utf-8")).hexdigest()
    staged = _stage_state(receipt_dir, state)
    try:
        receipt = _write_receipt(text, receipt_dir)
    except BaseException:
        # Preserve the staged proof: the failure may have arrived after the
        # receipt rename already succeeded (e.g. a SIGINT handled just after
        # the os.replace completed), so the outcome is uncertain.  Leaving
        # the staged .tmp on disk lets the next run reconcile it against the
        # exact published receipt (receipt_sha256) — adopting the checkpoint
        # (no replay) when the receipt is on disk, or discarding it and
        # re-processing the window when publication provably never happened.
        raise
    if state["emit"]:
        print(text, end="")
        print("Script execution receipt:", _inert(receipt))
    _commit_state(staged)
    return 0


if __name__ == "__main__":
    sys.exit(main())
