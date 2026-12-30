# Board recovery: monitoring and activation

## Current candidate: bwa-rb01 exception handovers

**t_2c3215d0 — Adjust existing BWA reporter to bwa-rb01 exception handovers in
BWA Team V3.** Description: reuse the existing reporter/watcher, emit material
board changes to @datatradr-pm in the V3 room, and verify observation, delivery
and response separately.
Default owns board mutations and installation; source changes alone are not activation.
The historical procedure below is retained as evidence, not instructions to
revive archived trackers, PM ownership, pilots or temporary test jobs.

- Keep BA job `ce65d2f72f51` every240m and PM job `597eb5814e92`
  `13 */4 * * *` America/Chicago, both no-agent. Legacy profile homes are
  deterministic scheduler containers, not reinstated agent roles.
- Install the reviewed `board_recovery_check.py` beside unchanged `board_monitor.py`
  in the existing BA script directory; the now-versioned `board_reporter_liveness.py`
  replaces the existing PM script. Parent updates both existing jobs' delivery to
  `room:conduit-1cd94afa-0b1f-4196-8e30-209f1a20fe52@default` (**BWA Team V3**,
  repointed 2026-12-30 from the retired BWA TEAM v2 room
  `room:conduit-9cd1e70e-fc07-4562-9723-67756b98fec5@default`).
  Only the literal `@datatradr-pm` summons a member. No room routing changes needed.
- Reporter explicitly reads `/home/bwa/.hermes/kanban/boards/bwa-rb01/kanban.db`,
  never the ambient/default board. Defaults put receipts and checkpoint under
  `/home/bwa/workspace/BWA_Team/handoffs/board-recovery/bwa-rb01/`.
  Never copy the old default-board checkpoint. Foreign or corrupt checkpoints
  fail closed; staged receipt recovery retains existing publication safeguards.
- First observation is an explicitly labelled baseline handover (past changes
  unknown), suitable for a no-mutation disposition smoke. Subsequent semantic
  changes include current task/owner/hold changes, dwell threshold crossings,
  latest runs and TODO movement, even when net movement is zero. Comment-only
  events and elapsed minutes are not changes. Archived/done rate-limit history
  cannot trigger recovery; removal from active scope is not proof of a cure.
- Every successful observation writes a local receipt. Unchanged runs emit **no
  stdout**, including no receipt-path line, so native no-agent delivery is silent.
  `--db`, `--receipt-dir`, `--now` and `--dry-run` support isolated verification;
  never use them to manufacture a live incident or reset production state.
- Watcher reads only timestamped receipts in the scoped directory. Healthy is
  quiet; MISSING, FAILED, INVALID, UNREADABLE and STALE (>330m) are normal addressed
  exceptions. Same verdict/source repeats are suppressed until the state changes.
  Its atomic emission checkpoint defaults to the receipt root's
  `bwa-rb01-watcher.json`; `RECEIPTS_DIR`/`WATCHER_STATE` override fixture locations.
  A fresh failed read or arbitrary `.txt` note is not healthy. Checkpoint-storage
  failures remain process errors, not proof of a delivered alert.

### Verification and parent-owned rollout

Run `python3 -B -m unittest discover -s handoffs/board-recovery -p 'test*.py' -v`.
The suite uses synthetic databases, clocks and receipt directories; it does not
post to a room. Preserve failure/retry, read-only, inert-text and net-zero-flow
coverage when updating the old PM/default expectations.

After exact-candidate independent review and applicable human merge/install
gates, capture original files/jobs and candidate hashes; install only those
scripts and edit only the existing jobs. Read back hashes, script, target,
no-agent mode, cadence and next firing. Preserve old receipts for rollback;
restore the captured scripts/job definitions together if rollback is authorized.
Do not blindly resume the retired destination as part of rollback.

Trigger the **existing** reporter, keeping its normal configuration. Match its
execution ID and receipt to the actual BWA Team V3 room event/thread and the
associated datatradr-pm reply. Require a disposition or concrete blocker, not merely a posted
message. Read back any claimed action and its source outcome independently;
for a baseline smoke, no operational action is requested. Repeat unchanged:
another local receipt, no addressed discussion. Observe an unattended firing
separately; a manual trigger does not prove recurring operation. Exercise watcher
failure cases in fixtures, not by breaking the live observer.

A receipt proves local observation, **never room delivery**. Native cron owns
execution/delivery retries and execution-ID post deduplication. The scripts do
not monitor acknowledgments or guarantee exactly-once action; a process failure
between local publication and stdout can leave emission uncertain. Reconcile
native execution/room evidence before any retry decision. No notification grants
extra authority or releases a hold. Dashboard and Backend retain their writers.

## Historical activation record (2026-12-14; superseded routing)

`default` owns activation on `t_a45dbb77`. PM confirmed that card is the
operational handoff (`#5424`); `t_1d03ee68` tracks ongoing board health.
The operator confirmed the four-hour switch. The two delivery matches came
from the short test schedule, not the first recurring run (`t_a352dc4c #5431`).

## Implementation status · 2026-12-14 22:34 CST

| Scope | State | Kanban evidence or next proof |
|---|---|---|
| Interim seven-state snapshot | done | PM switch `t_6f84827c #5353`; superseded and backed up `t_a45dbb77 #5430` |
| PM receipt watcher | live | PM checks `t_54b9900c #5377`; unchanged `t_a45dbb77 #5430` |
| TODO flow, dwell, assignment, WIP and rate-limit checks (source) | done | `t_9d178a78`; independent PASS `t_596a8f54`, run 3534 |
| Human merge and separate activation approval | done | `t_a45dbb77 #5421, #5419` |
| Test cadence and two receipt-to-room matches | done | `t_a45dbb77 #5428`, attachment 993: 2/2 delivered, test job finished |
| Integrated four-hour job | live | `t_a45dbb77 #5430`: installed hash and schedule verified |
| First post-switch four-hour receipt and delivery | pending | `t_a352dc4c #5431`: next run scheduled, not observed |
| Pilot handoff | done | `t_a45dbb77 #5430`, `t_ce9c42a3 #5429`: pilot still scheduled, not started |
| Wider coverage and weekly review | pending | `t_1d03ee68` §§3, 5 and `#5341`: Reviewer checkpoint Dec 21 |

