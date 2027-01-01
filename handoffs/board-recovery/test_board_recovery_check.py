"""Red-first tests for the TODO-flow-integrated four-hour board recovery check.

The module under test is selected by ``BOARD_RECOVERY_CHECK_MODULE``:

* default — ``board_recovery_check.py`` in this directory (the versioned,
  integrated entrypoint; must be GREEN);
* set to the installed original
  ``/home/bwa/.hermes/profiles/datatradr-ba/scripts/board_recovery_check.py``
  to run the SAME tests against the ORIGINAL entrypoint via an isolated
  fixture board (the original reads through the ``hermes kanban list`` CLI,
  so ``subprocess.run`` is stubbed to serve the fixture). The original lacks
  the TODO event flow, checkpoint, receipts-via-main and the reused monitor
  signals, so the integrated tests must fail there — the RED demonstration.

Covered acceptance criteria:

  t_9d178a78 (TODO flow integration):
  1. TODO flow — opening + entries - exits = closing reconciliation between
     two checkpoints with identical todo counts: one confirmed exit (with
     reason) and one confirmed entry (new vs re-entry), both events cited
     exactly once, net zero. Retry (no new events) does not double count.
     Missing baseline -> unknown (baseline established). Incomplete history
     -> unknown. Failed read must not advance the checkpoint.
  2. Preserved shape — Hermes-only mention with dynamic fields, status snapshot
     (todo count included), verbatim safety instructions, atomic UTC
     receipts carrying the event watermark, fail-closed reads.
  3. Reused reviewed logic — TODO dwell 24h/48h/unknown aging, rate-limit
     alerts (active vs newly cleared, old history excluded), missing
     owners, WIP > 2.
  4. Read-only — the board DB file is never mutated; --dry-run writes
     neither receipt nor state.

  t_7efa854b (independent-review remediation, one test per finding):
  1. Dynamic mention routing — board-derived values render inert single-line.
  2. Receipt publication retry-safety — no checkpoint ahead of the receipt.
  3. Scheduled/unblock — confirmed exit + fresh silent re-entry.
  4. One citation per window event across flow + aging.
  5. Per-incident rate-limit resolution — each clear emitted exactly once.
  6. Missing-assignee flagged independent of creator.

All receipts and state go to per-test scratch directories only.

Run from this directory:
    python3 -m unittest test_board_recovery_check -v
"""

import hashlib
import importlib.util
import inspect
import json
import os
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

ORIGINAL_ENTRYPOINT = Path(
    "/home/bwa/.hermes/profiles/datatradr-ba/scripts/board_recovery_check.py"
)

MODULE_PATH = Path(os.environ.get("BOARD_RECOVERY_CHECK_MODULE",
                                  str(HERE / "board_recovery_check.py")))

spec = importlib.util.spec_from_file_location("entrypoint_under_test", str(MODULE_PATH))
entry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(entry)

# True when the module under test is the original (hermes-CLI based) script.
IS_ORIGINAL = len(inspect.signature(entry.main).parameters) == 0

NOW = 1800000000  # fixed UTC epoch for deterministic replay


SCHEMA = """
CREATE TABLE tasks (
    id TEXT, title TEXT, body TEXT, assignee TEXT, status TEXT,
    priority INTEGER, created_by TEXT, created_at INTEGER
);
CREATE TABLE task_events (
    id INTEGER, task_id TEXT, run_id INTEGER, kind TEXT, payload TEXT, created_at INTEGER
);
CREATE TABLE task_runs (
    id INTEGER, task_id TEXT, profile TEXT, outcome TEXT,
    started_at INTEGER, ended_at INTEGER
);
CREATE TABLE task_comments (
    id INTEGER, task_id TEXT, author TEXT, body TEXT, created_at INTEGER
);
"""

_DB_COUNTER = 0


def make_db(dirpath, task_rows=(), event_rows=(), run_rows=()):
    """Build an isolated fixture board DB; returns its Path."""
    global _DB_COUNTER
    _DB_COUNTER += 1
    db = Path(dirpath) / f"kanban_{_DB_COUNTER}.db"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)", task_rows)
    con.executemany("INSERT INTO task_events VALUES (?,?,?,?,?,?)", event_rows)
    con.executemany("INSERT INTO task_runs VALUES (?,?,?,?,?,?)", run_rows)
    con.commit()
    con.close()
    return db


def task(tid, status, assignee="datatradr-appdev", created_by="datatradr-techlead",
         created_at=NOW - 200000):
    return (tid, f"title {tid}", f"body {tid}", assignee, status, 0, created_by, created_at)


def event(eid, tid, kind, payload=None, created_at=NOW - 100000):
    return (eid, tid, None, kind, json.dumps(payload) if payload is not None else None,
            created_at)


def run_row(rid, tid, profile, outcome, started_at, ended_at=None):
    return (rid, tid, profile, outcome, started_at,
            ended_at if ended_at is not None else started_at + 10)


def _fake_hermes_run(db_path):
    """Stub subprocess.run serving the fixture board to the original script."""
    def fake(cmd, **kwargs):
        status = cmd[cmd.index("--status") + 1]
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            ids = [r[0] for r in con.execute(
                "SELECT id FROM tasks WHERE status=? ORDER BY id", (status,)).fetchall()]
        finally:
            con.close()
        payload = json.dumps([{"id": i, "status": status} for i in ids])
        return subprocess.CompletedProcess(cmd, 0, stdout=payload, stderr="")
    return fake


