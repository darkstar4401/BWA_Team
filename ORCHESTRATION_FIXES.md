# Orchestration reliability fixes

**Status — proposed runtime work, separate from the repository-agent policy.** These historical observations remain relevant to the [Epic 1 pilot](DELIVERY_MODEL.md#epic-1-pilot), but the old role names and routing describe the earlier installed system, not the new roster. This document changes no running process. The operator owns runtime work; repository agents can proceed with unaffected, authorized delivery.

## Evidence and ownership

[Fable’s reconstruction](https://github.com/darkstar4401/BWA_Team/pull/12#issuecomment-7750706768) identifies two failures. The counts below are reported observations. Verify the installed revision and event sequence before changing behavior.

| Incident | Observed behavior | Action owner |
| --- | --- | --- |
| Verification gate `t_564f4f05` | 498 runs, 495 blocked results, 494 promotions and 493 block-loop events. The gate required missing authority or evidence. | Dispatcher maintainer traces automatic specification, promotion and worker launch. |
| Reviewer `t_3002c1d2` | 9 of 13 runs ended in `managed_worker_failed`. The underlying cause remains open. | Worker runtime maintainer traces the failing session and provider path. |

The [board monitor](handoffs/board-recovery/board_monitor.py) and [recovery report](handoffs/board-recovery/board_recovery_check.py) are read-only. Keep them that way. Locate the actual state transitions in the installed orchestration code. Agent instructions alone cannot enforce them.

## 1. Keep blocked work blocked

- Check the authoritative hold and evidence state before automatic promotion, decomposition and worker launch. An unresolved human hold requires an authorized release on the original card. An evidence gate requires validation of the missing evidence. A retry timer, ordinary comment, rewritten description or new child cannot satisfy either condition.
- Recheck the current state when claiming work. Reject stale decisions and duplicate claims, including a hold placed after scheduling. Where both conditions apply, satisfy both. Preserve the original card, reason and next action. If state cannot be read, leave the gate incomplete.
- Allow a single eligible resumption after a valid change. Preserve normal recovery for transient failures with no active hold. Record why the decision changed and who or what authorized it.

**Replay before rollout.** Use a sanitized fixture with the original event order. Repeat scheduler ticks, restart the dispatcher, race two claimers, and attempt a split while held. Expect zero promotions, new children or launches for unchanged held work. Add irrelevant evidence and expect the same. Supply valid evidence and any required release, then expect one runnable claim. Confirm an unrelated eligible card still progresses.

## 2. Recover reviewer failures without losing review

- Correlate the failed run, candidate commit, checkout, worker exit, provider outcome and last durable step. Distinguish process failure, missing output, rate limiting and a real review decision. Redact credentials and private payloads. Do not assume a provider caused a worker crash.
- Leave review pending on a crash, timeout or empty response. Reuse the card and preserve the candidate. Retry transient faults only within the existing bounded retry policy, after checking active workers and holds. If no safe retry policy exists or attempts are exhausted, surface one actionable blocker to the accountable repository agent and runtime owner.
- Require an independent verdict for the exact candidate. Ignore late results for stale commits and prevent duplicate workers from closing the same review.

**Replay before rollout.** Inject a crash, timeout, empty output, rate limit and stale verdict. Verify no false acceptance, no duplicate assignment and no unbounded retry. Resume a permitted transient failure with one independent check and prove that only a valid independent verdict advances review. Confirm that a genuine request for changes is corrected by the original repository owner.

## Verification and rollback

Attach the installed revision, redacted event trace, before-and-after fixture results and recovery decision to the relevant incident. Compare launches while held, repeat promotions per unchanged gate, worker failures per review attempt and time to a valid verdict. Report missing data as unknown. Keep these measures separate from application delivery time while retaining actual waits in the user journey.

Test in isolation before any authorized rollout. If eligible work stalls, duplicate execution resumes or a review gate opens incorrectly, stop the affected automation, preserve pending holds and verdicts, restore the last safe configuration and replay the failing case before re-enabling it.

