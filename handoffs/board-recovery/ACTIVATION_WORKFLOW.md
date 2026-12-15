# Board recovery: monitoring and activation

`default` owns activation on `t_a45dbb77`. PM confirmed that card is the
operational handoff (`#5424`); `t_1d03ee68` tracks ongoing board health.
Merging the reporter does not activate it.

## Implementation status · 2026-12-14 22:30 CST

| Scope | State | Kanban evidence or next proof |
|---|---|---|
| Interim four-hour snapshot | live | PM switch `t_6f84827c #5353`; preflight `t_a45dbb77 #5421` |
| PM receipt watcher | live | PM wiring and smoke checks `t_54b9900c #5377`; `t_1d03ee68 #5378` |
| Integrated reporter (source only) | done | `t_9d178a78`; independent PASS `t_596a8f54`, run 3534 |
| Human merge and separate activation approval | done | `t_a45dbb77 #5421, #5419` |
| Test cadence and two receipt-to-room matches | in-progress | Manual smoke passed; test job saved, matches unverified (`t_a352dc4c #5427`) |
| Integrated recurring switch | pending | `t_a45dbb77`: need both matches and next-run readback |
| Pilot handoff | pending | `t_ce9c42a3 #5372`: trigger recorded, not a launch |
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
  Flag missing assignments and work in progress (WIP)
  above two. Measure uninterrupted TODO time from the latest entry, not creation:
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
4. Test the merged bytes with `board_monitor.py`. The operator reported 139 tests
   run (one skipped), a manual smoke test and temporary BA job `aac871cbc474`
   (`board_recovery_integrated_8249452.py`, every minute, two runs;
   `t_a45dbb77 #5426`, `t_a352dc4c #5427`). Manual runs do not count.
5. Match **two consecutive unattended** UTC receipts under `handoffs/board-recovery/`
   individually to observed PM-directed posts in the BWA Team room specified on
   `t_a45dbb77`. Record both filenames and room event references. If either match
   is missing, keep the interim job in place.
6. Only then switch the existing BA job to the merged entrypoint. Read back the
   installed revision, job ID, schedule, destination and next run on `t_a45dbb77`.
7. Once coverage is confirmed, record the handoff on both `t_a45dbb77` and
   `t_ce9c42a3`. Do not start the two-week cumulative dwell and premature intake
   pilot. Tech Lead owns launch after activation completes; PM confirms on the tracker.

## Operating limits and rollback

Keep one implementation writer. Only humans merge PRs; `default` owns the live
switch. Both jobs are **report-only**: no autonomous board changes, blocking,
reassignment, dispatcher edits or provider calls. Preserve the safety text and
PM-only routing, including in dynamic fields. The reporter reads one consistent,
read-only snapshot and publishes UTC receipts atomically. Never advance the
checkpoint on a failed read. Missing baseline or history means unknown, not healthy
(`t_596a8f54 #5404`, `t_1d03ee68` §§1–2, `t_a45dbb77 #5407`).

For an authorized rollback, verify the selected script's SHA-256 before restoring
the BA job. Check the script target, 240-minute interval and next run; record
the readback on `t_a45dbb77` (recovery points: `#5361`, `#5421`).

- **Expanded interim:** `t_6f84827c` attachment 938, `608b55722d492763327e4184413e5670462856ae7a2c9ec2e171d8796f937ba3`.
- **Original four states only:** `board_recovery_check.py.bak.20261214`, `6a07b64f1180485dfc3a824fbdc4a9645ba9db5ee1959282abb07e5eef1bed71`.

## Sources

[1] https://github.com/darkstar4401/BWA_Team/pull/7 — BWA_Team PR #7 (activation card t_a45dbb77, comments 5408 and 5421)