def invoke(db_path, receipt_dir, now=NOW):
    """Run the real entrypoint main() against the fixture board.

    Returns (exit_code, captured_stdout). The versioned entrypoint takes
    CLI args; the original takes none and is fed through the stubbed
    ``hermes kanban list`` CLI (its receipts are written only by its
    ``__main__`` block, which the tests do not execute).
    """
    if IS_ORIGINAL:
        buf = StringIO()
        with patch("subprocess.run", _fake_hermes_run(db_path)):
            with redirect_stdout(buf):
                entry.main()
        return 0, buf.getvalue()
    buf = StringIO()
    with redirect_stdout(buf):
        code = entry.main(argv=["--db", str(db_path),
                                "--receipt-dir", str(receipt_dir),
                                "--now", str(now)])
    return code, buf.getvalue()


def state_path(receipt_dir):
    return Path(receipt_dir) / "board_recovery_state.json"


class FixtureBase(unittest.TestCase):
    """Baseline board: t_a & t_c in todo, t_b ready; events 10-12."""

    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="brc-",
                                             dir=os.environ.get("TMPDIR", "/tmp")))
        self.receipt_dir = self.scratch / "receipts"
        self.receipt_dir.mkdir()
        self.db = make_db(
            self.scratch,
            task_rows=[
                task("t_a", "todo"),
                task("t_b", "ready", assignee="datatradr-ba"),
                task("t_c", "todo", assignee="datatradr-ba"),
            ],
            event_rows=[
                event(10, "t_a", "created", {"status": "todo"}),
                event(11, "t_b", "created", {"status": "ready"}),
                event(12, "t_c", "created", {"status": "todo"}),
            ],
        )

    def tearDown(self):
        import shutil
        shutil.rmtree(self.scratch, ignore_errors=True)

    def add_events(self, events, task_updates=()):
        con = sqlite3.connect(self.db)
        con.executemany("INSERT INTO task_events VALUES (?,?,?,?,?,?)", events)
        for tid, status in task_updates:
            con.execute("UPDATE tasks SET status=? WHERE id=?", (status, tid))
        con.commit()
        con.close()

    def receipts(self):
        return sorted(self.receipt_dir.glob("*.txt"))

    def _add_runs(self, rows):
        con = sqlite3.connect(self.db)
        con.executemany("INSERT INTO task_runs VALUES (?,?,?,?,?,?)", rows)
        con.commit()
        con.close()


class TodoFlowTests(FixtureBase):
    def test_missing_baseline_is_unknown_and_establishes(self):
        code, out = invoke(self.db, self.receipt_dir)
        self.assertIn("opening unknown", out)
        self.assertIn("baseline established", out)
        self.assertIn("closing 2", out)
        state = json.loads(state_path(self.receipt_dir).read_text())
        self.assertEqual(state["event_watermark"], 12)
        self.assertEqual(sorted(state["todo_ids"]), ["t_a", "t_c"])

    def test_entry_and_exit_between_identical_counts_net_zero(self):
        code, out = invoke(self.db, self.receipt_dir)  # baseline
        self.assertEqual(code, 0)
        # Window: t_a exits todo (blocked), t_b enters todo (re-entry) —
        # identical opening/closing counts of 2.
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "needs input"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        # Reconciliation: opening + entries - exits = closing, net zero.
        self.assertIn("opening 2 + entries 1 - exits 1 = closing 2", out)
        self.assertIn("net 0", out)
        # Both events cited exactly once across the whole report.
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)
        # Entry line: re-entry kind, creator vs actual assignee.
        self.assertIn("Entered todo: t_b", out)
        self.assertIn("re-entry", out)
        self.assertIn("created by datatradr-techlead", out)
        self.assertIn("assignee datatradr-ba", out)
        # Exit line: reason.
        self.assertIn("Exited todo: t_a", out)
        self.assertIn("blocked", out)
        state = json.loads(state_path(self.receipt_dir).read_text())
        self.assertEqual(state["event_watermark"], 21)
        self.assertEqual(sorted(state["todo_ids"]), ["t_b", "t_c"])

    def test_retry_no_double_count(self):
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        invoke(self.db, self.receipt_dir)  # counts both events once
        code, out = invoke(self.db, self.receipt_dir)  # retry, no new events
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertEqual(out, "")  # unchanged is silent; retain local flow proof
        receipt = self.receipts()[-1].read_text()
        self.assertIn("opening 2 + entries 0 - exits 0 = closing 2", receipt)
        self.assertIn("net 0", receipt)
        state = json.loads(state_path(self.receipt_dir).read_text())
        self.assertEqual(state["event_watermark"], 21)

    def test_new_card_birth_is_a_new_entry(self):
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "status", {"status": "blocked"}, created_at=NOW - 7200),
             event(21, "t_d", "created", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked")])
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)",
                    task("t_d", "todo"))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("opening 2 + entries 1 - exits 1 = closing 2", out)
        self.assertIn("Entered todo: t_d", out)
        self.assertIn("new", out)

    def test_ambiguous_exit_reason_is_unknown(self):
        invoke(self.db, self.receipt_dir)  # baseline
        # t_a claimed out of todo (ambiguous kind) and now runs.
        self.add_events([event(20, "t_a", "claimed", created_at=NOW - 7200)],
                        task_updates=[("t_a", "running")])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("Exited todo: t_a", out)
        self.assertIn("unknown", out)
        self.assertIn("opening 2 + entries 0 - exits 1 = closing 1", out)

    def test_incomplete_history_marks_flow_unknown(self):
        invoke(self.db, self.receipt_dir)  # baseline
        # t_b flips to todo in the tasks table with NO transition event.
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET status='todo' WHERE id='t_b'")
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("incomplete", out)

    def test_failed_read_writes_receipt_and_does_not_advance_checkpoint(self):
        invoke(self.db, self.receipt_dir)  # baseline
        before = state_path(self.receipt_dir).read_bytes()
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        # Unreadable board: the read must fail closed.
        if IS_ORIGINAL:
            fake = _fake_hermes_run(self.db)

            def failing(cmd, **kwargs):
                result = fake(cmd, **kwargs)
                result.returncode = 1
                return result

            buf = StringIO()
            with patch("subprocess.run", failing), redirect_stdout(buf):
                with self.assertRaises(RuntimeError):
                    entry.main()
        else:
            code, out = invoke(self.scratch / "missing.db", self.receipt_dir)
            self.assertNotEqual(code, 0)
            self.assertIn("Board read incomplete", out)
            self.assertIn("not advanced", out)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), before)
        # A later successful run re-reads the window and cites each event once.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)


