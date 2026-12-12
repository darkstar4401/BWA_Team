"""Red-first tests for the read-only board monitor (board_monitor.py).

Covers the acceptance criteria as amended by BA (reset-vs-clear separation,
re-entry/unknown semantics, no implicit owner hold) and techlead (positive
transition control, exact 24h/48h report output with source event ID):

  1. TODO aging — transition-evidence interval: re-entry (old TODO -> exit ->
     new TODO under 24h stays silent), birth is NOT an implicit hold, explicit
     hold requires dependency_wait evidence, missing latest entry after
     intervening work = unknown (never creation-age action). 23:59:59 silent,
     24h warn, 48h dispose.
  2. Rate-limit alerts — threshold 3 per (task, profile). Consecutive-count
     reset (intervening other outcome / profile change) is separate from
     clearing a triggered alert (only a completed outcome clears). Unrelated
     tasks do not reset or clear; legitimate completion is not a rate limit;
     cleared alerts are historical, not active.
  3. Read-only DB, fail-closed incomplete reads, report + receipt shape,
     dry-run writes no receipt.

Run from this directory:
    python3 -m unittest test_board_monitor -v
"""

import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import board_monitor as bm  # noqa: E402  (module under test)


def event(eid, kind, created_at, payload=None):
    return {"id": eid, "kind": kind, "created_at": created_at, "payload": payload}


def run(row_id, task_id, profile, outcome, started_at, ended_at=None):
    return {
        "id": row_id,
        "task_id": task_id,
        "profile": profile,
        "outcome": outcome,
        "started_at": started_at,
        "ended_at": ended_at if ended_at is not None else started_at + 10,
    }


def make_db(dirpath, inserts):
    global _DB_COUNTER
    _DB_COUNTER += 1
    db = Path(dirpath) / f"kanban_{_DB_COUNTER}.db"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    for stmt in inserts:
        con.execute(stmt)
    con.commit()
    con.close()
    return db


_DB_COUNTER = 0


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


def _q(value):
    if value is None:
        return "NULL"
    return "'" + str(value).replace("'", "''") + "'"


class TransitionStatusTests(unittest.TestCase):
    def test_created_with_status_is_confirmed(self):
        self.assertEqual(bm.transition_status("created", {"status": "todo"}), "todo")
        self.assertEqual(bm.transition_status("created", {"status": "blocked"}), "blocked")

    def test_created_without_status_is_unknown(self):
        self.assertIs(bm.transition_status("created", {"by": "auto-decomposer"}), bm._UNKNOWN)
        self.assertIs(bm.transition_status("created", None), bm._UNKNOWN)

    def test_status_and_promoted_carry_payload_status(self):
        self.assertEqual(bm.transition_status("status", {"status": "todo"}), "todo")
        self.assertEqual(bm.transition_status("promoted", {"status": "review"}), "review")
        self.assertIs(bm.transition_status("status", {}), bm._UNKNOWN)

    def test_unblocked_prefers_status_over_resume_status(self):
        # Positive transition control: status wins over resume_status.
        self.assertEqual(
            bm.transition_status("unblocked", {"status": "todo", "resume_status": "ready"}),
            "todo",
        )
        self.assertEqual(bm.transition_status("unblocked", {"status": "todo"}), "todo")
        self.assertEqual(bm.transition_status("unblocked", {"resume_status": "ready"}), "ready")
        self.assertIs(bm.transition_status("unblocked", {}), bm._UNKNOWN)

    def test_kind_mapped_transitions(self):
        self.assertEqual(bm.transition_status("blocked", {"reason": "x"}), "blocked")
        self.assertEqual(bm.transition_status("completed", {}), "done")
        self.assertEqual(bm.transition_status("archived", {}), "archived")
        self.assertEqual(bm.transition_status("triaged", {"previous_status": "blocked"}), "triage")
        self.assertEqual(bm.transition_status("review_requested", {}), "review")

    def test_run_lifecycle_kinds_are_ambiguous(self):
        for kind in ("claimed", "spawned", "reclaimed", "gave_up", "timed_out",
                     "rate_limited", "crashed", "worker_lost", "spawn_failed",
                     "respawn_guarded"):
            self.assertIs(bm.transition_status(kind, {}), bm._UNKNOWN, kind)

    def test_decomposed_flips_root_to_todo(self):
        # Decompose sets the root card to todo in the same txn as the event;
        # the payload carries child_ids, never a status field.
        self.assertEqual(
            bm.transition_status("decomposed", {"child_ids": ["t_a"], "root_assignee": "glm"}),
            "todo",
        )

    def test_dependency_wait_is_not_a_transition(self):
        # dependency_wait holds a card in todo; it is hold evidence, not a
        # status change that breaks todo continuity.
        self.assertIsNone(bm.transition_status("dependency_wait", {"reason": "parent_not_done"}))

    def test_non_transition_kinds_are_ignored(self):
        for kind in ("heartbeat", "commented", "attached", "linked", "unlinked",
                     "edited", "assigned", "specified", "assignment_scored",
                     "owner_admitted", "worker_bound", "worker_result",
                     "block_loop_detected"):
            self.assertIsNone(bm.transition_status(kind, {"status": "todo"}), kind)


