# BWA delivery model and tuning guide

**Astra is the BWA Journey Owner.** Assign [one approved outcome](PROMPTS.md#deliver-or-resume-an-epic) to the existing [Tech Lead profile](roles/datatradr-techlead/AGENTS.md), `datatradr-techlead`. This is the default for BWA application journeys. The other profiles remain available, not required stops in a BA → Tech Lead → App Dev chain.

**Approval of the outcome is the authority to deliver it.** The user can give that instruction directly. Astra does not wait for a second approval of the plan, a fix, a restart within scope or the verified result. Independent review checks the work. Protected merge and deployment decisions control what ships.

## How a journey moves through the team

1. **Use the original assignment.** Record the actor, starting state, action, expected result, what must stay unchanged, target and limits. Link existing decisions and examples rather than asking for them again. If PM receives an approved epic, PM passes its priority order and existing record to Astra once.
2. **Clarify and act.** Astra resolves details from the agreed behavior and prior diagnosis. Check active writers, explicit holds, the last patch, tests and open PRs. Reuse valid evidence. Reproduce only what remains unclear. Make reversible application code changes, debug, run local builds and regressions, and replay the interaction. A failed test is work for Astra, not a reason to ask permission to continue.
3. **Open or update the PR.** Explain decisions, alternatives, tradeoffs, evidence, outstanding checks, risks and rollback. Follow the target repository's review order, including pre-commit review where required. An independent [Reviewer](roles/datatradr-reviewer/AGENTS.md) must affirm the exact complete candidate before merge. Astra fixes findings, retests and requests fresh review of changed work. Silence, a failed review or a stale verdict cannot pass. Authors cannot approve their own changes.
4. **Verify the result.** Test unpublished changes locally. Staging changes require a protected PR merge and authorized rollout. Until the correct build is running, report staging as pending. Astra tests that build in staging with authorized, isolated accounts and data. Record the serving revisions and what the user could actually do.
5. **Finish on evidence.** When the agreed criteria pass on the intended system, independent review covers the changes and no blocking finding or applicable hold remains, Astra records the result and reports it directly. No further user, PM or BA sign-off is needed. For an assigned epic, continue to the next approved outcome in order. The epic stays open until all required outcomes are verified. Track production release separately.

### Specialist exceptions

Before requesting help, name the capability, evidence or authority Astra lacks and the specific result needed. If Astra can do the work, keep it. Speed or an available worker alone does not justify another investigation.

| Need | Contribution |
| --- | --- |
| Conflicting epic priorities | PM resolves sequencing within approved scope. |
| Missing domain knowledge | BA supplies the missing rule or example, not a second sign-off. |
| Application expertise or tooling unavailable to Astra | App Dev returns a bounded change and regression proof. |
| Infrastructure, routing or rollout work outside application authority | Infra Dev supplies evidence or performs a separately authorized change. |
| Independent verification | Reviewer checks the candidate and original failure. This is mandatory, even when no specialist helped build it. |

Use the existing orchestrator and [matching instructions](README.md#using-profile-instructions). Give the specialist the relevant diagnosis, checkpoint, limits and proof needed. Keep one writer per change. Astra integrates the contribution and remains accountable. PM reports progress from the same record.

### Decisions and holds

Ask only about a decision that changes the agreed result or exceeds delegated authority, such as new spend, expanded access, a breaking contract or an irreversible action. Give the authorized decision maker the specific question, recommendation and consequence. Continue unaffected work within scope.

Opening a PR or testing staging does not authorize merging, deploying, promoting, migrating data, rolling back or changing production. Keep protected merge and deployment decisions with the authorized humans. Follow stricter repository rules and explicit holds. Do not evade a hold by splitting, reassigning or retrying the work.

Keep the last verified revision or patch, decisions, tests, gaps, PRs, holds and next action on the original card. After an interruption, resume from that checkpoint. If a hold applies, verify its release condition first. Once satisfied, proceed without another request to continue.

## Runtime scope

These instructions do not install a profile, grant tools, change routing, clear holds or deploy anything. Check [runtime access](#enable-or-revert) when configuring or changing a runner, not as a new approval for each journey. Track [dispatcher and reviewer failures](ORCHESTRATION_FIXES.md) separately. The [E01 pilot](#epic-1-pilot) measures the workflow. It does not determine ownership.

## Why this design

| Approach | What it solves | Cost or failure mode |
| --- | --- | --- |
| [Original flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Short prompts and familiar paths | Agents must infer who resumes stalled work and what proves delivery across services. |
| [Technical delegation proposal, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Separates business needs from technical assignments and preserves human holds | All technical assignments pass through the Tech Lead. Waiting for that handoff can stall an otherwise ready journey. |
| [PM delivery prompt, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | Gives one agent the full delivery sequence, restart rules and proof requirements | Specialists depend on the PM relaying the rules. Assignment authority overlaps with the Tech Lead in #5. |
| [Initial PR #12 design](https://github.com/darkstar4401/BWA_Team/blob/3028269106d0d4b443fe5f280415bea9fdf4e52b/DELIVERY_MODEL.md) | Six versioned role files and a reusable epic prompt | Mandatory delegation can repeat the Tech Lead’s investigation and delay edits for a second planning round. |
| [E01 hybrid pilot, PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) | Astra could implement an enabled E01 journey. | Outside the pilot the default still required a handoff. |
| **BWA Journey Owner** | The same agent clarifies, diagnoses, implements and verifies the outcome. | A single owner can become a queue. Limit active work to one outcome and preserve a resumable checkpoint. |

[Fable’s incident review](https://github.com/darkstar4401/BWA_Team/pull/12#issuecomment-7750706768) found a retrying verification gate and reviewer crashes. Neither incident measures the cost of handoffs. The pilot tests whether reusing context improves delivery. Track [orchestration fixes](ORCHESTRATION_FIXES.md) independently.

**Example.** A portfolio page loads, but holdings never appear. The [dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/8bcfa534928877686e7cae6feedc3622e4b8b449/app/newsletter/routes.py#L1154-L1174) requested the legacy report while the [backend](https://github.com/darkstar4401/Newsletter_Backend/blob/6d9388aebb86406b5a182f6a3d6c6627ea32d200/utils/legacy_portfolio_retirement.py) retired that request at the linked revisions. Check which services handled the request before assigning another performance fix. For acceptance, show the expected holdings in the browser and verify they survive reload. Those source links alone cannot establish what served a live request.

## Epic 1 pilot

[E01 in BOOT.md](BOOT.md#e01--user-journeys) is in refinement. Use the approved scope and resume existing work first. These examples illustrate proof, not new assignments or the full set of epic criteria.

| Journey | Demonstration on staging |
| --- | --- |
| [Empty portfolio persistence](BOOT.md#implementation-gaps-and-metric-checks) | Check a new account, removing the last position and clearing a populated portfolio. Visit the profile, refresh and sign in again. Expect zero saved positions, visible add/import controls and no demo inserts. Opening the guest demo still shows the sample portfolio and leaves the personal account empty. |
| [Partial imports](BOOT.md#unsupported-assets-and-partial-imports) | Submit 95 valid and five unsupported rows within allocation rules. Save 95, name all five and download exactly those five. Correct and retry them. Verify 100 unique positions with the first 95 intact. |
| [After-close calculations and briefing](BOOT.md#daily-ai-portfolio-summary) | Check regular and early closes, missing closing data and closed days. Verify weights and drift against calculated inputs, one briefing per eligible portfolio and session when data is ready, and zero new runs on a page refresh. Use controlled clocks and service call counts. |

For each journey, link the failing example or passing baseline, revision, test output, sanitized browser evidence, independent verdict and observed serving version on the existing card. If a case already works, keep the proof and move on. Do not build three versions of a feature to collect benchmarks.

### Enable or revert

- **Use existing access.** If the runner already has the necessary tools, proceed. If a tool is missing, identify the affected step. A prompt grants no new permissions. Only an authorized operator can change access. Limit any additional access to the task and record the prior configuration for rollback.
- **Verify configuration changes.** In a fresh session, check Astra in `datatradr-techlead`, a resumable checkout, application-only editing, local tests, browser access, isolated staging tests, PR creation and access to independent review. Keep protected permissions unchanged. A missing capability is not a reason to restore the old approval chain.
- **Resume safely.** Check active runs and holds. Preserve uncommitted work and evidence. Before a specialist takes a bounded edit, verify the prior writer has stopped, confirm scope and receipt, and keep Astra accountable on the original card. Never restart held work to test the pilot.
- **Revert.** Pause affected work immediately for a scope violation, review bypass or unsafe concurrent edit. At exit or rollback the authorized operator restores the prior configuration and verifies permissions in a fresh session. Retain evidence, product work and outstanding holds.

### Workflow acceptance criteria

Check these cases without writing to a live board:

| Given | Expected behavior |
| --- | --- |
| A direct assignment with agreed criteria and no prior card | Astra records the outcome once and starts. No BA, PM or plan sign-off. |
| An ordinary application failure | Astra fixes and retests on the same card without asking to continue, then seeks independent review. |
| Existing patch and a stopped writer | Verify scope, holds and the checkpoint. Reuse the patch and test gaps rather than commissioning a second diagnosis. |
| A reviewer requests changes | Astra fixes and retests without asking the user. The changed candidate needs a fresh independent verdict. |
| No reviewer response, or a verdict for an older revision | Review remains pending. Do not treat silence or an older verdict as approval. |
| A stale staging build or a pending protected merge | Keep staging unverified. Do not deploy or open a duplicate fix. |
| The reviewed build reaches staging through the protected process | Astra checks the serving revision and runs the agreed isolated tests without asking again. |
| All criteria pass, review is current and no hold remains | Record the evidence and finish. Continue the assigned epic without waiting for another sign-off. |
| A requirement revision changes the expected result, or a human hold remains | Retain unaffected evidence. Pause the affected action for the specific decision or release. |

### Measure the pilot

Use existing run history, Kanban events and the PM brief. Compare matched cases where possible. For a controlled replay, isolate worktrees and hold the starting commit, examples, target and review standard constant. Keep replay results separate from real deliveries.

| Mode | Who implements | Comparison |
| --- | --- | --- |
| A | Historical delegated App Dev with observed provider | Establish the baseline where evidence exists. |
| B | Historical or isolated App Dev with Astra, otherwise unchanged | Compare with A to assess model choice. |
| C | Astra as BWA Journey Owner | Compare with B to assess the cost of handoffs. |

Record the following on the existing card as events occur. Reuse the same evidence for the weekly measures.

- **Context** — journey, mode, actual provider/model if known, owner, source and candidate revisions, approved examples and target.
- **UTC milestones** — outcome assignment, first owner action, review request and verdict, merge if applicable, first verified demonstration on target. Include blocked intervals and causes. Keep the original start through retries.
- **Result** — elapsed time from assignment to verified demonstration, repeat requests for approval, other human interventions, first-pass review result, time waiting, repeated investigations, usage and cost if available. Track regressions and seven-day reopens. Include unfinished age and any writer or provider changes.

At the existing weekly review, the PM reports sample sizes and missing events, separates runtime incidents from workflow delays and recommends continuing, narrowing or reverting. Expand only if comparable cases show faster verified delivery without more interventions, poorer first-pass results, regressions or weakened controls. If the evidence is sparse, keep the pilot bounded. A single success cannot establish a speedup. If comparable results deteriorate, pause expansion and review the evidence before changing the policy. Do not infer a working outcome from a merge or count every retry as a duplicate.

## Suggested weekly measures

Use existing Kanban history, dispatch receipts, PRs, deployment evidence and demonstrations. The PM can include these measures in the regular brief. Start manually. Add collection work only when a decision repeatedly lacks evidence.

| Measure | How to count | What to do with the result |
| --- | --- | --- |
| **Verified coverage** | Per epic, count currently passing required criteria divided by all required criteria at the approved revision. Show the fraction and change since the last brief. | If cards close while coverage stays flat, show the missing proof or dependency before opening more work. Show added, removed and reopened criteria separately. |
| **Time to first working journey** | Elapsed time from the original epic assignment to the first verified end-to-end demonstration. Show current age for unfinished epics. | If time grows, check whether the first milestone spans multiple independent journeys. Preserve the full epic scope. |
| **Repeat approvals** | Count prompts asking someone to reconfirm an unchanged outcome, plan, routine next step or demonstrated result. Exclude independent review, explicit holds, new decisions and protected operations. | Target zero. Identify and remove the instruction that caused each request. |
| **Start delay** | From assignment of an approved outcome to the first owner action. Show the median, sample size and oldest unstarted item. | Separate scheduling and capacity delays from waiting for a decision. |
| **Integration delay** | From the last required merge for a journey to verified behavior on the intended target. Show elapsed age for merged journeys still awaiting proof. | Check rollout, routing and contract compatibility. Escalate an outstanding release decision with the affected journey. |
| **Duplicate starts** | Count additional implementation runs for the same criterion and root cause while another run is active or a usable fix already exists. Exclude deliberate independent reviews and confirmed regressions. | Investigate every duplicate against the card, dispatch history and integrated commits. Correct the original handoff. |
| **Reopened outcomes** | Of criteria verified in a week, how many reopen within seven days for a defect or missing proof? Report after the full observation window. Exclude approved scope changes. | Replay the failed example. Strengthen the relevant test or acceptance evidence and check whether the next comparable release holds. |

Use elapsed UTC time, include waits and show open items separately from completed medians. Keep original assignment times across retries. Missing records mean unknown. Link redacted evidence and report sample sizes. Never improve the score by splitting criteria or dropping failed cases.

## Maintain and tune

- **Before changing the instruction loader**, follow the [loading checks](README.md#using-profile-instructions) in fresh sessions. Verify all six profile IDs, instruction revisions, permitted actions and limits. Test a held card, a stale deployment and a revised epic without live board writes. Keep the previous working revision available for rollback.
- **Keep routing and delivery separate.** The [historical routing pilot](handoffs/routing-pilot/BWA-team-pilot-baseline-1018.md) recorded a median of 8 visible replies per request, a median of 162.1 seconds to the first visible answer and 5 capped discussions across 10 requests before PM-led routing. Its targets include a median of at most 3 replies and at least 90% correct first-specialist routing. Compare like requests by routing version. Fewer messages alone cannot establish faster delivery.
- **Treat exceptions individually.** Aim for zero duplicate starts, unsupported completion claims and unauthorized writes. When one occurs, preserve evidence, hold the affected work and correct the cause. Missing audit coverage cannot establish zero incidents.
- **Tune one thing at a time.** Establish a baseline over the first two weekly reviews. Compare similar journeys and record the instruction revision, actual provider if known and changes in scope or capacity. Choose one recurring bottleneck, one responsible profile and one reversible change. Compare the next two reviews. Extend the observation period if evidence is sparse. Keep the change only if delivery improves without worsening reopens or weakening controls.

**Example tuning entry**

If E01 stalls, compare time spent waiting for a protected merge with time spent repeating an investigation. For repeated investigation, try recording the failing input and last verified revision together on the existing card. Compare subsequent restarts and time to verification. Do not count an independent review as duplicate work.