class ReceiptTests(FixtureBase):
    def test_two_runs_write_two_atomic_utc_receipts_with_watermark(self):
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        first = self.receipts()
        self.assertEqual(len(first), 1)
        content = first[0].read_text()
        self.assertIn("@datatradr-pm", content)
        self.assertIn("Event watermark: 12", content)
        self.add_events([event(20, "t_b", "status", {"status": "todo"},
                               created_at=NOW - 3600)],
                        task_updates=[("t_b", "todo")])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        second = self.receipts()
        self.assertEqual(len(second), 2)
        self.assertNotEqual(second[0].name, second[1].name)
        self.assertIn("Event watermark: 20", second[1].read_text())

    def test_failure_receipt_says_take_no_action(self):
        code, out = invoke(self.scratch / "missing.db", self.receipt_dir)
        self.assertNotEqual(code, 0)
        self.assertIn("Board read incomplete", out)
        self.assertIn("take no action", out)
        receipts = self.receipts()
        self.assertEqual(len(receipts), 1)
        self.assertIn("take no action", receipts[0].read_text())

    def test_dry_run_writes_no_receipt_and_no_state(self):
        buf = StringIO()
        with redirect_stdout(buf):
            code = entry.main(argv=["--db", str(self.db),
                                    "--receipt-dir", str(self.receipt_dir),
                                    "--now", str(NOW), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(self.receipts(), [])
        self.assertFalse(state_path(self.receipt_dir).exists())

    def test_unexpected_card_id_fails_closed(self):
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)",
                    ("bad-id", "t", "b", "a", "todo", 0, "c", NOW))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotEqual(code, 0)
        self.assertIn("Board read incomplete", out)
        self.assertFalse(state_path(self.receipt_dir).exists())

    def test_board_db_is_never_mutated(self):
        invoke(self.db, self.receipt_dir)
        self.add_events([event(20, "t_b", "status", {"status": "todo"},
                               created_at=NOW - 3600)],
                        task_updates=[("t_b", "todo")])
        # Hash AFTER the harness mutated the fixture: the entrypoint's own
        # runs (including the retry) must not touch the board DB.
        before = hashlib.sha256(self.db.read_bytes()).hexdigest()
        invoke(self.db, self.receipt_dir)
        invoke(self.db, self.receipt_dir)  # retry
        after = hashlib.sha256(self.db.read_bytes()).hexdigest()
        self.assertEqual(before, after)


class PreservedShapeTests(FixtureBase):
    def test_mention_snapshot_and_safety_instructions_preserved(self):
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith(
            "@datatradr-pm — Four-hour board recovery check (bwa-rb01). "))
        self.assertIn("running: 0 (none)", out)
        self.assertIn("ready: 1 (t_b)", out)
        self.assertIn("blocked: 0 (none)", out)
        self.assertIn("triage: 0 (none)", out)
        self.assertIn("todo: 2 (t_a, t_c)", out)
        self.assertIn("Read-only observation, not authorization.", out)
        self.assertIn("Preserve dependencies, human/security holds", out)