class TodoIntervalTests(unittest.TestCase):
    NOW = 1_000_000

    def test_positive_transition_control_t_1a6d8d6a(self):
        # Real t_1a6d8d6a: unblocked (status=todo, resume_status=ready) at event
        # 179202 / epoch 1796914961 is the todo entry, not creation and not
        # resume_status.
        now = 1797000000
        events = [
            event(179193, "created", 1796908752, {"status": "blocked"}),
            event(179194, "blocked", 1796908752, {"reason": "initial_status"}),
            event(179196, "edited", 1796914941, {}),
            event(179198, "assigned", 1796914951, {}),
            event(179201, "commented", 1796914961, {}),
            event(179202, "unblocked", 1796914961, {"status": "todo", "resume_status": "ready"}),
            event(179211, "commented", 1796915057, {}),
        ]
        info = bm.todo_interval(events, "todo", now)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["entry_event_id"], 179202)
        self.assertEqual(info["entry_epoch"], 1796914961)
        self.assertEqual(info["age_seconds"], now - 1796914961)

    def test_birth_is_not_an_implicit_hold(self):
        events = [event(1, "created", 900_000, {"status": "todo"}),
                  event(2, "linked", 900_001, {})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "birth")  # born todo, NOT hold
        self.assertIsNone(info["hold_reason"])
        self.assertEqual(info["entry_event_id"], 1)
        self.assertEqual(info["age_seconds"], 100_000)

    def test_explicit_hold_requires_dependency_wait_evidence(self):
        events = [event(1, "created", 800_000, {"status": "todo"}),
                  event(2, "dependency_wait", 820_000, {"reason": "parent_not_done"})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "hold")
        self.assertEqual(info["hold_reason"], "parent_not_done")
        self.assertEqual(info["hold_event_id"], 2)

    def test_reentry_from_blocked(self):
        events = [event(1, "created", 800_000, {"status": "todo"}),
                  event(2, "blocked", 850_000, {"reason": "x"}),
                  event(3, "unblocked", 950_000, {"status": "todo"})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["entry_event_id"], 3)
        self.assertEqual(info["age_seconds"], 50_000)

    def test_reentry_via_decompose(self):
        # t_cba6b1cc shape: blocked -> unblocked(todo) -> blocked(secret) ->
        # unblocked(no status -> ambiguous) -> decomposed (root->todo). The
        # decompose event is the confirmed latest todo entry — regression for
        # the 536h false positive that treated decompose as ambiguous.
        events = [event(178236, "created", 500_000, {"status": "blocked"}),
                  event(179426, "unblocked", 600_000, {"status": "todo"}),
                  event(181779, "blocked", 700_000, {"reason": "secret"}),
                  event(181978, "unblocked", 800_000, {}),
                  event(182009, "decomposed", self.NOW - 1800, {"child_ids": ["c1"]})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["entry_event_id"], 182009)
        self.assertEqual(info["age_seconds"], 1800)
        self.assertEqual(bm.todo_bucket(info["age_seconds"]), "silent")

    def test_dependency_wait_before_exit_is_not_current_hold(self):
        # BA: a dependency_wait predating the exit+re-entry must NOT be cited as
        # a current hold; the new spell is re-entry anchored at 182009.
        events = [event(179426, "unblocked", 1796957638, {"status": "todo"}),
                  event(179427, "dependency_wait", 1796957700, {"reason": "parent_not_done"}),
                  event(181779, "blocked", 1797039356, {"reason": "secret"}),
                  event(181978, "unblocked", 1797040766, {}),
                  event(182009, "decomposed", 1797040841, {"child_ids": ["c1"]})]
        info = bm.todo_interval(events, "todo", 1797040841 + 86400)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["entry_event_id"], 182009)
        self.assertIsNone(info["hold_reason"])
        self.assertIsNone(info["hold_event_id"])

    def test_t_cba6b1cc_182009_boundaries(self):
        # Frozen t_cba6b1cc prefix through 182009 (decomposed @ 1797040841):
        # silent at 23:59:59, warn at 24h, still warn at 47:59:59, dispose at 48h.
        entry = 1797040841
        events = [event(179426, "unblocked", entry - 100000, {"status": "todo"}),
                  event(181779, "blocked", entry - 90000, {"reason": "secret"}),
                  event(181978, "unblocked", entry - 80000, {}),
                  event(182009, "decomposed", entry, {"child_ids": ["c1"]})]

        def info_at(elapsed):
            return bm.todo_interval(events, "todo", entry + elapsed)

        self.assertEqual(info_at(86400)["entry_event_id"], 182009)
        self.assertEqual(info_at(86400)["entry_epoch"], entry)
        self.assertEqual(info_at(86400)["kind"], "re-entry")
        self.assertEqual(bm.todo_bucket(info_at(86399)["age_seconds"]), "silent")
        self.assertEqual(bm.todo_bucket(info_at(86400)["age_seconds"]), "warn")
        self.assertEqual(bm.todo_bucket(info_at(2 * 86400 - 1)["age_seconds"]), "warn")
        self.assertEqual(bm.todo_bucket(info_at(2 * 86400)["age_seconds"]), "dispose")

    def test_withheld_182009_is_unknown_not_creation_age(self):
        # Omit the decomposed 182009 entry after intervening work: the current
        # todo entry is unconfirmable -> unknown, never a creation-age interval.
        entry = 1797040841
        events = [event(179426, "unblocked", entry - 100000, {"status": "todo"}),
                  event(181779, "blocked", entry - 90000, {"reason": "secret"}),
                  event(181978, "unblocked", entry - 80000, {})]
        info = bm.todo_interval(events, "todo", entry + 2 * 86400)
        self.assertEqual(info["kind"], "unknown")
        self.assertIsNone(info["age_seconds"])
        self.assertIsNone(info["entry_event_id"])

    def test_withheld_all_todo_entries_is_unknown(self):
        # Withhold both 179426 and 182009: no confirmed todo entry -> unknown.
        events = [event(178236, "created", 1795111675, {"status": "blocked"}),
                  event(181779, "blocked", 1797039356, {"reason": "secret"}),
                  event(181978, "unblocked", 1797040766, {})]
        info = bm.todo_interval(events, "todo", 1797040841 + 2 * 86400)
        self.assertEqual(info["kind"], "unknown")
        self.assertIsNone(info["age_seconds"])

    def test_old_todo_exit_new_todo_under_24h_stays_silent(self):
        # old todo -> exit (blocked) -> re-enter todo 1h ago: fresh interval
        events = [event(1, "created", 100_000, {"status": "todo"}),
                  event(2, "blocked", 200_000, {"reason": "x"}),
                  event(3, "unblocked", self.NOW - 3600, {"status": "todo"})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["age_seconds"], 3600)
        self.assertEqual(bm.todo_bucket(info["age_seconds"]), "silent")

    def test_missing_latest_entry_after_intervening_work_is_unknown(self):
        # born todo, then claimed (intervening work) with no later confirmed
        # re-entry -> unknown, never a creation-age interval.
        events = [event(1, "created", 100_000, {"status": "todo"}),
                  event(2, "claimed", 200_000, {"run_id": 7})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "unknown")
        self.assertIsNone(info["age_seconds"])
        self.assertIsNone(info["entry_event_id"])

    def test_unknown_birth_without_status(self):
        events = [event(1, "created", 900_000, {"by": "auto-decomposer"}),
                  event(2, "linked", 900_001, {})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "unknown")
        self.assertIsNone(info["age_seconds"])

    def test_confirmed_reentry_after_ambiguous_claim(self):
        events = [event(1, "created", 800_000, {"status": "todo"}),
                  event(2, "claimed", 850_000, {"run_id": 7}),
                  event(3, "unblocked", 950_000, {"status": "todo"})]
        info = bm.todo_interval(events, "todo", self.NOW)
        self.assertEqual(info["kind"], "re-entry")
        self.assertEqual(info["entry_event_id"], 3)
        self.assertEqual(info["age_seconds"], 50_000)

    def test_non_todo_card_is_skipped(self):
        events = [event(1, "created", 900_000, {"status": "ready"})]
        self.assertIsNone(bm.todo_interval(events, "ready", self.NOW))


