"""Red-first tests for the deterministic board-recovery decision formatter.

Covers, in order of authority:
  1. FixtureDecisionTests  — the acceptance fixture (unanswered-question-fixture.json).
  2. OwnerContractTests    — the owner comment contract edge cases (authorship,
                             latest-by-real-comment-ID, no text eval, malformed /
                             ambiguous records never revive an old question).
  3. SqliteReadOnlyTests   — read-only sqlite mode=ro default board snapshot +
                             owner-authored public_report comments straight from
                             task_comments bodies; no mutation.
  4. ReceiptCompatTests    — snapshot summary + receipt compatibility with the
                             existing board_recovery_check.py output shape.

Run from this directory:
    python3 -m unittest test_board_decision_formatter -v

No board mutations, no cron triggers, no external services. Temporary sqlite
databases and receipts are created under the system temp dir only.
"""

import json
import hashlib
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import board_decision_formatter as bdf  # noqa: E402  (module under test)

FIXTURE_PATH = HERE / "unanswered-question-fixture.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

# The synthetic fixture card: label from the fixture's "task" field, and the
# card owner the fixture's expected strings address ("Owner must record ...").
FIXTURE_LABEL = FIXTURE["task"]
FIXTURE_OWNER = "Owner"

RECEIPT_NAME_RE = re.compile(r"^\d{8}T\d{6}\.\d{6}Z\.txt$")
SNAPSHOT_LINE_RE = re.compile(
    r"^@datatradr-pm — .{0,40}board recovery check \(default board\)\. "
    r"(running|ready|blocked|triage): \d+ \((none|t_[0-9a-f]+(, t_[0-9a-f]+)*)\)"
    r"(; (running|ready|blocked|triage): \d+ \((none|t_[0-9a-f]+(, t_[0-9a-f]+)*)\))*$"
)
CARD_ID_RE = re.compile(r"^t_[0-9a-f]+$")


def resolved_cases():
    """Fixture cases with extends_case/append_comment resolved to comment lists."""
    out = []
    for case in FIXTURE["cases"]:
        if "extends_case" in case:
            base = out[case["extends_case"]]
            comments = list(base["comments"]) + [case["append_comment"]]
        else:
            comments = list(case["comments"])
        out.append(
            {
                "comments": comments,
                "expected": case["expected"],
                "must_not_contain": case.get("must_not_contain", []),
            }
        )
    return out


def fixture_comments_to_rows(comments):
    """Fixture comment dicts -> formatter comment rows (real body-parsing path)."""
    return [
        {
            "id": c["id"],
            "author": FIXTURE_OWNER,
            "body": json.dumps({"public_report": c["public_report"]}),
        }
        for c in comments
    ]


def pr_question(**overrides):
    report = {
        "state": "question",
        "fact": "Offline checks passed.",
        "blocker": "No staging release decision.",
        "question": "Release the fixture to staging or defer?",
        "a": "Release for staging validation only.",
        "b": "Defer; keep the fixture offline.",
        "recommendation": "B until a staging reviewer is available.",
    }
    report.update(overrides)
    return report


def pr_decided(**overrides):
    report = {"state": "decided", "decision": "B: defer.", "next": "Owner retains the fixture offline."}
    report.update(overrides)
    return report


def row(cid, author, payload, raw=None):
    """Build a comment row; payload is a public_report dict unless raw is given."""
    body = raw if raw is not None else json.dumps({"public_report": payload})
    return {"id": cid, "author": author, "body": body}


