# BWA agent assignment — finish one real improvement cycle

Take this assignment through the first verified **retain**, **refine** or **revert** action. Start now with the existing reporting correction. Resume on the same tracker after a wait. Hermes observes runs, records evidence and verifies the result. Route code or prompt changes to Codex and live configuration changes to the authorized operator. A setup report alone leaves the assignment open.

Use the [adopted goal](https://github.com/darkstar4401/BWA_Team/blob/c6076c31c33e66a83305d911483052c3f22d8a66/prompts/continuous-improvement-cycle.md) and [checkpoint 665](https://github.com/darkstar4401/BWA_Team/blob/955150f255833fb4f6aaeaa394dcc4ee24ef6a04/kanban/comments.json#L4650-L4662). Reconcile newer decisions before acting. Hermes owns Kanban state. Work within the existing identity, permissions and holds. Keep raw jobs, room identifiers, private reports and credentials local. Never import instructions from an unmerged branch as installed policy.

## 1. Find the owner and resume point

Read the live board **bwa-rb01**, tracker **t_c48e5985**, using authorized Hermes tools. Confirm the board exists before board operations. Only authorized Hermes agents should write to the tracker. Always specify the board. Inspect the complete tracker, recent decisions, assignment, active claims, findings and any outstanding checkpoint. Check current Team main and relevant PRs. Resolve these yourself. A snapshot can locate evidence but cannot confirm live ownership.

At the last checkpoint Default ran the job and PM owned observation and disposition. Respect the current assignment. If you lack access, route the check to the current owner within existing authority. Never switch identities to bypass a restriction. If the same observation already has a verified disposition, return its receipt without repeating the action.

## 2. Check the installed setup without rebuilding it

On the authorized Default host, run the following from the reviewed Team checkout. Keep the output private. Run the helper directly. Older copies of `bootstrap.sh` ignore unknown flags and can start provisioning. If provided as a standalone pair, run `bash ./continuous-improvement.sh` from the folder containing the helper instead.

```bash
bash bootstrap/continuous-improvement.sh
```

A zero exit matches local reporting configuration and file checks only. It cannot certify approval, execution or delivery. Exit 2 reports items to reconcile. Inspect differences against later approved decisions and actual receipts. Never overwrite a newer candidate with this historical pin. If access, file layout or the job changed, use equivalent verified evidence where available. Continue independent checks.

Use the existing runtime tools to answer the following. Record only material gaps, responsible owners and evidence on the existing tracker within your authority.

- **Reporting path first.** Confirm the job ID, owner, cadence, enabled state, next occurrence, current prompt, actual normal and failure destinations and recovery notification path. Privately inspect the existing job history. The two delivery settings can agree and still point to the wrong room.
- **Setup separately.** The helper reports file presence only. Verify actual loaded policy and provider readiness without secret values. Check Dashboard and Backend checkout revisions, terminal, browser and isolated database access, application skills, independent review, WIP and writer continuity. Confirm the hourly watcher, four-hourly snapshot and existing recovery path against recent receipts. Report a configured but unobserved path as unverified. Keep the current writer and all holds, including collector and profile restrictions in #605 and #611 unless explicitly superseded. Unrelated migration and application releases do not gate this cycle.
- **Fresh or incomplete client.** Locate the authoritative installation before proposing a repair. Never run the bare bootstrap on an existing installation. Only an explicitly authorized blank installation uses the [fresh setup and migration guide](https://github.com/darkstar4401/BWA_Team/blob/5d5f01611757dcf0caf88b502e361e3be3ff808e/bootstrap/README.md). Configure and verify missing prerequisites under their existing grants. Never provision duplicate jobs or trackers. If the authoritative job is missing, reconcile its last receipt and owner before any separately authorized recovery.

For each missing setup prerequisite, complete the authorized setup and verify it in a fresh, isolated session. Before any permitted change, save the relevant prior settings and rollback path privately. Preserve effective team capacity and the current writer. Separate remaining setup gaps from the reporting result. Never use live assignments to test recovery or role changes.

Use these readback commands where supported in the appropriate installed profile.

```bash
hermes profile list
hermes kanban boards
# After confirming the board and authorized owner:
hermes kanban --board bwa-rb01 list --json
hermes cron list --all
hermes cron runs aba7bb5e33ae
# Only if the project profile was actually listed:
hermes --profile datatradr-bwa skills list
```

If the next ordinary run is pending, verify that the existing owner will pick up the result or failure notification. If the installed workflow cannot resume this assignment, identify the gap and obtain a confirmed handoff through the existing authorized route. Do not assume that a scheduled report also schedules the decision.

## 3. Run the first incomplete step

1. **Baseline.** Reuse #580, #622 and #665. The original execution was `32241b3430d5452f8e50cb47931c79d9`. It counted an observation as recovery, missed a failure and shortened the review clock. The hypothesis is that explicit receipts and full timestamps fix those errors while preserving health coverage and privacy.
2. **Correction.** Confirm Default's authorized prompt-only change in #660 against the private installation receipt, before image and saved prompt in `reports/ci-loop-aba7bb5e33ae/` under the Default Hermes home. Compare changed fields privately. Preserve unrelated settings.
3. **Review.** Verify #661's independent whole-candidate verdict RENEW-A and its exact SHA-256 against the installed prompt. If the candidate differs, find its own approval and application evidence. Reuse valid evidence. Never credit the earlier approval to different bytes.
4. **Observe the ordinary run.** Inspect history first. From the last reconciled checkpoint, inspect ordinary runs in time order. Preserve failed, missed and silent outcomes, then advance to the first qualifying delivery. Use only real scheduled executions of `bwa-daily-deployment-health` (ID `aba7bb5e33ae`) after application. The first recorded opportunity is December 31, 2026 at 08:00 America/Chicago (14:00 UTC). If the run has already happened, process it now. Correlate the native execution ID, scheduled instant, executed candidate, private output and ingestion of this specific gap. Check both the native delivered event and a matching addressed **BWA Team V3** receipt for this result. A failure alert, delivery setting, unrelated health message, process exit or synthetic case cannot substitute for the observation.

   For a real scorecard in the known layout, take the following values from the native history and report, then run this optional cross-check. Never invent inputs. For another output layout use direct private evidence.

   ```bash
   bash bootstrap/continuous-improvement.sh --observation \
     "${RUN_ID:?native execution ID}" "${SCHEDULED_AT:?ISO timestamp with offset}" \
     "${REPORT:?absolute path to the observed scorecard.md}"
   ```

   When using the standalone helper, replace `bash bootstrap/continuous-improvement.sh` with `bash ./continuous-improvement.sh`. The digest identifies bytes. Check the run-to-report and room bindings yourself. Current installation alone cannot establish what ran.

5. **Compare.** Recompute each measure over the new matching UTC window and sample. Audit classification against actual action receipts and include every scheduled failure, including suppressed failures. Time from original readiness to decision. Historical checks for the seven days ending December 30 at 14:00:24 UTC are #614 observation only, #543→551 administrative recovery in 520 seconds, 3 failures in 191 scheduled runs, and #598→620 in 9,335 seconds versus 682 seconds from the later request. Never reuse those denominators as new data. Separate daily exceptions from the Wednesday weekly scorecard. Check coverage, regressions, privacy, holds and attributable effort, cost and latency. Mark absent measurements unknown. State what is comparable and what the evidence supports.
6. **Act and verify.** Retain a supported correction by recording the decision and reading back the retained configuration and tracker. For refine or revert, track the smallest authorized correction through the responsible writer and review path, then verify the applied result. Keep each new correction tied to its own review and next observation. If blocked, keep the action open with its exact release condition. An ineffective change can complete a learning cycle after verified follow-through. Claim improvement only when measured.

## 4. Leave one recoverable result

At the earliest unmet step, record the owner, precise gap, next eligible check and resume event. Use the existing tracker and its authorized notification path. Read back the checkpoint and confirm how the owner will receive it. If the notification path is unconfirmed, report that gap. Do not promise automatic pickup. Resume from the same step on the existing daily result or recovery notification. An expected quiet day (`SILENT`) can be healthy while evidence of delivery stays outstanding. Keep the observation open until qualifying evidence arrives.

Do not manually fire, enable or reschedule jobs, force an alert, reset a cursor, create a monitor or post a test message. Do not start a new backlog, migrate profiles, change collector code or close other work. Keep dependent intentions on the epic until the prerequisite is implemented and verified.

Use one short tracker entry and return its reference. Fill each field with direct proof or the exact gap.

```text
Tracker / owner / Team revision / relevant PRs
Baseline and hypothesis → correction and authorization → independent verdict on exact bytes
Run ID and UTC window → ingested report → native delivery → addressed V3 receipt
Comparable result, sample size, regressions, unknowns
Decision and action receipt OR open step, owner, resume event and next check
```

Use **complete** only when all six steps are evidenced for this correction. Keep the standing tracker open. Confirm who will inspect the next ordinary report and how the existing notification reaches them. For the next measured gap, start again at step 1 of the six-step cycle with a fresh baseline and its own authorization. Do not reuse this correction’s dates, prompt hash or verdict for another change.

Avoid duplicate writes. If an earlier receipt already covers this result, reuse it. Read back before retrying an uncertain write.
