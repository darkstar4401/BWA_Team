# BWA delivery model and tuning guide

**Decision · 2026-12-15**

[PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) proposes a hybrid team for Epic 1. Astra, in the Tech Lead profile, owns one approved application journey at a time. Keep all six profiles available and involve specialists where they add independent work, expertise or verification. This draft does not activate the pilot.

**Success means a user or operator can complete the agreed journey on the intended system.** A first working journey demonstrates progress. The epic stays open until every required outcome has evidence. Track production release separately from staging acceptance.

## Status — pending work

This is a draft. Three items remain before the model can be evaluated; none is satisfied by merging this PR.

1. **Live Hermes permissions (pending).** The six `roles/datatradr-*/AGENTS.md` files are versioned templates; no profile loads them yet. "Using profile instructions" (README) states the requirement, but the fresh-session loader check, the working-directory context-file wiring, and the Tech Lead toolset change (terminal edit + test + browser verification within approved scope) are not yet applied. Repository edits alone do not install profiles or grant tools.
2. **Orchestration fixes (pending, independent of this document).** The dominant rework is dispatch machinery re-opening human-gated cards, not handoff overhead: `t_564f4f05` blocked correctly 495 times (missing authority) and was re-promoted 494 times (493 `block_loop_detected`), one of 539 board-wide block-loops and 15,477 `respawn_guarded`. The "never use a decomposer to bypass approval" rule is a prompt; runtime enforcement that the dispatcher honors human/authority holds is a separate fix. Reviewer worker crashes (9 of 13 runs on `t_3002c1d2` ended `managed_worker_failed`) and Z.AI concurrency=1 contention are likewise runtime, not addressed by role prompts.
3. **Pilot execution (pending).** "Epic 1 pilot" defines the journeys, modes A/B/C, the reversible default-off setting and the measurement contract, but no journey has been run or measured. Until the pilot executes and a weekly review compares modes A/B/C on elapsed time to verified functionality, human interventions, first-pass acceptance and cost, the autonomous lane remains unverified.

## Why this design