class TodoBucketTests(unittest.TestCase):
    def test_under_24h_is_silent_including_235959(self):
        self.assertEqual(bm.todo_bucket(0), "silent")
        self.assertEqual(bm.todo_bucket(86399), "silent")  # 23:59:59
        self.assertEqual(bm.todo_bucket(86400 - 1), "silent")

    def test_at_24h_warns(self):
        self.assertEqual(bm.todo_bucket(86400), "warn")
        self.assertEqual(bm.todo_bucket(86401), "warn")

    def test_at_48h_disposes(self):
        self.assertEqual(bm.todo_bucket(2 * 86400), "dispose")
        self.assertEqual(bm.todo_bucket(2 * 86400 + 1), "dispose")
        self.assertEqual(bm.todo_bucket(86400 * 2 - 1), "warn")

    def test_unknown(self):
        self.assertEqual(bm.todo_bucket(None), "unknown")


class TodoLineTests(unittest.TestCase):
    def test_silent_is_no_line(self):
        row = {"task_id": "t_a", "owner": "o", "bucket": "silent",
               "age_seconds": 100, "kind": "birth", "entry_event_id": 1,
               "hold_reason": None, "hold_event_id": None}
        self.assertIsNone(bm.format_todo_line(row))

    def test_warn_at_exactly_24h_includes_source_event_id(self):
        row = {"task_id": "t_a", "owner": "o", "bucket": "warn",
               "age_seconds": 86400, "kind": "re-entry", "entry_event_id": 7,
               "hold_reason": None, "hold_event_id": None}
        self.assertEqual(
            bm.format_todo_line(row),
            "TODO t_a — o must record the wait reason: todo for 1d00h00m (re-entry; source event 7).",
        )

    def test_dispose_at_exactly_48h_includes_source_event_id(self):
        row = {"task_id": "t_a", "owner": "o", "bucket": "dispose",
               "age_seconds": 2 * 86400, "kind": "birth", "entry_event_id": 9,
               "hold_reason": None, "hold_event_id": None}
        self.assertEqual(
            bm.format_todo_line(row),
            "TODO t_a — o must dispose of the card: todo for 2d00h00m (birth; source event 9).",
        )

    def test_hold_line_surfaces_reason(self):
        row = {"task_id": "t_a", "owner": "o", "bucket": "warn",
               "age_seconds": 90000, "kind": "hold", "entry_event_id": 1,
               "hold_reason": "parent_not_done", "hold_event_id": 5}
        self.assertEqual(
            bm.format_todo_line(row),
            "TODO t_a — o must record the wait reason: held for 1d01h00m (parent_not_done; source event 5).",
        )

    def test_unknown_line(self):
        row = {"task_id": "t_a", "owner": "o", "bucket": "unknown",
               "age_seconds": None, "kind": "unknown", "entry_event_id": None,
               "hold_reason": None, "hold_event_id": None}
        self.assertEqual(
            bm.format_todo_line(row),
            "TODO t_a — o: todo age unknown.",
        )

    def test_unknown_line_is_informational_not_instruction(self):
        # BA: unknown is informational only — never the >=24h wait-reason request.
        row = {"task_id": "t_a", "owner": "o", "bucket": "unknown",
               "age_seconds": None, "kind": "unknown", "entry_event_id": None,
               "hold_reason": None, "hold_event_id": None}
        self.assertNotIn("record the wait reason", bm.format_todo_line(row))
        self.assertNotIn("dispose", bm.format_todo_line(row))

    def test_format_age(self):
        self.assertEqual(bm.format_age(0), "00h00m00s")
        self.assertEqual(bm.format_age(86399), "23h59m59s")
        self.assertEqual(bm.format_age(86400), "1d00h00m")
        self.assertEqual(bm.format_age(2 * 86400 + 3600), "2d01h00m")
        self.assertEqual(bm.format_age(None), "unknown")


