# Independent review — BWA_Team PR #23, t_2c3215d0

Verdict: **REQUEST_CHANGES** — one operator-runbook blocker; no Python defect found.

- Published PR and local worktree head: `d2bf03eb1d9e4b6c66a8be7948d057dfdb5175c0` (`fix/bwa-rb01-v3-repoint`). Published `main` base and commit parent: `bc69221901f895d9e0e3cef90e1726b97ee04d43`.
- SHA-256 of `git diff --binary <base> <head>`: `6b9dc6463975da81470939af688cb6a0548a5f21fd2e1637ea6dcea53f2c76fc`.
- Scope: source-only routing fix. GitHub listed one commit and five files (+16/-14). No formal or inline findings were returned; the visible automated review status was running when inspected. The requester and PR supply the operational authorization context; this review did not inspect or change the live card, room, jobs or board.

## Finding

FINDING: The current V3 rollout still requires evidence from the retired V2 room and the old recipient.
SEVERITY: docs — blocking, because it defines the post-install acceptance check.
LOCATION: `handoffs/board-recovery/ACTIVATION_WORKFLOW.md:59–62`; related stale current-candidate summary at lines 5–7, and the new route at lines 15–21.
DETAILS: The current-candidate section correctly configures both jobs for BWA Team V3 and `@datatradr-pm`, but the verification step still requires matching the new execution ID and receipt to “the actual v2 room event/thread and the associated Hermes reply.” A correct V3 delivery cannot satisfy that instruction; using an old-room response could incorrectly certify the migration. These lines precede the explicitly historical section, so they read as instructions for the current rollout, not as history.
FIX: In the current-candidate section, require matching the execution ID and local receipt to the actual BWA Team V3 event/thread and the `datatradr-pm` reply or concrete blocker. Update or explicitly date the V2/Hermes wording at lines 5–7. Keep the historical activation record starting at line 75 unchanged and preserve the separate unattended verification and no-blind-rollback safeguards.

## Verified

- The reporter and watcher production changes are limited to their fixed mention prefixes and the reporter's corresponding docstring. No cadence, job definition, board, checkpoint, suppression, receipt, or sanitization code changed. The four Python deltas are the literal replacements, recipient expectations, and one test comment. The historical activation section is unchanged in the exact diff. No separate README, code-map or memory-bank update is warranted for the literal change; the operator runbook is the relevant maintained reference.
- `git grep` found no old recipient expectation in the board-recovery tree. The only remaining literal `@hermes` matches there are the two inert task-field fixtures in `test_exception_handovers.py:90,140`; de-fanging assertions and the single-live-mention guards remain intact (`:88–93`, `:136–147`, and `test_board_recovery_check.py:598–603`).
- `git diff --check <base>...HEAD` passed. Independently ran the exact worktree suite using `env -u PYTHONPATH BOARD_RECOVERY_CHECK_MODULE="$PWD/handoffs/board-recovery/board_recovery_check.py" HERMES_KANBAN_DB="$PWD/.review-no-live-kanban-db" python3 -B -m unittest discover -s handoffs/board-recovery -p 'test*.py'`, after checking the DB path did not exist. Result: 163 ran, 162 passed, one expected live-history skip. Confirmed the absent DB path and tracked source remained unchanged after the suite.
- Fixture evidence does not establish live V3 delivery, actual recipient response, installed hashes, or a scheduled run. No merge, PR feedback write, source edit, job action or board operation was performed. This local review report is the only persistent write.

REQUEST_CHANGES