def make_db(dirpath, tasks, comments, filename="kanban.db"):
    """Create a synthetic kanban DB with the real tasks/task_comments schema."""
    db = Path(dirpath) / filename
    con = sqlite3.connect(db)
    con.executescript(
        """
        CREATE TABLE tasks (
            id TEXT, title TEXT, body TEXT, assignee TEXT, status TEXT,
            priority INTEGER, created_by TEXT, created_at INTEGER
        );
        CREATE TABLE task_comments (
            id INTEGER, task_id TEXT, author TEXT, body TEXT, created_at INTEGER
        );
        """
    )
    con.executemany(
        "INSERT INTO tasks (id, title, assignee, status, priority, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
        [
            (
                t["id"],
                t.get("title", "title"),
                t.get("assignee"),
                t["status"],
                t.get("priority"),
                t.get("created_by"),
                t.get("created_at"),
            )
            for t in tasks
        ],
    )
    con.executemany(
        "INSERT INTO task_comments (id, task_id, author, body) VALUES (?,?,?,?)",
        [(c["id"], c["task_id"], c["author"], c["body"]) for c in comments],
    )
    con.commit()
    con.close()
    return db


class FixtureDecisionTests(unittest.TestCase):
    """The acceptance fixture: exactly the expected strings, byte for byte."""

    def test_fixture_cases_produce_expected_lines(self):
        cases = resolved_cases()
        for idx, case in enumerate(cases):
            with self.subTest(case=idx):
                card = {
                    "label": FIXTURE_LABEL,
                    "owner": FIXTURE_OWNER,
                    "comments": fixture_comments_to_rows(case["comments"]),
                }
                lines = bdf.format_cards([card])
                self.assertEqual(len(lines), 1)
                self.assertEqual(lines[0], case["expected"])
                for banned in case["must_not_contain"]:
                    self.assertNotIn(banned, lines[0])

    def test_case_3_malformed_newer_record_never_revives_question(self):
        case = resolved_cases()[3]
        card = {
            "label": FIXTURE_LABEL,
            "owner": FIXTURE_OWNER,
            "comments": fixture_comments_to_rows(case["comments"]),
        }
        line = bdf.format_cards([card])[0]
        self.assertEqual(line, "Owner must record a corrected decision. (comment 2)")
        self.assertNotIn("Release the fixture to staging or defer?", line)
        self.assertNotIn("Question 1", line)


class OwnerContractTests(unittest.TestCase):
    """Owner comment contract: authorship, latest-by-real-ID, no text eval."""

    def test_owner_authorship_required(self):
        comments = [row(1, "bystander", pr_question())]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record the missing-input question; no question relayed.")

    def test_plain_prose_owner_comment_is_not_a_record(self):
        # A plain-prose owner comment after a recorded question: the prose is
        # not evaluated and must not suppress or alter the question.
        comments = [row(1, "owner", pr_question()), row(2, "owner", None, raw="Still thinking about it.")]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertTrue(line.startswith("Question 1 — t_aa:"))
        self.assertIn("(comment 1)", line)

    def test_newer_bystander_comment_does_not_suppress_question(self):
        comments = [row(1, "owner", pr_question()), row(2, "someone-else", pr_decided())]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertTrue(line.startswith("Question 1 — t_aa:"))

    def test_newer_malformed_json_body_does_not_revive_older_question(self):
        # A brace-leading owner comment that is not valid JSON is a broken
        # record attempt: name the owner, never fall back to the old question.
        comments = [row(1, "owner", pr_question()), row(2, "owner", None, raw='{"public_report": {"state":')]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 2)")
        self.assertNotIn("Release the fixture to staging or defer?", line)

    def test_decided_then_broken_record_does_not_revive_question(self):
        # question -> decided (suppresses) -> broken newer record: stays suppressed.
        comments = [
            row(1, "owner", pr_question()),
            row(2, "owner", pr_decided()),
            row(3, "owner", None, raw="{not json"),
        ]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 3)")

    def test_unknown_state_is_malformed(self):
        comments = [row(1, "owner", {"state": "maybe", "decision": "B: defer.", "next": "Hold."})]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 1)")

    def test_cross_state_fields_are_malformed(self):
        comments = [row(1, "owner", pr_decided(question="Release it?"))]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 1)")

    def test_unknown_keys_are_malformed(self):
        comments = [row(1, "owner", pr_decided(extra="note"))]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 1)")

    def test_missing_required_question_field_is_malformed(self):
        report = pr_question()
        del report["recommendation"]
        comments = [row(1, "owner", report)]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 1)")

    def test_non_string_field_is_malformed(self):
        comments = [row(1, "owner", pr_decided(decision=3))]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "owner must record a corrected decision. (comment 1)")

    def test_latest_by_integer_comment_id(self):
        # Comment 10 is newer than comment 9: numeric comparison, not string.
        comments = [row(9, "owner", pr_question()), row(10, "owner", pr_decided())]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertEqual(line, "No user action — t_aa: B: defer. Owner retains the fixture offline. (comment 10)")

    def test_records_quoted_verbatim(self):
        report = pr_question(fact="Fact  one.", blocker="Blocker two.")
        comments = [row(1, "owner", report)]
        line = bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])[0]
        self.assertIn("Fact  one. Blocker two.", line)

    def test_question_numbering_across_cards(self):
        cards = [
            {"label": "t_aa", "owner": "o", "comments": [row(1, "o", pr_question())]},
            {"label": "t_bb", "owner": "o", "comments": [row(2, "o", pr_decided())]},
            {"label": "t_cc", "owner": "o", "comments": [row(3, "o", pr_question())]},
        ]
        lines = bdf.format_cards(cards)
        self.assertTrue(lines[0].startswith("Question 1 — t_aa:"))
        self.assertTrue(lines[1].startswith("No user action — t_bb:"))
        self.assertTrue(lines[2].startswith("Question 2 — t_cc:"))

    def test_non_integer_comment_id_fails_closed(self):
        comments = [{"id": "x", "author": "owner", "body": "{}"}]
        with self.assertRaises(ValueError):
            bdf.format_cards([{"label": "t_aa", "owner": "owner", "comments": comments}])