class RateLimitAlertTests(unittest.TestCase):
    def test_two_consecutive_no_alert(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200)]
        self.assertEqual(bm.rate_limit_alerts(runs), [])

    def test_three_consecutive_triggers(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(len(alerts), 1)
        a = alerts[0]
        self.assertEqual(a["task_id"], "t")
        self.assertEqual(a["profile"], "a")
        self.assertEqual(a["count"], 3)
        self.assertEqual(a["run_ids"], [1, 2, 3])
        self.assertEqual(a["triggered_at_run"], 3)
        self.assertEqual(a["state"], "active")
        self.assertIsNone(a["cleared_at_run"])

    def test_blocked_resets_count_but_does_not_clear_alert(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300),
                run(4, "t", "a", "blocked", 400)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["state"], "active")       # still unresolved
        self.assertIsNone(alerts[0]["cleared_at_run"])
        self.assertEqual(alerts[0]["count"], 3)              # streak count frozen

    def test_reclaimed_does_not_clear_alert(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300),
                run(4, "t", "a", "reclaimed", 400)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(alerts[0]["state"], "active")
        self.assertIsNone(alerts[0]["cleared_at_run"])

    def test_only_completed_clears_alert(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300),
                run(4, "t", "a", "blocked", 400),
                run(5, "t", "a", "reclaimed", 500),
                run(6, "t", "a", "completed", 600)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["state"], "historical")
        self.assertEqual(alerts[0]["cleared_at_run"], 6)

    def test_cross_profile_completion_clears(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300),
                run(4, "t", "b", "completed", 400)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["profile"], "a")
        self.assertEqual(alerts[0]["state"], "historical")
        self.assertEqual(alerts[0]["cleared_at_run"], 4)

    def test_profile_change_resets_count(self):
        # profile a reaches 3 (triggers), then profile b rate-limits: a's streak
        # breaks (new streak for b, below threshold -> not reported).
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "rate_limited", 300),
                run(4, "t", "b", "rate_limited", 400)]
        alerts = bm.rate_limit_alerts(runs)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["profile"], "a")
        self.assertEqual(alerts[0]["state"], "active")
        self.assertIsNone(alerts[0]["cleared_at_run"])

    def test_intervening_other_outcome_resets_count_before_threshold(self):
        runs = [run(1, "t", "a", "rate_limited", 100),
                run(2, "t", "a", "rate_limited", 200),
                run(3, "t", "a", "completed", 300),
                run(4, "t", "a", "rate_limited", 400),
                run(5, "t", "a", "rate_limited", 500)]
        self.assertEqual(bm.rate_limit_alerts(runs), [])  # never 3 consecutive

    def test_legitimate_completion_not_flagged(self):
        runs = [run(1, "t", "a", "completed", 100),
                run(2, "t", "a", "completed", 200)]
        self.assertEqual(bm.rate_limit_alerts(runs), [])

    def test_alert_row_carries_count_ids_timestamps(self):
        runs = [run(1, "t", "a", "rate_limited", 100, 110),
                run(2, "t", "a", "rate_limited", 200, 210),
                run(3, "t", "a", "rate_limited", 300, 310)]
        a = bm.rate_limit_alerts(runs)[0]
        self.assertEqual(a["count"], 3)
        self.assertEqual(a["run_ids"], [1, 2, 3])
        self.assertEqual(a["first_started_at"], 100)
        self.assertEqual(a["last_ended_at"], 310)