Refresh the date, state and evidence from the card threads at each step.
Keep the tracker open. Compare complete, equal UTC windows weekly; record the
action or deferral, owner, expected effect and recheck date (`t_1d03ee68` §5).

## What the jobs report

- **BA reporter `ce65d2f72f51` (every 240 minutes).** The interim script added
  TODO, scheduled and review counts and IDs to running, ready, blocked and
  triage, plus missing assignees on ready/TODO cards (`t_6f84827c`). Use the
  same recurring job for the merged `board_recovery_check.py`.
  **Coverage gap:** the merged snapshot omits `scheduled` and `review` counts
  (`t_1d03ee68 #5405`). Track all-state movement, stale blockers/dependencies,
  review delays and suspected duplicates separately on that tracker (§3).
- **Integrated checks** (`t_1d03ee68` §2). Reconcile opening TODO + entries −
  exits = closing TODO. Cite entries and exits once by event ID, even at zero net
  change. Show exit reasons, new intake vs re-entry and creator vs assignee.
  Flag missing assignments and work in progress (WIP) above two.
  Measure uninterrupted TODO time from the latest entry, not creation:
  request a wait reason at 24h, owner disposition instead at 48h. Three consecutive
  rate-limited runs for one task/profile trigger an alert. Only verified completion
  clears it, even across profiles. Report each new resolution once.
- **PM watcher `597eb5814e92`** (`t_54b9900c #5377`). At `13 */4 * * *`
  (America/Chicago), report the newest `.txt` receipt and age to the same room.
  `OK` (≤330 min) and `STALE` (>330 min) both exit 0; a missing or unreadable
  directory exits nonzero. A fresh receipt does not prove room delivery.
  Leave this job unchanged during activation and rollback.

## Activation order

1. Require an independent PASS on the exact revision, not just a closed review.
   Tech Lead passed `156b238` after five corrections (`t_1d03ee68 #5405, #5406`).
2. The human merged PR #7 into `main` at `8249452` on Dec 14 at 18:05 CST.[1]
   `main`, not staging, is the integration target (`t_1d03ee68 #5415`).
3. The human separately approved activation in PM chat at 18:17 CST on Dec 14
   (`t_a45dbb77 #5419`). Record every gate and configuration change there.
4. Test the merged reporter with `board_monitor.py`. The operator reported a
   passing local suite (139 tests, one skipped) and manual smoke test, then set
   BA job `aac871cbc474` to a one-minute interval with a two-run limit
   (`board_recovery_integrated_8249452.py`; `t_a45dbb77 #5426`, `t_a352dc4c #5427`).
   Manual runs do not count.
5. Match **two consecutive unattended** UTC receipts under `handoffs/board-recovery/`
   individually to observed PM-directed posts in the BWA Team room specified on
   `t_a45dbb77`. Keep the interim job if either match is missing. The operator
   matched content after normalizing transport newlines (`#5428`):
   `20261215T043113.541694Z.txt` → room sequence 1204;
   `20261215T043313.539429Z.txt` → 1208.
6. Only then switch the existing BA job. The operator replaced the script and
   updated the prompt, retaining the PM room and 240-minute interval. Readback
   (`t_a45dbb77 #5430`): `ce65d2f72f51` active, no-agent `board_recovery_check.py`,
   next `2026-12-14T23:46:18.617752-06:00`. Installed SHA-256 matched the tested
   file: `41e29d8bcf0328a487455b1764c273cb6d8c19e581511fee9b24637dbb769aed`.
7. Once coverage is confirmed, record the handoff on both `t_a45dbb77` and
   `t_ce9c42a3`. Do not start the two-week cumulative dwell and premature intake
   pilot. Tech Lead owns launch after activation; PM confirms on the tracker
   (`t_ce9c42a3 #5372`).

## Operating limits and rollback

Keep one implementation writer. Only humans merge PRs; `default` owns the live
switch. Both jobs are **report-only**: no autonomous board changes, blocking,
reassignment, dispatcher edits or provider calls. Preserve the safety text and
PM-only routing, including in dynamic fields. The reporter reads one consistent,
read-only snapshot and publishes UTC receipts atomically. Never advance the
checkpoint on a failed read. Missing baseline or history means unknown, not healthy
(`t_596a8f54 #5404`, `t_1d03ee68` §§1–2, `t_a45dbb77 #5407`).

For an authorized rollback, verify the selected backup's SHA-256 and restore it
as the BA profile's `scripts/board_recovery_check.py`. Check the hash, prompt,
target, cadence and next run. Record the readback on `t_a45dbb77` (backup
evidence: `#5421`, `#5430`).

- **Expanded interim:** `board_recovery_check.py.interim.608b5572.bak`, `608b55722d492763327e4184413e5670462856ae7a2c9ec2e171d8796f937ba3`.
- **Original four states only:** `board_recovery_check.py.bak.20261214`, `6a07b64f1180485dfc3a824fbdc4a9645ba9db5ee1959282abb07e5eef1bed71`.

## Sources

[1] https://github.com/darkstar4401/BWA_Team/pull/7 — BWA_Team PR #7 (activation card t_a45dbb77, comments 5408 and 5421)