class DwellReuseTests(FixtureBase):
    def _todo_card(self, tid, entry_age):
        db = make_db(
            self.scratch,
            task_rows=[task(tid, "todo")],
            event_rows=[event(10, tid, "created", {"status": "todo"},
                              created_at=NOW - entry_age)])
        return db

    def test_at_24h_warns_with_source_event(self):
        db = self._todo_card("t_1", 24 * 3600)
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("wait-reason threshold reached", out)
        self.assertIn("source event 10", out)

    def test_under_24h_stays_silent(self):
        db = self._todo_card("t_2", 24 * 3600 - 1)
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertNotIn("must record the wait reason", out)
        self.assertNotIn("must dispose of the card", out)

    def test_at_48h_disposes(self):
        db = self._todo_card("t_3", 48 * 3600)
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("disposition threshold reached (no automatic action)", out)

    def test_unknown_entry_age_is_informational(self):
        db = make_db(
            self.scratch,
            task_rows=[task("t_4", "todo")],
            event_rows=[event(10, "t_4", "created", {"status": "todo"},
                              created_at=NOW - 90 * 3600),
                        event(11, "t_4", "claimed", created_at=NOW - 80 * 3600)])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("todo age unknown", out)
        self.assertNotIn("must record the wait reason", out)


class RateLimitTests(FixtureBase):
    def _board(self, run_rows):
        return make_db(self.scratch, task_rows=[task("t_5", "ready")],
                       run_rows=run_rows)

    def test_active_alert_is_reported_unresolved(self):
        db = self._board([
            run_row(1, "t_5", "datatradr-appdev", "rate_limited", NOW - 9000),
            run_row(2, "t_5", "datatradr-appdev", "rate_limited", NOW - 8000),
            run_row(3, "t_5", "datatradr-appdev", "rate_limited", NOW - 7000),
        ])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("RATE-LIMIT t_5 (datatradr-appdev)", out)
        self.assertIn("unresolved", out)

    def test_newly_cleared_alert_is_reported_as_newly_cleared(self):
        db = self._board([
            run_row(1, "t_5", "datatradr-appdev", "rate_limited", NOW - 9000),
            run_row(2, "t_5", "datatradr-appdev", "rate_limited", NOW - 8000),
            run_row(3, "t_5", "datatradr-appdev", "rate_limited", NOW - 7000),
        ])
        invoke(db, self.receipt_dir)  # baseline: alert active
        con = sqlite3.connect(db)
        con.execute("INSERT INTO task_runs VALUES (?,?,?,?,?,?)",
                    run_row(4, "t_5", "datatradr-appdev", "completed", NOW - 6000))
        con.commit()
        con.close()
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("RATE-LIMIT t_5", out)
        self.assertIn("newly cleared", out)

    def test_old_history_is_not_reported(self):
        db = self._board([
            run_row(1, "t_5", "datatradr-appdev", "rate_limited", NOW - 9000),
            run_row(2, "t_5", "datatradr-appdev", "rate_limited", NOW - 8000),
            run_row(3, "t_5", "datatradr-appdev", "rate_limited", NOW - 7000),
            run_row(4, "t_5", "datatradr-appdev", "completed", NOW - 6000),
        ])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertNotIn("RATE-LIMIT", out)

    def test_two_consecutive_runs_stay_silent(self):
        db = self._board([
            run_row(1, "t_5", "datatradr-appdev", "rate_limited", NOW - 9000),
            run_row(2, "t_5", "datatradr-appdev", "rate_limited", NOW - 8000),
        ])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertNotIn("RATE-LIMIT", out)


class MissingOwnerTests(FixtureBase):
    def test_todo_card_without_owner_is_reported(self):
        db = make_db(
            self.scratch,
            task_rows=[("t_6", "t", "b", None, "todo", 0, None, NOW)],
            event_rows=[event(10, "t_6", "created", {"status": "todo"})])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("owner missing", out)

    def test_entry_line_reports_missing_creator_or_assignee(self):
        invoke(self.db, self.receipt_dir)  # baseline
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)",
                    ("t_7", "t", "b", None, "todo", 0, None, NOW))
        con.execute("INSERT INTO task_events VALUES (?,?,?,?,?,?)",
                    event(20, "t_7", "created", {"status": "todo"}))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("Entered todo: t_7", out)
        self.assertIn("creator missing", out)
        self.assertIn("assignee missing", out)


class WipTests(FixtureBase):
    def test_owner_with_three_running_cards_is_flagged(self):
        rows = [task(f"t_{i}", "running") for i in range(1, 4)]
        rows.append(task("t_b", "running", assignee="datatradr-ba"))
        rows.append(task("t_c", "running", assignee="datatradr-ba"))
        db = make_db(self.scratch, task_rows=rows,
                     event_rows=[event(10 + i, r[0], "created", {"status": "running"})
                                 for i, r in enumerate(rows)])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("WIP (bwa-rb01):", out)
        self.assertIn("3 running", out)
        self.assertIn(">2", out)

    def test_owner_with_two_running_cards_is_not_flagged(self):
        rows = [task(f"t_{i}", "running") for i in range(1, 3)]
        db = make_db(self.scratch, task_rows=rows,
                     event_rows=[event(10 + i, r[0], "created", {"status": "running"})
                                 for i, r in enumerate(rows)])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertNotIn("WIP (bwa-rb01):", out)


# --------------------------------------------------------------------------
# t_7efa854b — independent-review remediation (one explicit test per finding)
# --------------------------------------------------------------------------