class RateLimitLineTests(unittest.TestCase):
    def test_active_line(self):
        a = {"task_id": "t", "profile": "a", "count": 3, "run_ids": [1, 2, 3],
             "triggered_at_run": 3, "cleared_at_run": None, "state": "active",
             "first_started_at": 100, "last_ended_at": 310}
        self.assertEqual(
            bm.format_alert_line(a),
            "RATE-LIMIT t (a): 3 consecutive rate-limited runs (1, 2, 3); "
            "triggered at run 3; "
            "from 1970-01-01T00:01:40Z to 1970-01-01T00:05:10Z; unresolved.",
        )

    def test_active_line_renders_timestamps(self):
        # AC2: the streak row must carry human-readable UTC first/last timestamps.
        a = {"task_id": "t", "profile": "a", "count": 3, "run_ids": [1, 2, 3],
             "triggered_at_run": 3, "cleared_at_run": None, "state": "active",
             "first_started_at": 1796992637, "last_ended_at": 1796993737}
        line = bm.format_alert_line(a)
        self.assertIn("from 2026-12-11T12:37:17Z to 2026-12-11T12:55:37Z", line)

    def test_historical_line(self):
        a = {"task_id": "t", "profile": "a", "count": 39,
             "run_ids": list(range(3371, 3410)), "triggered_at_run": 3373,
             "cleared_at_run": 3413, "state": "historical",
             "first_started_at": 1796992637, "last_ended_at": 1797013031}
        line = bm.format_alert_line(a)
        self.assertIn("RATE-LIMIT t (a): 39 consecutive rate-limited runs", line)
        self.assertIn("triggered at run 3373", line)
        self.assertIn("cleared at run 3413", line)
        self.assertIn("3371", line)
        self.assertIn("3409", line)
        self.assertIn(f"from {bm.format_timestamp(1796992637)} "
                      f"to {bm.format_timestamp(1797013031)}", line)

    def test_format_timestamp(self):
        self.assertEqual(bm.format_timestamp(0), "1970-01-01T00:00:00Z")
        self.assertEqual(bm.format_timestamp(1797040841), "2026-12-12T02:00:41Z")
        self.assertEqual(bm.format_timestamp(None), "unknown")