class SqliteReadOnlyTests(unittest.TestCase):
    """Read-only mode=ro sqlite snapshot + decision lines end to end."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="bdf-test-")
        self.addCleanup(self._tmp.cleanup)
        self.tasks = [
            {"id": "t_00000001", "status": "running", "assignee": "runner"},
            {"id": "t_00000002", "status": "ready", "assignee": "readyowner"},
            {"id": "t_00000003", "status": "blocked", "assignee": "blockedowner"},
            {"id": "t_00000004", "status": "triage", "assignee": "triageowner"},
            {"id": "t_00000005", "status": "triage", "assignee": "quietowner"},
        ]
        self.comments = [
            # blocked card: owner question record in the comment body
            {
                "id": 101,
                "task_id": "t_00000003",
                "author": "blockedowner",
                "body": json.dumps({"public_report": pr_question()}),
            },
            # triage card: question then owner decision -> suppressed
            {
                "id": 201,
                "task_id": "t_00000004",
                "author": "triageowner",
                "body": json.dumps({"public_report": pr_question()}),
            },
            {
                "id": 202,
                "task_id": "t_00000004",
                "author": "triageowner",
                "body": json.dumps({"public_report": pr_decided()}),
            },
            # ready card has a question record but must NOT be evaluated
            {
                "id": 301,
                "task_id": "t_00000002",
                "author": "readyowner",
                "body": json.dumps({"public_report": pr_question()}),
            },
        ]
        self.db = make_db(self._tmp.name, self.tasks, self.comments)

    def test_snapshot_status_map(self):
        snap = bdf.snapshot(self.db)
        self.assertEqual(
            snap,
            {
                "running": ["t_00000001"],
                "ready": ["t_00000002"],
                "blocked": ["t_00000003"],
                "triage": ["t_00000004", "t_00000005"],
            },
        )

    def test_snapshot_line_format(self):
        line = bdf.format_snapshot_line(bdf.snapshot(self.db))
        self.assertTrue(SNAPSHOT_LINE_RE.match(line), line)
        self.assertEqual(
            line,
            "@datatradr-pm — Four-hour board recovery check (default board). "
            "running: 1 (t_00000001); ready: 1 (t_00000002); "
            "blocked: 1 (t_00000003); triage: 2 (t_00000004, t_00000005)",
        )

    def test_decision_lines_end_to_end(self):
        lines = bdf.decision_lines(self.db)
        self.assertEqual(len(lines), 3)  # blocked + two triage cards only
        self.assertTrue(lines[0].startswith("Question 1 — t_00000003:"))
        self.assertIn("(comment 101)", lines[0])
        self.assertEqual(
            lines[1],
            "No user action — t_00000004: B: defer. Owner retains the fixture offline. (comment 202)",
        )
        self.assertEqual(lines[2], "quietowner must record the missing-input question; no question relayed.")

    def test_decision_statuses_ordered_blocked_then_triage_then_id(self):
        lines = bdf.decision_lines(self.db)
        # blocked first, then triage by card order; the missing line for
        # t_00000005 (owner quietowner, no comments) lands last.
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("Question 1 — t_00000003:"))
        self.assertTrue(lines[1].startswith("No user action — t_00000004:"))
        self.assertEqual(lines[2], "quietowner must record the missing-input question; no question relayed.")

    def test_readonly_connection_blocks_writes(self):
        con = bdf.connect_readonly(self.db)
        with self.assertRaises(sqlite3.OperationalError):
            con.execute("INSERT INTO task_comments (id, task_id, author, body) VALUES (999, 'x', 'y', 'z')")
        con.close()

    def test_no_mutation_of_database_file(self):
        before = hashlib.sha256(Path(self.db).read_bytes()).hexdigest()
        files_before = sorted(p.name for p in Path(self._tmp.name).iterdir())
        bdf.build_report(self.db)
        after = hashlib.sha256(Path(self.db).read_bytes()).hexdigest()
        files_after = sorted(p.name for p in Path(self._tmp.name).iterdir())
        self.assertEqual(before, after)
        self.assertEqual(files_before, files_after)

    def test_env_override_pins_database(self):
        env = dict(os.environ, HERMES_KANBAN_DB=str(self.db))
        old = dict(os.environ)
        os.environ.clear()
        os.environ.update(env)
        try:
            self.assertEqual(Path(str(bdf.default_board_db_path())), Path(self.db))
            self.assertEqual(bdf.snapshot(None), bdf.snapshot(self.db))
        finally:
            os.environ.clear()
            os.environ.update(old)

    def test_fail_closed_on_unexpected_card_id(self):
        bad_db = Path(self._tmp.name) / "bad.db"
        con = sqlite3.connect(bad_db)
        con.executescript(
            "CREATE TABLE tasks (id TEXT, title TEXT, body TEXT, assignee TEXT, status TEXT, "
            "priority INTEGER, created_by TEXT, created_at INTEGER); "
            "CREATE TABLE task_comments (id INTEGER, task_id TEXT, author TEXT, body TEXT, created_at INTEGER);"
        )
        con.execute("INSERT INTO tasks (id, status, assignee) VALUES ('NOT_A_CARD', 'triage', 'o')")
        con.commit()
        con.close()
        with self.assertRaises(ValueError):
            bdf.snapshot(bad_db)

    def test_owner_falls_back_to_created_by(self):
        # t_00000005 has no comments; clear its assignee so created_by must
        # be the named owner.
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET assignee = NULL, created_by = 'creator' WHERE id = 't_00000005'")
        con.commit()
        con.close()
        lines = bdf.decision_lines(self.db)
        self.assertIn("creator must record the missing-input question; no question relayed.", lines)

    def test_unresolvable_owner_fails_closed(self):
        # A decision card with neither assignee nor created_by must fail the
        # whole report closed (no partial report, no invented owner).
        con = sqlite3.connect(self.db)
        con.execute("UPDATE tasks SET assignee = NULL, created_by = NULL WHERE id = 't_00000005'")
        con.commit()
        con.close()
        with self.assertRaises(ValueError):
            bdf.decision_lines(self.db)
        out = StringIO()
        with redirect_stdout(out):
            code = bdf.main(["--db", str(self.db), "--receipt-dir", self._tmp.name])
        self.assertEqual(code, 1)
        self.assertIn("Board read incomplete (ValueError); take no action.", out.getvalue())

    def test_snapshot_orders_like_the_cli(self):
        # `hermes kanban list` default order is priority DESC, created_at ASC
        # (receipts confirm: t_643dda8f, t_3002c1d2, t_3f5a254e). The snapshot
        # must reproduce that order, with id as deterministic tiebreaker.
        tasks = [
            {"id": "t_0000000a", "status": "triage", "assignee": "o", "priority": 0, "created_at": 200},
            {"id": "t_0000000b", "status": "triage", "assignee": "o", "priority": 2, "created_at": 300},
            {"id": "t_0000000c", "status": "triage", "assignee": "o", "priority": 2, "created_at": 100},
        ]
        db = make_db(self._tmp.name, tasks, [], filename="order.db")
        snap = bdf.snapshot(db)
        self.assertEqual(snap["triage"], ["t_0000000c", "t_0000000b", "t_0000000a"])
        line = bdf.format_snapshot_line(snap)
        self.assertIn("triage: 3 (t_0000000c, t_0000000b, t_0000000a)", line)

    def test_build_report_shape(self):
        report = bdf.build_report(self.db)
        lines = report.splitlines()
        self.assertTrue(SNAPSHOT_LINE_RE.match(lines[0]), lines[0])
        self.assertEqual(len(lines), 4)  # snapshot + 3 decision lines
        self.assertTrue(lines[1].startswith("Question 1 — t_00000003:"))


class ReceiptCompatTests(unittest.TestCase):
    """Snapshot summary + receipt compatibility with the existing script."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="bdf-receipt-")
        self.addCleanup(self._tmp.cleanup)
        self.db = make_db(
            self._tmp.name,
            [
                {"id": "t_00000001", "status": "blocked", "assignee": "o"},
            ],
            [],
        )

    def test_write_receipt_name_and_content(self):
        receipt_dir = Path(self._tmp.name) / "receipts"
        text = "line one\nline two\n"
        receipt = bdf.write_receipt(text, receipt_dir)
        self.assertTrue(RECEIPT_NAME_RE.match(receipt.name), receipt.name)
        self.assertEqual(receipt.read_text(encoding="utf-8"), text)
        leftovers = [p.name for p in receipt_dir.iterdir() if not RECEIPT_NAME_RE.match(p.name)]
        self.assertEqual(leftovers, [])

    def test_cli_writes_report_and_receipt(self):
        out = StringIO()
        with redirect_stdout(out):
            code = bdf.main(["--db", str(self.db), "--receipt-dir", self._tmp.name])
        self.assertEqual(code, 0)
        printed = out.getvalue()
        receipts = list(Path(self._tmp.name).glob("*.txt"))
        self.assertEqual(len(receipts), 1)
        receipt_text = receipts[0].read_text(encoding="utf-8")
        self.assertIn("blocked: 1 (t_00000001)", receipt_text)
        self.assertIn("o must record the missing-input question; no question relayed.", receipt_text)
        self.assertIn("Script execution receipt:", printed)
        self.assertIn(str(receipts[0]), printed)
        # receipt file content is exactly the printed report
        self.assertTrue(printed.startswith(receipt_text))

    def test_cli_fail_closed_on_missing_database(self):
        missing = str(Path(self._tmp.name) / "nope.db")
        out = StringIO()
        with redirect_stdout(out):
            code = bdf.main(["--db", missing, "--receipt-dir", self._tmp.name])
        self.assertNotEqual(code, 0)
        receipts = list(Path(self._tmp.name).glob("*.txt"))
        self.assertEqual(len(receipts), 1)
        self.assertIn("Board read incomplete", receipts[0].read_text(encoding="utf-8"))
        self.assertIn("take no action", receipts[0].read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