class DynamicMentionRoutingTests(FixtureBase):
    """Finding 1: board-derived values render inert single-line (Hermes only)."""

    def test_board_derived_handles_render_inert_single_line(self):
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600),
             event(22, "t_c", "dependency_wait",
                   {"reason": "waiting for @datatradr-ba"}, created_at=NOW - 120),
             event(23, "t_d", "created", {"status": "todo"},
                   created_at=NOW - 48 * 3600),
             event(24, "t_d", "dependency_wait",
                   {"reason": "waiting\n@everyone"}, created_at=NOW - 60)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET created_by='@datatradr-appdev' WHERE id='t_b'")
        con.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)",
                    task("t_d", "todo", assignee="datatradr-appdev"))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        # The only mention token left is the literal PM prefix.
        self.assertEqual(out.count("@"), 1)
        self.assertIn("@datatradr-pm", out)
        # Creator handle, hold handle and newline group handle are de-fanged.
        self.assertIn("(at)datatradr-appdev", out)
        self.assertIn("waiting for (at)datatradr-ba", out)
        self.assertIn("waiting (at)everyone", out)
        self.assertNotIn("@everyone", out)
        self.assertNotIn("@datatradr-ba", out)


class ReceiptSafetyTests(FixtureBase):
    """Finding 2: no checkpoint ahead of durable receipt publication."""

    def test_receipt_publication_failure_does_not_advance_checkpoint(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        before = state_path(self.receipt_dir).read_bytes()
        n_before = len(self.receipts())
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith(".txt"):
                raise OSError(28, "synthetic receipt publication failure")
            return real_replace(src, dst, *a, **kw)

        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])
        # Watermark unchanged, no receipt published.
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), before)
        self.assertEqual(len(self.receipts()), n_before)
        # Retry re-reads the same window and cites each event exactly once.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)
        # And a further run cites nothing (no duplication).
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)

    def test_state_file_replacement_failure_recovers_without_duplication(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        # A rate-limit clear in the same window, to assert the clear is also
        # not duplicated on recovery.
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        before = state_path(self.receipt_dir).read_bytes()
        n_before = len(self.receipts())
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith("board_recovery_state.json"):
                raise OSError(28, "synthetic state replace failure")
            return real_replace(src, dst, *a, **kw)

        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])
        # Receipt WAS published; state commit failed, so the checkpoint is
        # unchanged.
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), before)
        self.assertEqual(len(self.receipts()), n_before + 1)
        # Recovery adopts the pending state against the already-published
        # receipt, so the window is not re-cited and the clear is not
        # re-emitted.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)
        # And a further run still cites nothing (no duplication).
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)
        # The committed state now holds the recovered watermark.
        state = json.loads(state_path(self.receipt_dir).read_text())
        self.assertEqual(state["event_watermark"], 21)


class ScheduledUnblockTests(FixtureBase):
    """Finding 3: scheduled is a confirmed exit, unblock a fresh re-entry."""

    def test_scheduled_then_unblocked_is_exit_then_fresh_entry(self):
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "scheduled", {"reason": "next tick"},
                   created_at=NOW - 120),
             event(21, "t_a", "unblocked",
                   {"status": "todo", "resume_status": "ready"},
                   created_at=NOW - 60)])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        # Confirmed exit + fresh re-entry: 1/1, each ID cited once.
        self.assertIn("opening 2 + entries 1 - exits 1 = closing 2", out)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)
        # The fresh re-entry is silent in the dwell (no stale wait citing 10).
        self.assertFalse(any(l.startswith("TODO t_a") for l in out.splitlines()))
        self.assertNotIn("source event 10", out)


class CitationUniquenessTests(FixtureBase):
    """Finding 4: one citation per window event across flow + aging."""

    def _window(self, age):
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - (age + 30)),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - age)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])

    def test_ownerless_window_event_cited_once(self):
        self._window(3600)
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET assignee=NULL, created_by=NULL WHERE id='t_b'")
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)
        # Retry: no flow recount of the window (dwell may retain aging refs).
        code, retry = invoke(self.db, self.receipt_dir)
        self.assertEqual(retry, "")
        self.assertIn("entries 0 - exits 0", self.receipts()[-1].read_text())

    def test_24h_aging_window_event_cited_once(self):
        self._window(86400)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)


