# Goal: demonstrate one real continuous-improvement cycle

Continue the existing work. Show what happened when the responsible owner corrected a measured gap, then decide from the next real observation whether to retain, refine or revert the correction. Confirm the cycle owner on the tracker. The PM remains accountable where assigned; this goal does not appoint a central PM or transfer ownership. Responsible agents choose how to implement their assigned work.

## Resume from evidence

Start with board `bwa-rb01`, tracker `t_c48e5985` and the evidence linked from it. Resolve current decisions, assignments, holds and checkpoints. Identify the current merged `main` of `darkstar4401/BWA_Team` and the state of relevant open PRs. Honor explicit pins; record exact source and candidate revisions. Distinguish proposed, approved, merged, installed and actually loaded policy. Open PRs are proposals unless explicitly authorized; never import unmerged policy into installed instructions. A newer revision does not expand authority.

Reuse completed diagnosis and unchanged proof. Reopen only criteria materially affected by a change. Reconcile incompatible work before proceeding on the affected path. Preserve incumbent assignments, WIP and one writer per change. Keep independent workstreams independent: unrelated PRs are not prerequisites, and excluded work stays out of scope.

## Evidence required on the existing card

1. **Gap and baseline.** Link a real observation, identify its source, record a measurable baseline and state the hypothesis: what should change if the correction works?
2. **Correction.** Identify the responsible owner, the authorization and exactly what the owner changed. Link the candidate revision or exact configuration delta and evidence of application within authorized limits.
3. **Review.** Obtain independent approval of the complete candidate at the required gate, not just its latest edit. Tie approval to the exact candidate; obtain fresh whole-candidate approval if it changes.
4. **Subsequent observation.** Trace a real observation after the correction through the existing ingestion process for `bwa-daily-deployment-health` (job `aba7bb5e33ae`). Verify delivery at the destination, **BWA Team V3**. Distinguish synthetic checks from evidence of real scheduling, ingestion, delivery and outcomes.
5. **Comparison.** Compare like measures and windows before and after. State the observed benefit, if any, and check quality and regressions. Record attributable effort, latency and cost where available; mark unknowns and limits on attribution explicitly.
6. **Decision and follow-through.** Record **retain**, **refine** or **revert**, link the evidence that justifies it and verify the required action actually occurred. An ineffective correction or regression can complete the learning cycle once its disposition is executed and verified. Claim no improvement without proof; this cycle does not complete other tasks or PRs.

## Choose the next action

Take the smallest authorized action for the earliest unmet criterion. Do not ask again for routine product approval. A report, prompt install, acknowledgment, process exit or synthetic test alone is not completion.

If waiting on a scheduled run or an agent, leave a durable checkpoint on the tracker: name the owner, the condition for resuming and the next check. Use existing scheduling and notifications; do not busy-poll, duplicate cards or jobs, or promise an unconfirmed runner. Never fabricate an incident or reset a cursor to produce evidence.

At an authorization, security, access or scope boundary, stop only the affected action. Record the exact blocker and continue independent authorized work; do not retry an unchanged failure. Respect private-transcript restrictions, independent review, protected holds and human merge/deploy gates. Do not infer blanket approval or perform destructive cleanup.

## Final report

Link the baseline, exact correction, independent review, subsequent real observation and verified disposition. Identify the relevant Team revision and PR states. Separate verified improvements from ineffective changes, regressions and unresolved uncertainties. If any criterion remains open, report the checkpoint rather than declaring the cycle complete.
