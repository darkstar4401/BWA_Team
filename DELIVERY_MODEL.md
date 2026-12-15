# BWA delivery model and tuning guide

**Decision · 2026-12-15**

[PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) selects one instruction file per Hermes role and a short epic handover for evaluation. The draft describes intended behavior. Live profile loading and delivery results still need verification.

**Success means a user or operator can complete the agreed journey on the intended system.** A first working journey demonstrates progress. The epic stays open until every required outcome has evidence. Track production release separately from staging acceptance.

## Why this design

| Approach | What it solves | Cost or failure mode |
| --- | --- | --- |
| [Original flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Short prompts and familiar paths | Agents must infer who resumes stalled work and what proves delivery across services. |
| [Technical delegation proposal, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Separates business needs from technical assignments and preserves human holds | All technical assignments pass through the Tech Lead. Waiting for that handoff can stall an otherwise ready journey. |
| [PM delivery prompt, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | Gives one agent the full delivery sequence, restart rules and proof requirements | Specialists depend on the PM relaying the rules. Assignment authority overlaps with the Tech Lead in #5. |
| **Selected design, PR #12** | Each specialist carries the rules for their work. The PM owns acceptance and the Tech Lead alone assigns technical work. | More instructions to maintain. Incorrect profile loading, revision drift and Tech Lead wait time need explicit checks. |

The proposals describe alternatives. Their existence does not establish that any version ran in Hermes.

## How a journey moves through the team

1. **PM** resolves the [epic](BOOT.md) with the [short handover](PROMPTS.md#deliver-or-resume-an-epic). Record the approved revision, acceptance target and required outcomes on the existing business card. Start with one useful journey. On resume, reuse cards and unaffected evidence.
2. **BA** gives the actor, starting state, action, expected result and what must stay unchanged. **Tech Lead** verifies current capabilities, callers, contracts and serving versions. Both record readiness against the same requirements.
3. **Tech Lead** dispatches the smallest necessary work through the orchestrator. **App Dev** verifies application behavior. **Infra Dev** records regression and recovery evidence for each infrastructure change. Independent work can proceed in parallel within the journey.
4. **Reviewer** checks the original failure on the candidate. A manifest diff can establish an image choice. A customer-facing claim needs the actual interaction on the intended application. **BA** checks the outcome against the examples. **PM** accepts verified criteria and reports the next action.

Keep one accountable owner per card. Reuse existing artifacts and link them to the relevant criteria. Preserve human holds through re-triage. An unrelated idea stays deferred. A repeated failure first calls for a comparison of tested and serving revisions.

**Example.** A portfolio page loads, but holdings never appear. The [dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/8bcfa534928877686e7cae6feedc3622e4b8b449/app/newsletter/routes.py#L1154-L1174) requested the legacy report while the [backend](https://github.com/darkstar4401/Newsletter_Backend/blob/6d9388aebb86406b5a182f6a3d6c6627ea32d200/utils/legacy_portfolio_retirement.py) retired that request at the linked revisions. Check which services handled the request before assigning another performance fix. For acceptance, show the expected holdings in the browser and verify they survive reload. Those source links alone cannot establish what served a live request.

## Suggested weekly measures

Use existing Kanban history, dispatch receipts, PRs, deployment evidence and acceptance artifacts. The PM can include these measures in the regular brief. Start manually. Add collection work only when a decision repeatedly lacks evidence.

| Measure | How to count | What to do with the result |
| --- | --- | --- |
| **Verified coverage** | Per epic, count currently passing required criteria divided by all required criteria at the approved revision. Show the fraction and change since the last brief. | If cards close while coverage stays flat, show the missing proof or dependency before opening more work. Show added, removed and reopened criteria separately. |
| **Time to first working journey** | Elapsed time from the original epic handover to the first accepted end-to-end demonstration. Show current age for unfinished epics. | If time grows, check whether the first milestone spans multiple independent journeys. Preserve the full epic scope. |
| **Technical handoff delay** | From recorded business readiness to the first acknowledged developer assignment for each journey requiring development. Show the median, sample size and oldest unacknowledged item. | Separate time waiting on the Tech Lead, a human decision and worker availability. Tune the stage responsible for the wait. |
| **Integration delay** | From the last required merge for a journey to verified behavior on the intended target. Show elapsed age for merged journeys still awaiting proof. | Check rollout, routing and contract compatibility. Escalate an outstanding release decision with the affected journey. |
| **Duplicate starts** | Count additional implementation runs for the same criterion and root cause while another run is active or a usable fix already exists. Exclude deliberate independent reviews and confirmed regressions. | Investigate every duplicate against the card, dispatch history and integrated commits. Correct the original handoff. |
| **Reopened outcomes** | Of criteria accepted in a week, how many reopen within seven days for a defect or missing proof? Report after the full observation window. Exclude approved scope changes. | Replay the failed example. Strengthen the relevant test or acceptance evidence and check whether the next comparable release holds. |

Use elapsed UTC time, include waits and show open items separately from completed medians. Keep original handover times across retries. Missing records mean unknown. Link redacted evidence and report sample sizes. Never improve the score by splitting criteria or dropping failed cases.

## Maintain and tune

- **Before switching profiles**, follow the [loading checks](README.md#using-profile-instructions) in fresh sessions. Verify all six profile IDs, instruction revisions, permitted actions and next handoffs. Test a held card, a stale deployment and a revised epic without live board writes. Keep the previous working revision available for rollback.
- **Keep routing and delivery separate.** The [historical routing pilot](handoffs/routing-pilot/BWA-team-pilot-baseline-1018.md) recorded a median of 8 visible replies per request, a median of 162.1 seconds to the first visible answer and 5 capped discussions across 10 requests before PM-led routing. Its targets include a median of at most 3 replies and at least 90% correct first-specialist routing. Compare like requests by routing version. Fewer messages alone cannot establish faster delivery.
- **Treat exceptions individually.** Aim for zero duplicate starts, unsupported completion claims and unauthorized writes. When one occurs, preserve evidence, hold the affected work and correct the cause. Missing audit coverage cannot establish zero incidents.
- **Tune one thing at a time.** Establish a baseline over the first two weekly reviews. Compare similar journeys and record the instruction revision, actual provider if known and changes in scope or capacity. Choose one recurring bottleneck, one responsible profile and one reversible change. Compare the next two reviews. Extend the observation period if evidence is sparse. Keep the change only if delivery improves without worsening reopens or weakening controls.

**Example tuning entry**

If ready work waits on repeated planning, let the Tech Lead reuse an approved plan for unchanged requirements and callers. Compare handoff delay and reopened outcomes. Restore the prior instruction if the shortcut misses a changed dependency. Keep the decision, evidence links and before-and-after revisions on the existing card.