class IncidentResolutionTests(FixtureBase):
    """Finding 5: per-incident rate-limit clears emitted exactly once."""

    def test_clear_between_ticks_reported_exactly_once(self):
        invoke(self.db, self.receipt_dir)  # baseline (no runs)
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("newly cleared at run 4", out)
        # Unchanged retry: the same clear is not re-emitted.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)

    def test_incident_identity_clears_each_incident_once(self):
        invoke(self.db, self.receipt_dir)  # baseline (no runs)
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 700),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 600),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 500),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 400),
            run_row(5, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(6, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(7, "t_b", "datatradr-appdev", "rate_limited", NOW - 100),
        ])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        # The run-4 clear is post-baseline: it must be reported, not dropped
        # just because a newer incident follows on the same task/profile.
        self.assertIn("newly cleared at run 4", out)
        # The run-5..7 incident is still active.
        self.assertIn("unresolved", out)
        # Unchanged retry must not falsely re-clear the run-4 incident.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)
        # Completion at run 8 clears the active incident exactly once.
        self._add_runs([
            run_row(8, "t_b", "datatradr-ba", "completed", NOW - 50),
        ])
        code, out = invoke(self.db, self.receipt_dir)
        self.assertIn("newly cleared at run 8", out)
        self.assertNotIn("newly cleared at run 4", out)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)

    def test_in_place_completion_of_open_run_reported(self):
        # An open (outcome=NULL) run 4 exists at baseline; run_watermark is
        # already 4. Completing that same row must still emit the clear.
        invoke(self.db, self.receipt_dir)  # baseline (no runs)
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 500),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
        ])
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO task_runs VALUES (?,?,?,?,?,?)",
                    (4, "t_b", "datatradr-ba", None, NOW - 200, None))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)  # baseline: active
        self.assertIn("unresolved", out)
        self.assertNotIn("newly cleared", out)
        # Complete run 4 in place.
        con = sqlite3.connect(self.db)
        con.execute("UPDATE task_runs SET outcome='completed', ended_at=? "
                    "WHERE id=4", (NOW - 100,))
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertIn("newly cleared at run 4", out)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)

    def test_distinct_triggers_share_completion_reported_individually(self):
        invoke(self.db, self.receipt_dir)  # baseline (no runs)
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 800),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 700),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 600),
        ])
        code, out = invoke(self.db, self.receipt_dir)  # baseline: active
        self.assertIn("unresolved", out)
        self._add_runs([
            run_row(4, "t_b", "datatradr-ba", "blocked", NOW - 500),
            run_row(5, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(6, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(7, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(8, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        code, out = invoke(self.db, self.receipt_dir)
        # Both distinct triggers (run 3 and run 7) are cleared by run 8 and
        # each must be reported, not collapsed to a single alert.
        self.assertEqual(out.count("triggered at run 3;"), 1)
        self.assertEqual(out.count("triggered at run 7;"), 1)
        self.assertEqual(out.count("newly cleared at run 8"), 2)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)


class MissingAssigneeTests(FixtureBase):
    """Finding 6: missing assignment flagged independent of creator."""

    def test_missing_assignee_flagged_independent_of_creator(self):
        invoke(self.db, self.receipt_dir)  # baseline
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET assignee=NULL WHERE id IN ('t_a','t_b')")
        con.commit()
        con.close()
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        # t_a (todo) and t_b (ready) both have a known creator but no assignee.
        self.assertIn("missing-assignee:", out)
        missing_line = next(l for l in out.splitlines()
                            if "missing-assignee:" in l)
        self.assertIn("t_a", missing_line)
        self.assertIn("t_b", missing_line)

    def test_unassigned_todo_at_24h_reports_assignee_missing_not_creator_action(self):
        db = make_db(
            self.scratch,
            task_rows=[("t_8", "t", "b", None, "todo", 0, "originator",
                        NOW - 24 * 3600)],
            event_rows=[event(10, "t_8", "created", {"status": "todo"},
                              created_at=NOW - 24 * 3600)])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        # The action slot must not name the creator: assignment is missing,
        # the creator is provenance only.
        self.assertIn("assignee missing", out)
        self.assertIn("created by originator", out)
        self.assertNotIn("originator must", out)
        # Age and source evidence retained at the 24h threshold.
        self.assertIn("1d00h00m", out)
        self.assertIn("source event 10", out)

    def test_unassigned_todo_at_48h_reports_assignee_missing_not_creator_action(self):
        db = make_db(
            self.scratch,
            task_rows=[("t_9", "t", "b", None, "todo", 0, "originator",
                        NOW - 48 * 3600)],
            event_rows=[event(10, "t_9", "created", {"status": "todo"},
                              created_at=NOW - 48 * 3600)])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("assignee missing", out)
        self.assertIn("created by originator", out)
        self.assertNotIn("originator must", out)
        # Age and source evidence retained at the 48h threshold.
        self.assertIn("2d00h00m", out)
        self.assertIn("source event 10", out)


class Round3RemediationTests(FixtureBase):
    """Round-3 remediation: staged receipt publication + held-card source."""

    def test_txt_publication_failure_prints_no_report(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith(".txt"):
                raise OSError(28, "synthetic receipt publication failure")
            return real_replace(src, dst, *a, **kw)

        with patch("os.replace", failing):
            buf = StringIO()
            with self.assertRaises(OSError):
                with redirect_stdout(buf):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])
        # The report text is withheld until its receipt is durable, so a
        # failed publication never prints an unpublished report.
        self.assertEqual(buf.getvalue(), "")
        # Retry publishes the window exactly once.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 1)
        self.assertEqual(out.count("event 21"), 1)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)

    def test_recovery_commit_failure_retains_pending_and_stops(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # baseline
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        before = state_path(self.receipt_dir).read_bytes()
        pending = state_path(self.receipt_dir).with_name(
            "board_recovery_state.json.tmp")
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith("board_recovery_state.json"):
                raise OSError(28, "synthetic state replace failure")
            return real_replace(src, dst, *a, **kw)

        args = ["--db", str(self.db), "--receipt-dir", str(self.receipt_dir),
                "--now", str(NOW)]
        # First failure: receipt published, state commit fails, pending kept.
        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=args)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), before)
        self.assertTrue(pending.exists())
        n_receipts = len(self.receipts())

        # Second failure on a fresh process: the recovery commit itself fails.
        # The pending evidence must be retained and the window not re-run.
        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=args)
        self.assertTrue(pending.exists())
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), before)
        self.assertEqual(len(self.receipts()), n_receipts)

        # Once the fault clears, recovery adopts the pending state and the
        # window is not re-cited and the clear is not re-emitted.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)

    def test_interrupted_publication_not_confirmed_by_older_receipt(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # event baseline
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 500),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
        ])
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO task_runs VALUES (?,?,?,?,?,?)",
                    (4, "t_b", "datatradr-ba", None, NOW - 200, None))
        con.commit()
        con.close()
        invoke(self.db, self.receipt_dir)  # active alert, run_watermark 4
        # Complete run 4 in place (no new event; event watermark unchanged).
        con = sqlite3.connect(self.db)
        con.execute("UPDATE task_runs SET outcome='completed', ended_at=? "
                    "WHERE id=4", (NOW - 100,))
        con.commit()
        con.close()
        # Simulate a process killed after staging but before the receipt
        # rename: a staged .tmp whose exact receipt was never published. The
        # older baseline receipt shares the event watermark, so a watermark
        # substring must not confirm the unpublished resolution.
        committed = json.loads(state_path(self.receipt_dir).read_text())
        committed["resolved_incidents"] = [["t_b", "datatradr-appdev", 3, 4]]
        committed["receipt_sha256"] = "0" * 64  # matches no published receipt
        pending = state_path(self.receipt_dir).with_name(
            "board_recovery_state.json.tmp")
        pending.write_text(json.dumps(committed))
        # Restart: the unpublished clear is re-emitted exactly once.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertIn("newly cleared at run 4", out)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertNotIn("newly cleared", out)

    def test_held_card_with_null_assignee_keeps_hold_source_and_reason(self):
        db = make_db(
            self.scratch,
            task_rows=[("t_8", "t", "b", None, "todo", 0, "originator",
                        NOW - 24 * 3600)],
            event_rows=[
                event(10, "t_8", "created", {"status": "todo"},
                      created_at=NOW - 24 * 3600),
                event(13, "t_8", "dependency_wait", {"reason": "waiting on parent"},
                      created_at=NOW - 4000),
            ])
        code, out = invoke(db, self.receipt_dir)
        self.assertEqual(code, 0)
        # The current hold (13) and its inert reason are preserved; the birth
        # event (10) is not relabeled as the hold source; no creator action.
        self.assertIn("assignee missing", out)
        self.assertIn("created by originator", out)
        self.assertIn("waiting on parent", out)
        self.assertIn("source event 13", out)
        self.assertNotIn("source event 10", out)
        self.assertNotIn("originator must", out)