class ReplayTests(unittest.TestCase):
    """Two historical replays from the real board."""

    def _t_1805eec6_runs(self):
        def r(i, outcome, profile="datatradr-glm", start=1797038980):
            return run(i, "t_1805eec6", profile, outcome, start, start + 60)
        return [
            run(3424, "t_1805eec6", "datatradr-deepseek", "review_requested", 1797037370, 1797038883),
            r(3434, "rate_limited", start=1797038980),
            r(3440, "rate_limited", start=1797039707),
            r(3442, "rate_limited", start=1797040074),
            r(3445, "blocked", start=1797040440),
            r(3452, "reclaimed", start=1797040869),
            r(3453, "completed", start=1797040922),
        ]

    def test_t_1805eec6_prefixes(self):
        full = self._t_1805eec6_runs()
        # through 3440: two rate-limited -> no alert
        self.assertEqual(bm.rate_limit_alerts([r for r in full if r["id"] <= 3440]), [])
        # through 3442: third rate-limited -> triggers
        a = bm.rate_limit_alerts([r for r in full if r["id"] <= 3442])[0]
        self.assertEqual(a["triggered_at_run"], 3442)
        self.assertIsNone(a["cleared_at_run"])
        # through 3445 (blocked): still unresolved
        a = bm.rate_limit_alerts([r for r in full if r["id"] <= 3445])[0]
        self.assertIsNone(a["cleared_at_run"])
        self.assertEqual(a["state"], "active")
        # through 3452 (reclaimed): still unresolved
        a = bm.rate_limit_alerts([r for r in full if r["id"] <= 3452])[0]
        self.assertIsNone(a["cleared_at_run"])
        # full: only 3453 completed clears
        a = bm.rate_limit_alerts(full)[0]
        self.assertEqual(a["cleared_at_run"], 3453)
        self.assertEqual(a["state"], "historical")

    def test_t_0d15d475_replay(self):
        runs = [run(i, "t_0d15d475", "datatradr-appdev", "rate_limited",
                     1796992637 + (i - 3371) * 500,
                     1796992637 + (i - 3371) * 500 + 200)
                for i in range(3371, 3410)]
        runs.append(run(3413, "t_0d15d475", "fable", "completed", 1797012841, 1797013031))
        # no alert through 3372
        self.assertEqual(bm.rate_limit_alerts([r for r in runs if r["id"] <= 3372]), [])
        # first eligible at 3373
        a = bm.rate_limit_alerts([r for r in runs if r["id"] <= 3373])[0]
        self.assertEqual(a["triggered_at_run"], 3373)
        self.assertIsNone(a["cleared_at_run"])
        # full: 39 consecutive, cleared by cross-profile completion 3413
        a = bm.rate_limit_alerts(runs)[0]
        self.assertEqual(a["count"], 39)
        self.assertEqual(a["profile"], "datatradr-appdev")
        self.assertEqual(a["run_ids"][0], 3371)
        self.assertEqual(a["run_ids"][-1], 3409)
        self.assertEqual(a["cleared_at_run"], 3413)
        self.assertEqual(a["state"], "historical")

    def test_live_board_replays(self):
        db = bm.default_board_db_path()
        if not Path(db).exists():
            self.skipTest("live kanban.db not present")
        con = bm.connect_readonly(db)
        try:
            rows = con.execute(
                "SELECT id, task_id, profile, outcome, started_at, ended_at "
                "FROM task_runs WHERE task_id IN ('t_0d15d475','t_1805eec6') ORDER BY task_id, id"
            ).fetchall()
        finally:
            con.close()
        by_task = {}
        for r in rows:
            by_task.setdefault(r[1], []).append(
                {"id": r[0], "task_id": r[1], "profile": r[2], "outcome": r[3],
                 "started_at": r[4], "ended_at": r[5]}
            )
        for tid in ("t_0d15d475", "t_1805eec6"):
            if tid not in by_task:
                self.skipTest(f"{tid} runs not present")
        a = bm.rate_limit_alerts(by_task["t_0d15d475"])[0]
        self.assertEqual(a["triggered_at_run"], 3373)
        self.assertEqual(a["state"], "historical")
        a = bm.rate_limit_alerts(by_task["t_1805eec6"])[0]
        self.assertEqual(a["triggered_at_run"], 3442)
        self.assertEqual(a["cleared_at_run"], 3453)
        self.assertEqual(a["state"], "historical")


class SqliteReadOnlyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="bm-test-")
        self.addCleanup(self._tmp.cleanup)

    def _db_with(self, todo_task=None, events=(), runs=(), comments=()):
        inserts = []
        if todo_task:
            tid, assignee, created_by = todo_task
            inserts.append(
                f"INSERT INTO tasks (id, status, assignee, created_by) "
                f"VALUES ('{tid}', 'todo', {_q(assignee)}, {_q(created_by)})"
            )
        for e in events:
            eid, tid, kind, created_at, payload = e
            p = json.dumps(payload) if payload is not None else "NULL"
            inserts.append(
                f"INSERT INTO task_events (id, task_id, kind, payload, created_at) "
                f"VALUES ({eid}, '{tid}', '{kind}', {_q(p)}, {created_at})"
            )
        for r in runs:
            inserts.append(
                f"INSERT INTO task_runs (id, task_id, profile, outcome, started_at, ended_at) "
                f"VALUES ({r[0]}, '{r[1]}', '{r[2]}', '{r[3]}', {r[4]}, {r[5]})"
            )
        for c in comments:
            inserts.append(
                f"INSERT INTO task_comments (id, task_id, author, body, created_at) "
                f"VALUES ({c[0]}, '{c[1]}', '{c[2]}', 'x', {c[3]})"
            )
        return make_db(self._tmp.name, inserts)

    def test_readonly_connection_blocks_writes(self):
        db = self._db_with()
        con = bm.connect_readonly(db)
        with self.assertRaises(sqlite3.OperationalError):
            con.execute("INSERT INTO tasks (id, status) VALUES ('t_x', 'todo')")
        con.close()

    def test_monitor_report_renders_sections(self):
        db = self._db_with(
            todo_task=("t_00000001", "owner", None),
            events=[(1, "t_00000001", "created", 100, {"status": "todo"})],
            runs=[(1, "t_00000002", "a", "rate_limited", 100, 110),
                  (2, "t_00000002", "a", "rate_limited", 200, 210),
                  (3, "t_00000002", "a", "rate_limited", 300, 310)],
        )
        report = bm.build_monitor_report(db, now_epoch=1_000_000)
        self.assertIn("TODO aging", report)
        self.assertIn("Rate-limit alert", report)
        self.assertIn("t_00000001", report)
        self.assertIn("t_00000002", report)

    def test_report_output_at_24h_and_48h_boundaries(self):
        # born-todo card; assert the exact warn/dispose lines at the boundaries.
        db = self._db_with(
            todo_task=("t_00000001", "owner", None),
            events=[(7, "t_00000001", "created", 1_000_000 - 86400, {"status": "todo"})],
        )
        warn = bm.build_monitor_report(db, now_epoch=1_000_000)
        self.assertIn(
            "TODO t_00000001 — owner must record the wait reason: "
            "todo for 1d00h00m (birth; source event 7).",
            warn,
        )
        db2 = self._db_with(
            todo_task=("t_00000001", "owner", None),
            events=[(7, "t_00000001", "created", 1_000_000 - 2 * 86400, {"status": "todo"})],
        )
        dispose = bm.build_monitor_report(db2, now_epoch=1_000_000)
        self.assertIn(
            "TODO t_00000001 — owner must dispose of the card: "
            "todo for 2d00h00m (birth; source event 7).",
            dispose,
        )

    def test_decomposed_182009_boundary_report_cites_event(self):
        # Frozen t_cba6b1cc prefix through 182009: warn/dispose must cite 182009.
        entry = 1797040841
        db = self._db_with(
            todo_task=("t_cba6b1cc", "datatradr-glm", None),
            events=[(179426, "t_cba6b1cc", "unblocked", entry - 100000, {"status": "todo"}),
                    (181779, "t_cba6b1cc", "blocked", entry - 90000, {"reason": "secret"}),
                    (181978, "t_cba6b1cc", "unblocked", entry - 80000, {}),
                    (182009, "t_cba6b1cc", "decomposed", entry, {"child_ids": ["c1"]})],
        )
        warn = bm.build_monitor_report(db, now_epoch=entry + 86400)
        self.assertIn(
            "TODO t_cba6b1cc — datatradr-glm must record the wait reason: "
            "todo for 1d00h00m (re-entry; source event 182009).",
            warn,
        )
        dispose = bm.build_monitor_report(db, now_epoch=entry + 2 * 86400)
        self.assertIn(
            "TODO t_cba6b1cc — datatradr-glm must dispose of the card: "
            "todo for 2d00h00m (re-entry; source event 182009).",
            dispose,
        )

    def test_withheld_182009_report_is_informational_unknown(self):
        # Withhold 182009 after intervening work: informational unknown, no
        # 24h/48h instruction, regardless of the (large) creation-age gap.
        entry = 1797040841
        db = self._db_with(
            todo_task=("t_cba6b1cc", "datatradr-glm", None),
            events=[(179426, "t_cba6b1cc", "unblocked", entry - 100000, {"status": "todo"}),
                    (181779, "t_cba6b1cc", "blocked", entry - 90000, {"reason": "secret"}),
                    (181978, "t_cba6b1cc", "unblocked", entry - 80000, {})],
        )
        report = bm.build_monitor_report(db, now_epoch=entry + 2 * 86400)
        self.assertIn("TODO t_cba6b1cc — datatradr-glm: todo age unknown.", report)
        self.assertNotIn("record the wait reason", report)
        self.assertNotIn("dispose", report)

    def test_unrelated_task_does_not_reset(self):
        db = self._db_with(
            runs=[(1, "t_00000001", "a", "rate_limited", 100, 110),
                  (2, "t_00000001", "a", "rate_limited", 200, 210),
                  (3, "t_00000001", "a", "rate_limited", 300, 310),
                  (4, "t_00000002", "a", "completed", 250, 260)],
        )
        report = bm.build_monitor_report(db, now_epoch=1_000_000)
        self.assertIn("RATE-LIMIT t_00000001 (a): 3 consecutive rate-limited runs", report)
        self.assertIn("unresolved", report)
        self.assertNotIn("cleared at run", report)

    def test_incomplete_read_fails_closed(self):
        missing = str(Path(self._tmp.name) / "nope.db")
        out = StringIO()
        with redirect_stdout(out):
            code = bm.main(["--db", missing, "--receipt-dir", self._tmp.name])
        self.assertNotEqual(code, 0)
        text = out.getvalue()
        self.assertIn("Board read incomplete", text)
        self.assertIn("take no action", text)

    def test_dry_run_writes_no_receipt(self):
        db = self._db_with(todo_task=("t_00000001", "owner", None))
        out = StringIO()
        with redirect_stdout(out):
            code = bm.main(["--db", str(db), "--dry-run", "--now", "1000000"])
        self.assertEqual(code, 0)
        self.assertNotIn("Script execution receipt:", out.getvalue())
        self.assertEqual(list(Path(self._tmp.name).glob("*.txt")), [])

    def test_cli_writes_receipt_when_not_dry_run(self):
        db = self._db_with(todo_task=("t_00000001", "owner", None))
        out = StringIO()
        with redirect_stdout(out):
            code = bm.main(["--db", str(db), "--receipt-dir", self._tmp.name, "--now", "1000000"])
        self.assertEqual(code, 0)
        self.assertIn("Script execution receipt:", out.getvalue())
        receipts = list(Path(self._tmp.name).glob("*.txt"))
        self.assertEqual(len(receipts), 1)
        self.assertIn("TODO aging", receipts[0].read_text(encoding="utf-8"))

    def test_env_override_pins_database(self):
        db = self._db_with(todo_task=("t_00000001", "owner", None))
        env = dict(os.environ, HERMES_KANBAN_DB=str(db))
        old = dict(os.environ)
        os.environ.clear()
        os.environ.update(env)
        try:
            self.assertEqual(Path(str(bm.default_board_db_path())), Path(db))
        finally:
            os.environ.clear()
            os.environ.update(old)


if __name__ == "__main__":
    unittest.main()
