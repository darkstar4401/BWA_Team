# BWA delivery model and tuning guide

**`datatradr-pm` owns the whole epic through verified staging.** The user [assigns the epic once](PROMPTS.md#deliver-or-resume-an-epic) and gets progress and results from [PM](roles/datatradr-pm/AGENTS.md). PM creates and tracks tasks, decides routine questions and manages dependencies. Astra in [Tech Lead](roles/datatradr-techlead/AGENTS.md) leads technical work where authorized. Assigning work does not transfer accountability.

## How a journey moves through the team

1. **Establish scope.** PM resolves the approved requirement revision, actors, examples, invariants, exclusions, priority, target repositories, acceptance criteria and limits. Preserve settled decisions. Distinguish proposed work from required outcomes. The instruction to deliver covers ordinary planning, assignments, reversible work by an authorized writer, testing, review fixes and continuation. No further BA, plan, feature or blanket final sign-off.
2. **Record the work.** Search all board states by epic key and behavior. Reconcile existing assignments, claims, holds, checkpoints and the actual PRs before creating anything. PM creates or reuses one PM-owned tracker and only the missing tasks. Record classification, scope, assignee, testable result and limits per task. Cross-reference membership in both directions. Never make the unfinished tracker a blocking parent of its own work. Link a prerequisite to its dependent only when the latter must wait.
3. **Verify the writes.** PM uses scoped board authority or an authorized automatic writer. Neither path requires the user to relay a message. Keep intake non-dispatching until the graph, assignments, holds and eligibility are verified. Read back saved IDs, fields and dependency direction. If a write times out, report unconfirmed items separately. Reconcile all states before retrying; never replay a whole batch blindly. If no safe writer exists, report the access gap. A proposed list is not saved work.
4. **Drive execution.** PM orders eligible tasks within the WIP limit, parks excess work and tracks progress and recovery. Check for a current claim and actual run before reporting a start. Keep one implementation writer per change. Reuse the diagnosis, branch, failing example and patch. The authorized writer makes the smallest compatible change and tests it locally with isolated synthetic dependencies, including regressions and browser behavior where relevant. A routine failure goes back to that writer without a new ticket or plan approval.
5. **Keep context.** Use the existing card for decisions, scope revision, current writer, claims, dependencies, verified checkpoint, tests, findings, commits, PRs, holds and next action. After interruption PM recovers this record by key or tracker ID, checks live state and resumes only eligible work. Verify the old claim and run have ended before any change of writer. Never promise background progress without an observed runner. A status request is read-only.

### Kanban ticket standard

PM uses this format for new and revised BWA tickets, including cards written on PM’s behalf. Put **Deliverable** and **Done when** first so a reader can tell what to collect and how to verify it without opening the comments. Keep each to one short line. Follow with **five sentences**, one per remaining field.

```markdown
- **Deliverable:** <specific output and where to find it>
- **Done when:** <measurable result and evidence required on this card>
- **Description:** <who needs what change and why>.
- **Acceptance:** <observable behavior and what must stay unchanged>.
- **Dev notes:** <scope, critical hold or dependency, and link to detailed requirements>.
- **RED:** <failing example or missing evidence before the change>.
- **GREEN:** <repeatable check, expected result and regression control>.
```

**Example: keep a cleared portfolio empty** (illustrative, not an assignment)

- **Deliverable:** Dashboard fix, regression test and route notes in one feature commit
- **Done when:** The card links the commit and a passing browser trace showing zero personal holdings after sign-in.
- **Description:** A member who clears the last holding should not have to remove demo positions again.
- **Acceptance:** The personal portfolio stays empty while the guest demo still shows samples.
- **Dev notes:** Use synthetic accounts and the [E01 example](PROMPTS.md#e01-example); no staging writes.
- **RED:** Clear the last holding, visit the profile and sign in again to reproduce the unwanted insertion.
- **GREEN:** Repeat the journey, check stored holdings and confirm the demo leaves a second account untouched.

**Keep the card short.** Link specifications, decisions, test matrices and logs by attachment ID or stable revision rather than pasting them into the body. Keep active limits visible. When shortening a card, preserve its original requirements in a linked artifact and read back the saved fields, owner, priority, dependencies and holds. Editing the text does not release work.

**Verify the artifact before closing.** The writer links the actual output and sanitized evidence on the same card. PM checks that the links resolve, the evidence covers the exact version and the stated criteria pass. If proof is missing, keep the card open with the gap, owner and next action. Otherwise record the verified result in Kanban, link any separately scoped follow-up and confirm the saved status.

| Scope | Evidence to record |
| --- | --- |
| Feature or repair | Tested commit, tests and documentation, commands and results. A patch with base and digest suffices only for an explicitly patch-only handoff. If publication or CI is required, verify the PR head and required checks. |
| Plan, report or offline proof | Versioned document or evidence bundle, what was checked, findings and limits. A plan does not complete implementation. A recurring report completes one cycle, not the standing tracker. |
| Epic release | Map each criterion to its feature commit, test and [integrated release](#feature-commits-and-epic-releases). Verify independent review, checks, authorized rollout and dated journey results on the serving revisions. Do not require a separate PR per feature. |

### Specialist exceptions

Use [matching instructions](README.md#using-profile-instructions). PM records assignments. The technical lead supplies the existing diagnosis and identifies a specific gap, not a second queue of tickets. BA resolves missing domain examples, App Dev contributes bounded application work and Infra Dev handles infrastructure within separate authority. Return evidence on the same task. The technical lead integrates the result where authorized. Independent review is mandatory, even when no specialist wrote code.

### Decisions and holds

PM decides routine sequencing and tradeoffs within scope. Escalate only the affected action for a genuine hold, changed outcome, new cost, security or data boundary, expanded rights, breaking contract or irreversible step. State the decision, recommendation, consequence and exact release condition. Continue unaffected work. Preserve stricter repository rules. Never split, transfer, promote or retry work to evade a hold. A policy update releases no existing assignment.

## Feature commits and epic releases

**The PR is the source of truth for the release.** Kanban records work and links to the PR. Read the live PR base, head, commits, files, checks and discussions. A local edit or commit does not establish what GitHub contains.

- Group each feature with its tests, documentation and required memory-bank updates in a meaningful commit. Respect repository review order, including pre-commit review. Preserve feature history; avoid squashing distinct features into one anonymous change.
- Prepare one integrated application PR into `staging` for the complete epic, not a staging PR per feature. For multiple repositories use one linked release PR per changed repository, with a shared criterion list, compatible revisions, rollout order and joint proof. Do not silently close, retarget or consolidate earlier PRs. This Team policy follows its own review and base branch.
- Record scope, decisions, alternatives, tradeoffs, test evidence, unresolved checks, risks and rollback in the PR. Keep private IDs, user data and internal evidence off public surfaces. Map each criterion to its task, feature commit and test in the private tracker, then to the release PR and reviewed head.
- Require an affirmative [independent review](roles/datatradr-reviewer/AGENTS.md) of the complete integrated candidate and passing required checks. No contributor approves their own work. A timeout, silence, no-findings bot comment or stale review is not approval. Fix findings without another user prompt. Repeat affected tests and renew review for changed candidates, including affected cross-repository combinations.
- Authorized humans decide protected merges and deployments. Record the actual merge and rollout separately. Verify the serving revisions and routes for every affected service. Observe each required outcome and invariant on that build using authorized isolated staging data. A local pass, a merge or a healthy endpoint alone cannot prove delivery.
- PM closes the epic and verifies the saved state only when all required outcomes pass on the intended staging build, required reviews and checks cover the release, and no blocker or applicable hold remains. Report missing proof against specific criteria until then. No further routine sign-off. Production remains separate.

## Runtime scope

This policy does not itself install a profile, grant tools, change routing or authorize operational actions. Check [runtime access](#enable-or-revert) at activation, not as an approval step per journey. Track [dispatcher failures](ORCHESTRATION_FIXES.md) and [pilot results](#epic-1-pilot) separately.

## Why this design

| Approach | What it solves | Cost or failure mode |
| --- | --- | --- |
| [Original flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Short prompts and familiar paths | Agents must infer who resumes stalled work and what proves delivery across services. |
| [Technical delegation proposal, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Separates business needs from technical assignments and preserves human holds | All technical assignments pass through the Tech Lead. Waiting for that handoff can stall an otherwise ready journey. |
| [PM delivery prompt, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | Gives one agent the full delivery sequence, restart rules and proof requirements | Specialists depend on the PM relaying the rules. Assignment authority overlaps with the Tech Lead in #5. |
| [Initial PR #12 design](https://github.com/darkstar4401/BWA_Team/blob/3028269106d0d4b443fe5f280415bea9fdf4e52b/DELIVERY_MODEL.md) | Six versioned role files and a reusable epic prompt | Mandatory delegation can repeat the Tech Lead’s investigation and delay edits for a second planning round. |
| [E01 hybrid pilot, PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) | Astra could implement an enabled E01 journey. | Outside the pilot the default still required a handoff. |
| **PM-owned epic** | One user request covers task creation, technical delivery and staging proof. | An integrated release can wait on one feature. Surface dependencies early and preserve individual commits for diagnosis. |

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

An authorized operator records the previous definitions and installs the reviewed roles from the exact merged Team revision using the supported profile-management process. Check installed identity instructions, project context, allowed operations and the normal session entry point for conflicts. Preserve unrelated configuration and protected boundaries. A checkout, model name or tool listing proves no permission. Verify the technical writer's actual authority separately.

If a check fails, pause the affected capability. Preserve evidence, assignments and holds. The operator restores the previous working configuration if necessary and checks it in fresh sessions. Do not test activation by restarting application work.

### Workflow acceptance criteria

Use a synthetic epic on a separate, non-dispatching Kanban board. Confirm isolation first. Use supported board operations and independent readback, never raw database writes. Record session identities and loaded revisions privately. These are expected results, not a record of execution.

| Case | Required observation |
| --- | --- |
| Fresh PM session, single delivery request | PM creates one tracker and two tasks: A saves a preference, B displays the saved preference. Read back the three distinct IDs, scope revision, criteria, assignees and membership. A blocks B, not the reverse. Neither waits for the tracker. Zero worker starts. |
| Ticket clarity and evidence | Read back both tasks in the [seven-field format](#kanban-ticket-standard). Identify each output and completion test from the body alone. A missing artifact or a result for the wrong revision leaves the task open. Verify the matching artifact and result before closure. |
| Interrupted intake or lost reply | Start another PM session with only the key or tracker ID. Reconcile partial writes, preserve completed or held work and create only missing records. Replay yields the same IDs and one dependency. A failed writer with no receipt leaves intake unconfirmed. |
| Recovery and status | Recover decisions, progress, checkpoints, active claims, holds, commits, PRs and next eligible action without chat history. A status-only request leaves tasks, comments, links and runs unchanged. |
| No user relay | Give only the original delivery request. With a working board route, verify the saved graph without a second approval, a profile switch or a user forwarding instructions. With the route unavailable, PM reports the specific access gap without claiming success or asking the user to carry messages. |
| Specialist assignment | In a separate scenario, omit a domain rule needed to decide an example. Verify that PM records one bounded BA assignment on the same epic with the existing example and scope. Supply a simulated BA answer on that task. PM uses it to resolve the example, keeps the same writer and requires neither a BA sign-off nor a second investigation. |
| Ordinary failure or review finding | Reuse the writer and checkpoint without another approval. A changed candidate requires fresh independent review. No duplicate assignment or release of held work. |
| Single-repository release | Show two distinct feature commits and tests in one integrated staging PR. Trace each criterion through its task, commit, test, PR head, independent verdict, protected merge, rollout, serving revision and observed result. Distinguish simulated evidence from actual deployment. |
| Multi-repository release | Use one linked staging PR each for Dashboard and Backend. Keep the epic open if either serving revision is wrong, even when both PRs merged. Change one head and require renewed review of the affected combination. Require the reviewed pair on the actual request path and a passing joint journey before closure. |
| Negative controls | Vary one fact at a time: missing criterion, stale review, failing required check, unresolved finding, pending merge, wrong serving revision or active hold. In every case the tracker stays open. A scope change preserves unaffected evidence. |
| Complete evidence | With every gate satisfied PM records completion exactly once. Read back the closed tracker and evidence. A synthetic exercise does not close a real epic. |

### Measure the pilot

Use existing run history, Kanban events and the PM brief. Compare matched cases where possible. For a controlled replay, isolate worktrees and hold the starting commit, examples, target and review standard constant. Keep replay results separate from real deliveries.

| Mode | Who implements | Comparison |
| --- | --- | --- |
| A | Historical delegated App Dev with observed provider | Establish the baseline where evidence exists. |
| B | Historical or isolated App Dev with Astra, otherwise unchanged | Compare with A to assess model choice. |
| C | Authorized technical writer under PM epic ownership | Compare with B to assess the cost of handoffs. |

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