class Round4RemediationTests(FixtureBase):
    """Round-4 remediation: fail-closed recovery evidence + no post-rename replay."""

    def _stage_published_window_with_pending(self):
        """Baseline, then fail the state commit so a receipt carrying the
        window (flow + clear) is published while the checkpoint stays at the
        event watermark and a staged ``.tmp`` holds the pending state bound to
        that receipt by ``receipt_sha256``."""
        invoke(self.db, self.receipt_dir)  # baseline (watermark 12)
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith("board_recovery_state.json"):
                raise OSError(28, "synthetic state replace failure")
            return real_replace(src, dst, *a, **kw)

        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])

    def _pending(self):
        return state_path(self.receipt_dir).with_name(
            "board_recovery_state.json.tmp")

    def test_unreadable_receipt_fails_closed_retaining_pending(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        self._stage_published_window_with_pending()
        pending = self._pending()
        receipts = self.receipts()
        self.assertEqual(len(receipts), 2)  # baseline + published window
        proof = pending.read_bytes()
        state_before = state_path(self.receipt_dir).read_bytes()
        published = receipts[-1]
        mode = stat.S_IMODE(published.stat().st_mode)
        published.chmod(stat.S_IWUSR)  # readable -> write-only
        try:
            # Publication cannot be determined: fail closed, no republish.
            with self.assertRaises(OSError):
                invoke(self.db, self.receipt_dir)
        finally:
            if published.exists():
                published.chmod(mode)
        # Evidence retained, checkpoint unchanged, no duplicate receipt.
        self.assertTrue(pending.exists())
        self.assertEqual(pending.read_bytes(), proof)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), state_before)
        self.assertEqual(len(self.receipts()), 2)
        # Once access returns, recovery adopts the pending state without
        # re-citing the window or re-emitting the clear.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)

    def test_unreadable_pending_fails_closed_retaining_pending(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        self._stage_published_window_with_pending()
        pending = self._pending()
        receipts = self.receipts()
        self.assertEqual(len(receipts), 2)
        proof = pending.read_bytes()
        state_before = state_path(self.receipt_dir).read_bytes()
        mode = stat.S_IMODE(pending.stat().st_mode)
        pending.chmod(stat.S_IWUSR)  # readable -> write-only
        try:
            with self.assertRaises(OSError):
                invoke(self.db, self.receipt_dir)
        finally:
            if pending.exists():
                pending.chmod(mode)
        # Evidence retained (not unlinked), checkpoint unchanged, no duplicate.
        self.assertTrue(pending.exists())
        self.assertEqual(pending.read_bytes(), proof)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), state_before)
        self.assertEqual(len(self.receipts()), 2)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)

    def test_interrupt_after_receipt_rename_preserves_staged_proof(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        invoke(self.db, self.receipt_dir)  # baseline (watermark 12)
        state_before = state_path(self.receipt_dir).read_bytes()
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        pending = self._pending()
        real_replace = os.replace

        def interrupt_after_rename(src, dst, *a, **kw):
            real_replace(src, dst, *a, **kw)
            if str(dst).endswith(".txt"):
                raise KeyboardInterrupt

        with patch("os.replace", interrupt_after_rename):
            with self.assertRaises(KeyboardInterrupt):
                with redirect_stdout(StringIO()):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])
        # The receipt rename succeeded, but the staged proof must survive the
        # interrupt and the checkpoint must not have advanced.
        self.assertEqual(len(self.receipts()), 2)
        self.assertTrue(pending.exists())
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), state_before)
        # Recovery reconciles the exact published receipt: no replay of the
        # flow or the clear, and no further replay on the following run.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)