| Approach | What it solves | Cost or failure mode |
| --- | --- | --- |
| [Original flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Short prompts and familiar paths | Agents must infer who resumes stalled work and what proves delivery across services. |
| [Technical delegation proposal, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Separates business needs from technical assignments and preserves human holds | All technical assignments pass through the Tech Lead. Waiting for that handoff can stall an otherwise ready journey. |
| [PM delivery prompt, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | Gives one agent the full delivery sequence, restart rules and proof requirements | Specialists depend on the PM relaying the rules. Assignment authority overlaps with the Tech Lead in #5. |
| [Initial PR #12 design](https://github.com/darkstar4401/BWA_Team/blob/3028269106d0d4b443fe5f280415bea9fdf4e52b/DELIVERY_MODEL.md) | Six versioned role files and a reusable epic prompt | Mandatory delegation can repeat the Tech Lead’s investigation and delay edits for a second planning round. |
| **Selected for E01 · Hybrid** | Astra carries the diagnosis through implementation and proof. Independent review and specialist ownership remain. | A single engineer can become a queue or exhaust provider capacity. Scope the pilot and preserve a transfer path. |

[Fable’s incident review](https://github.com/darkstar4401/BWA_Team/pull/12#issuecomment-7750706768) found a retrying verification gate and reviewer crashes. Neither incident measures the cost of handoffs. The pilot tests whether reusing context improves delivery. Track [orchestration fixes](ORCHESTRATION_FIXES.md) independently.

## How a journey moves through the team

1. **PM** resolves the [epic](BOOT.md) with the [short handover](PROMPTS.md#deliver-or-resume-an-epic). Record the approved revision, acceptance target and required outcomes on the business card. Reuse valid examples. Involve **BA** when ambiguity or a change affects the expected result.
2. **Tech Lead** confirms technical readiness, serving versions and ownership. For an enabled pilot journey, Astra reproduces the failure, makes reversible application changes, tests, demonstrates the interaction and opens a PR. Reuse the original card for debugging and review findings.
3. The Tech Lead calls on **App Dev** for independent application work and **Infra Dev** for infrastructure or rollout work when needed. Outside the pilot, App Dev implements the assigned application change. Avoid overlapping work.
4. **Reviewer** independently checks the original failure on the candidate. A manifest diff can establish an image choice. A customer-facing claim needs the actual interaction on the intended application. **PM** accepts verified criteria and reports the next action.

Keep one accountable owner per card. Reuse existing artifacts and link them to the relevant criteria. Preserve human holds through re-triage. An unrelated idea stays deferred. A repeated failure first calls for a comparison of tested and serving revisions.

**Example.** A portfolio page loads, but holdings never appear. The [dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/8bcfa534928877686e7cae6feedc3622e4b8b449/app/newsletter/routes.py#L1154-L1174) requested the legacy report while the [backend](https://github.com/darkstar4401/Newsletter_Backend/blob/6d9388aebb86406b5a182f6a3d6c6627ea32d200/utils/legacy_portfolio_retirement.py) retired that request at the linked revisions. Check which services handled the request before assigning another performance fix. For acceptance, show the expected holdings in the browser and verify they survive reload. Those source links alone cannot establish what served a live request.

## Epic 1 pilot

Use [E01 in BOOT.md](BOOT.md#e01--user-journeys) at the approved revision. E01 is in refinement. Only agreed requirements enter the pilot. Use staging and existing test accounts. Begin with the first journey and apply the same limits to each subsequent approved journey, one at a time. These examples do not replace the remaining epic criteria.

| Journey | Demonstration on staging |
| --- | --- |
| [Empty portfolio persistence](BOOT.md#implementation-gaps-and-metric-checks) | Check a new account, removing the last position and clearing a populated portfolio. Visit the profile, refresh and sign in again. Expect zero saved positions, visible add/import controls and no demo inserts. Opening the guest demo still shows the sample portfolio and leaves the personal account empty. |
| [Partial imports](BOOT.md#unsupported-assets-and-partial-imports) | Submit 95 valid and five unsupported rows within allocation rules. Save 95, name all five and download exactly those five. Correct and retry them. Verify 100 unique positions with the first 95 intact. |
| [After-close calculations and briefing](BOOT.md#daily-ai-portfolio-summary) | Check regular and early closes, missing closing data and closed days. Verify weights and drift against calculated inputs, one briefing per eligible portfolio and session when data is ready, and zero new runs on a page refresh. Use controlled clocks and service call counts. |

For each journey, link the failing example or passing baseline, revision, test output, sanitized browser evidence, independent verdict and observed serving version on the existing card. If a case already works, keep the proof and move on. Do not build three versions of a feature to collect benchmarks.

### Enable or revert

- **Default off.** Use a reversible, journey-scoped pilot setting in the installed runner or a dedicated scoped session configured by its operator. Verify the actual mechanism before use. A prompt or card label alone grants no tools. Record the mode, card, approved scope, profile revision and prior configuration. Unrelated work retains normal delegation.
- **Verify access.** In a fresh session check Astra selection, resumable checkout, application-only editing, terminal tests, browser access, PR creation and an independent review path. Keep merge, infrastructure, production and human decision permissions unchanged. If isolation or tools are unavailable, record the blocker and use ordinary delegation for eligible work.
- **Resume safely.** Check active runs and live holds. Resume from the last verified commit and evidence. On loss of capacity or access, stop the prior writer, preserve uncommitted work and record the last state before the Tech Lead transfers ownership to App Dev on the same card. Confirm receipt. Never transfer a held card to evade a decision.
- **Revert.** On a scope violation, review bypass or unsafe concurrent edit, pause affected work immediately. At exit or rollback disable the pilot setting, restore the previous profile and tools, and verify permissions in a fresh session. Retain evidence and independently reviewed product changes. Resolve any outstanding hold before resuming work.

### Measure the pilot

Use existing run history, Kanban events and the PM brief. Compare matched cases where possible. For a controlled replay, isolate worktrees and hold the starting commit, examples, target and review standard constant. Keep replay results separate from real deliveries.

| Mode | Who implements | Comparison |
| --- | --- | --- |
| A | Current delegated App Dev with observed provider | Establish the baseline where evidence exists. |
| B | App Dev with Astra, otherwise unchanged | Compare with A to assess model choice. |
| C | Astra Tech Lead with selective delegation | Compare with B to assess the cost of handoffs. |

Record the following on the existing card as events occur. Reuse the same evidence for the weekly measures.

- **Context** — journey, mode, actual provider/model if known, owner, source and candidate revisions, approved examples and target.
- **UTC milestones** — original journey handover, business and technical readiness, engineer acknowledgement, review request and verdict, merge if applicable, first PM-accepted demonstration on target. Include blocked intervals and causes. Keep the original start through retries.
- **Result** — elapsed time from journey handover to accepted demonstration, human interventions, first-pass review result, time waiting, repeated investigations, usage and cost if available. Track regressions and seven-day reopens. Include unfinished age and any owner or provider changes.

At the existing weekly review, the PM reports sample sizes and missing events, separates runtime incidents from workflow delays and recommends continuing, narrowing or reverting. Expand only if comparable cases show faster verified delivery without more interventions, poorer first-pass results, regressions or weakened controls. If the evidence is sparse, keep the pilot bounded. A single success cannot establish a speedup. Pause expansion and revert to delegation if comparable results deteriorate. Do not infer historical acceptance from a merge or count every retry as a duplicate.

## Suggested weekly measures

Use existing Kanban history, dispatch receipts, PRs, deployment evidence and acceptance artifacts. The PM can include these measures in the regular brief. Start manually. Add collection work only when a decision repeatedly lacks evidence.

| Measure | How to count | What to do with the result |
| --- | --- | --- |
| **Verified coverage** | Per epic, count currently passing required criteria divided by all required criteria at the approved revision. Show the fraction and change since the last brief. | If cards close while coverage stays flat, show the missing proof or dependency before opening more work. Show added, removed and reopened criteria separately. |
| **Time to first working journey** | Elapsed time from the original epic handover to the first accepted end-to-end demonstration. Show current age for unfinished epics. | If time grows, check whether the first milestone spans multiple independent journeys. Preserve the full epic scope. |
| **Technical handoff delay** | From business readiness to acknowledgement by the implementing engineer, including the Tech Lead in mode C. Show the median, sample size and oldest unacknowledged item. | Separate time waiting on the Tech Lead, a human decision and worker availability. Tune the stage responsible for the wait. |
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

If the Tech Lead queue grows during E01, transfer a clearly independent application change to App Dev. Compare waiting time, verified delivery and reopened outcomes. Reverse the split if integration rework outweighs the saved time. Keep the decision, evidence links and before-and-after revisions on the existing card.
