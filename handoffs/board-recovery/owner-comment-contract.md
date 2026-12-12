# Owner Comment Contract for board-recovery decision reports

Deterministic contract between card owners and `board_decision_formatter.py`
(the verified formatter BA wires into `board_recovery_check.py`). The
formatter **relays recorded state; it never invents decisions** and never
evaluates free text.

## Who may record

Only the **card owner** may record a report comment. The owner is the card's
`assignee` (fallback: `created_by`) in the default board's `tasks` table.
Record the comment with that exact author, e.g.:

    hermes kanban comment <task_id> '<json body below>' --author <assignee>

## Comment shape

One comment = one public report record. The comment **body must be exactly**
a JSON object with a single key `public_report`:

    {"public_report": {"state": "question", ...}}

An open question for the user (all fields required, non-empty strings,
verbatim quotation — include your own terminal punctuation):

    {"public_report": {
      "state": "question",
      "fact": "What is already proven, one sentence.",
      "blocker": "The precise remaining blocker, one sentence.",
      "question": "The one concrete question for the user?",
      "a": "Consequence of choosing A.",
      "b": "Consequence of choosing B.",
      "recommendation": "A or B plus the reason."
    }}

Relayed as:

    Question N — <card>: <fact> <blocker> ‘<question>’ (comment <id>). A: <a> B: <b> Recommended: <recommendation>

A decision that answers/supersedes the question (all fields required):

    {"public_report": {
      "state": "decided",
      "decision": "B: defer.",
      "next": "Owner retains the fixture offline."
    }}

Relayed as:

    No user action — <card>: <decision> <next> (comment <id>)

## Rules the formatter enforces

1. **Latest by real comment ID wins.** Among owner-authored record
   attempts on the card, the one with the highest integer `task_comments.id`
   governs. A later `decided` record suppresses an earlier `question`.
2. **Never revive.** If the latest record attempt is malformed or
   ambiguous, the formatter outputs
   `<owner> must record a corrected decision. (comment <id>)` — it never
   falls back to relaying the older question.
3. **Nothing recorded** → `<owner> must record the missing-input question;
   no question relayed.`
4. **No text eval.** Owner comments whose body does not open with `{` are
   plain prose: ignored entirely (they neither ask, decide, nor suppress).
   Comments by anyone other than the owner are ignored entirely.
5. **Strict schema.** A record is malformed if: the JSON is invalid; the
   top-level object has any key besides `public_report`; `state` is not
   exactly `question` or `decided`; any field of that state is missing, not
   a string, or blank; or any extra/cross-state key is present. Do not add
   fields the contract does not define — extend the contract first.
6. **Only blocked and triage cards** are evaluated for decisions; their
   comment IDs are per the default board DB (same card, real IDs).
   `running`/`ready` cards appear only in the snapshot summary.
7. Fields are quoted **verbatim** (spacing and punctuation included), so
   the room can trace every line back to its comment byte for byte.

## Wiring (for BA)

`board_decision_formatter.py` is import-only for the existing script:

    import board_decision_formatter as bdf

    report = bdf.build_report()            # snapshot line + decision lines
    receipt = bdf.write_receipt(report, receipt_dir)

Standalone check (writes a receipt like the existing script):

    python3 board_decision_formatter.py [--db PATH] [--receipt-dir DIR] [--header STR]

Read-only guarantees: the DB is opened with sqlite `mode=ro` (any write
attempt raises; the database bytes are never modified — a mode=ro open on
this WAL-mode database only creates a 0-byte `-wal` and the `-shm`
coordination file, exactly like any SQLite reader), no board mutations, no
cron changes, no external services, no subprocesses. Unexpected card IDs or
unreadable owner data fail closed: the receipt records
`Board read incomplete (...); take no action.`

Tests: `python3 -m unittest test_board_decision_formatter -v` (30 tests,
includes the acceptance fixture `unanswered-question-fixture.json`).