class Round5RemediationTests(FixtureBase):
    """Round-5 remediation: fail-closed directory scan and pending stat."""

    def _stage_published_window_with_pending(self):
        """Baseline, then fail the state commit so a receipt carrying the
        window (flow + clear) is published while the checkpoint stays at the
        event watermark and a staged ``.tmp`` holds the pending state bound to
        that receipt by ``receipt_sha256``."""
        invoke(self.db, self.receipt_dir)  # baseline (watermark 12)
        self.add_events(
            [event(20, "t_a", "blocked", {"reason": "x"}, created_at=NOW - 7200),
             event(21, "t_b", "status", {"status": "todo"}, created_at=NOW - 3600)],
            task_updates=[("t_a", "blocked"), ("t_b", "todo")])
        self._add_runs([
            run_row(1, "t_b", "datatradr-appdev", "rate_limited", NOW - 400),
            run_row(2, "t_b", "datatradr-appdev", "rate_limited", NOW - 300),
            run_row(3, "t_b", "datatradr-appdev", "rate_limited", NOW - 200),
            run_row(4, "t_b", "datatradr-ba", "completed", NOW - 100),
        ])
        real_replace = os.replace

        def failing(src, dst, *a, **kw):
            if str(dst).endswith("board_recovery_state.json"):
                raise OSError(28, "synthetic state replace failure")
            return real_replace(src, dst, *a, **kw)

        with patch("os.replace", failing):
            with self.assertRaises(OSError):
                with redirect_stdout(StringIO()):
                    entry.main(argv=["--db", str(self.db),
                                     "--receipt-dir", str(self.receipt_dir),
                                     "--now", str(NOW)])

    def _pending(self):
        return state_path(self.receipt_dir).with_name(
            "board_recovery_state.json.tmp")

    def test_directory_scan_denied_fails_closed_retaining_pending(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        self._stage_published_window_with_pending()
        pending = self._pending()
        receipts = self.receipts()
        self.assertEqual(len(receipts), 2)  # baseline + published window
        proof = pending.read_bytes()
        state_before = state_path(self.receipt_dir).read_bytes()
        mode = stat.S_IMODE(self.receipt_dir.stat().st_mode)
        # Write+execute but no read: named files stay reachable, but the
        # directory cannot be listed. The scan must fail closed, not be
        # masked as empty (which would unlink the proof and republish).
        self.receipt_dir.chmod(0o300)
        try:
            self.assertTrue(os.access(self.receipt_dir, os.W_OK | os.X_OK))
            self.assertFalse(os.access(self.receipt_dir, os.R_OK))
            with self.assertRaises(OSError):
                invoke(self.db, self.receipt_dir)
        finally:
            self.receipt_dir.chmod(mode)
        # Evidence retained, checkpoint unchanged, no duplicate receipt.
        self.assertTrue(pending.exists())
        self.assertEqual(pending.read_bytes(), proof)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), state_before)
        self.assertEqual(len(self.receipts()), 2)
        # Once access returns, recovery adopts the pending state without
        # re-citing the window or re-emitting the clear.
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)

    def test_pending_stat_denied_fails_closed_retaining_pending(self):
        if IS_ORIGINAL:
            self.skipTest("receipt-publication path is versioned-entrypoint only")
        self._stage_published_window_with_pending()
        pending = self._pending()
        receipts = self.receipts()
        self.assertEqual(len(receipts), 2)
        proof = pending.read_bytes()
        state_before = state_path(self.receipt_dir).read_bytes()
        real_stat = Path.stat

        def denying_stat(path_self, *args, **kwargs):
            if Path(path_self) == pending:
                raise PermissionError(13, "synthetic denied pending stat",
                                      str(path_self))
            return real_stat(path_self, *args, **kwargs)

        # A single EACCES on the pending stat must fail closed (raise), never
        # be read as "absent" — that would drop the proof and republish.
        with patch.object(Path, "stat", denying_stat):
            with self.assertRaises(OSError):
                invoke(self.db, self.receipt_dir)
        # Evidence retained, checkpoint unchanged, no duplicate receipt.
        self.assertTrue(pending.exists())
        self.assertEqual(pending.read_bytes(), proof)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), state_before)
        self.assertEqual(len(self.receipts()), 2)
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out.count("event 20"), 0)
        self.assertEqual(out.count("event 21"), 0)
        self.assertNotIn("newly cleared", out)


if __name__ == "__main__":
    unittest.main()
