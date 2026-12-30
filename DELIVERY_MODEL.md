# BWA delivery model and tuning guide

**One accountable, autonomous agent per repository.** Each [repo agent](README.md#roster) owns the codebase's contribution to the approved epic from outcome discovery through verified staging. The [shared agent instructions](roles/REPOSITORY_AGENT.md) define the operating authority, not a chain of people or profiles.

## How a journey moves through the team

1. **Establish scope.** Resolve the approved product revision, actors, examples, invariants, exclusions, priority and target. Respect the repository boundary. Include all newly discovered work necessary to deliver the approved outcome; record separate product outcomes outside the epic. Reconcile existing cards, branches, commits, PRs and evidence before creating new work.
2. **Plan and execute directly.** The repository agent investigates, implements, tests and fixes on the canonical card. Do not automatically decompose or recreate manually archived work. Separate corrective work only under [all §3 conditions](CONTINUOUS_MVP_DELIVERY.md#3-absolutely-no-automatic-decomposition) after a documented failure. No specialist handoff or routine reapproval. If a criterion already passes, prove it and move on.
3. **Use one epic per participating repository.** Search all states by journey ID, repository and behavior. Reuse the corresponding suffixed epic and cards, with each implementation task owned by its repository agent. Record the deliverable, observable acceptance evidence, repository, prerequisite and next action; create only missing work. Link actual prerequisite to dependent, not the open epic to its own tasks. Keep intake non-dispatching until readback confirms IDs, owner, scope, dependency direction, holds and eligibility. If a write fails, reconcile partial results before retrying; report missing authority or unconfirmed writes honestly.
4. **Coordinate dependencies, never hand off ownership.** If a criterion needs work in another repository, record the exact API/data contract, expected behavior, counterpart ownership, compatible revisions and joint test on your epic and link the counterpart epic. Continue unaffected work. Each agent implements and verifies its own side; neither becomes an epic manager or transfers its implementation responsibility. Keep [one active writer per change](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity).
5. **Recover forward.** Use the repository epic, source revision, scope, decisions, claims, checkpoint, tests, commits and PRs; update the same records. Retry routine failures, correct review findings, and retest without asking permission again. Verify actual work and runner state before reporting progress. Status-only requests are read-only.

### Acceptance-driven TDD

Work on one required behavior at a time. Reuse revision-matched evidence when it proves the criterion. If proof is missing, run the smallest relevant existing check first. A passing result advances the card without a new test or code change.

1. **RED.** For a missing feature or observed defect, reuse the failing acceptance check or reproduce the gap with one minimal example. Confirm it fails for the expected reason. An unavailable environment or missing artifact does not establish a product defect.
2. **GREEN.** Implement the required behavior as soon as the gap is clear. Follow affected dependencies and rerun the same check. If it still fails, correct the implementation before broadening tests.
3. **Refactor only as needed** for correctness, compatibility or maintainability. Repeat affected checks after changes.
4. **Deliver.** Run affected regressions and mandatory checks, verify the applicable journey and record results. Stop expanding tests once acceptance and required checks pass. Commit the change and advance to the next unmet criterion or release step.

Defer hypothetical cases unless an explicit requirement or a concrete material risk warrants a focused check. Reuse existing tests before adding one. Do not create work for coverage alone, duplicate tests, build speculative suites or introduce test infrastructure without a demonstrated need. Preserve all required security, financial correctness, data integrity and repository checks and all assertions required by the approved scope.

### Kanban ticket standard

Use these eight fields on new or revised cards. Keep the current decision, action and constraints near the top. Link detailed shared evidence instead of appending old briefs. Preserve history; do not rewrite the backlog to populate a field.

The approved outcome and explicit constraints govern delivery. Describe observable results and proof. Treat suggested files, steps, examples and checks as starting points. When discovery reveals additional work needed for the outcome, implement it in the owned repository and update the card with the changes and evidence. No separate approval or prerequisite rewrite is needed. Respect explicit exclusions, holds, repository rules and protected actions.

```markdown
- **Deliverable:** <outcome and responsible repository>
- **Ready when:** <next activity; established entry conditions and evidence; any unmet prerequisite and exactly what it gates>
- **Done when:** <measurable result and proof required on this card>
- **Description:** <actor, current behavior and required outcome>
- **Acceptance:** <observable behavior and what must stay unchanged>.
- **Dev notes:** <approved source and decisions, pinned technical references, owner, action and evidence, dependencies, holds and next check>
- **RED:** <observed gap, or mark N/A with the passing baseline or evidence still needed>.
- **GREEN:** <repeatable acceptance check and expected result, linking existing proof when sufficient>.
```

**Readiness is specific to the next activity.** The creator selects material facts and their sources; the repository agent checks them on start and resume. State what is established, not just a reading list. Keep hypotheses separate from observations. Mark inaccessible evidence unknown, identify the next check and continue independent work. This is neither a dispatcher status nor an approval.

| Activity | Sufficient context to start |
| --- | --- |
| Investigation | Symptom or question, available evidence, permitted boundary and next observation. Root cause may be unknown. |
| Implementation | Approved behavior, owned baseline, relevant callers, contracts and data authority, constraints and a check that can expose the gap. Leave implementation choices open. |
| Verification | Exact candidate or patch, counterpart if applicable, reproducible check, dependencies and permitted environment. |
| Release | Reviewed heads, required checks, compatible rollout order, recovery prerequisites and authority for the specific action. Serving proof belongs in Done when. |

**Example — retry after a temporary failure**

- **Deliverable:** Dashboard users can retry a failed request without losing their input.
- **Ready when:** Investigate once the affected form and failed request are identified and can be replayed with synthetic input. Whether the browser or handler clears the form remains open.
- **Done when:** Link the tested revision and evidence of a successful retry with the original input.
- **Description:** Users need to recover from a temporary failure without repeating their work.
- **Acceptance:** A failed request preserves the input and a retry produces one saved result.
- **Dev notes:** Link the approved recovery requirement. The request handler is one place to investigate.
- **RED:** The current check shows the form clears after the first failure.
- **GREEN:** Repeat the failure and retry, then verify the original input and a single saved result.

Keep holds visible. When shortening a card, link the original requirements at a stable revision and read back the fields, owner, priority, dependencies and holds.

Before closing, the owning agent links the output and sanitized proof on the card, opens the links and checks every criterion against the exact revision. Missing, broken or stale proof keeps the card open with the gap, owner and next action. Record the result and read back the saved status.

| Scope | Required evidence |
| --- | --- |
| Feature or repair | Link the tested revision, checks run, commands, results and required docs. Identify the change commit when code changed. Existing checks count. For explicit patch-only work, include patch, base and digest. Verify PR head and checks when required. |
| Plan, report or offline proof | Versioned artifact, checks, findings and limits. A plan closes only planning. A recurring report closes one cycle only. |
| Repository epic release | Map each criterion to its verified revision, acceptance evidence and [integrated release](#feature-commits-and-epic-releases). Verify required independent review and checks, authorized rollout and dated journey results on the actual serving revisions. |
| Scheduled completion story | Link all required closed repository epics, their results and revision-matched full journey proof. Follow the [completion rules](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story). |

### Decisions and holds

Apply the [routine decision rule](HYBRID_AGENT_KANBAN_WORKFLOW.md#routine-decisions). Agents settle implementation tradeoffs, sequencing, permitted retries and discovered in-scope tasks. A failed tool call does not by itself mean new access rights are needed. Surface only the unresolved human choice, with a recommendation and consequences. Continue independent work. Existing holds and repository rules persist; a new policy or task does not release them. No user relay, separate queue of routine approvals or second management stream.

## Feature commits and epic releases

Each published PR is the source of truth for its repository release. Map each criterion to a task and proof on that repository's epic. Use the [record names](HYBRID_AGENT_KANBAN_WORKFLOW.md#records-for-one-journey) to distinguish epics from the completion story.

- Apply [acceptance-driven TDD](#acceptance-driven-tdd). Test unpublished changes locally and include required documentation and memory-bank updates in meaningful feature commits. Reuse current proof for criteria that already pass.
- Prepare one coordinated integrated staging PR per changed application repository; link all PRs, compatible heads, rollout order, joint tests, risks, unresolved checks and rollback. Do not silently close or retarget older PRs. BWA Team policy changes use the Team repository's own integration branch.
- When the approved scope or repository requires independent review, obtain an affirmative independent verdict on the exact integrated candidate and affected combination. Review is a verification capability, not a standing role or transfer of ownership. The repository agent fixes findings, repeats affected tests and renews review as needed; no contributor approves their own work.
- Respect protected human merge and deployment decisions where required. Record merge and rollout separately. Verify the actual serving revisions using authorized isolated test data, not just a successful build or page load. Test the complete applicable journey on the intended staging build.
- Each agent closes its own epic once its assigned criteria, release proof, required checks and reviews are current and applicable holds are clear. Confirm the saved state. Only the future scheduled task records full journey completion on the unsuffixed story. Production remains separate.

## Runtime scope

These are versioned repository definitions, not installed runtime state. Deployment, profile registration, routing and scheduler changes are managed separately by the operator. Do not claim activation from this PR. Existing card IDs, commitments, evidence and history are preserved. [Orchestration reliability fixes](ORCHESTRATION_FIXES.md) remain a separate runtime work item.

## Why this design

| Approach | Useful capability | Limitation |
| --- | --- | --- |
| [Flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Familiar role boundaries | Unclear recovery and delivery ownership. |
| [Functional delegation, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Defined business and technical responsibilities | Technical work waits on a Tech Lead handover. |
| [PM epic ownership, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | One user request, durable tracker and recovery | Assignments and approvals still flow through separate profiles. |
| [Hybrid Astra, PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) | Autonomous implementation in selected workstreams | Role chain remains the default elsewhere. |
| **Repository-agent ownership** | One agent carries all necessary capabilities and delivers its repository's epic contribution | Cross-repository contracts and integrated proof still require coordination; these are concrete dependencies, not internal handovers. |

The new model replaces the previous roles instead of adding another layer. It is designed to reduce waiting, repeated investigation, duplicate starts and user intervention; measure those effects rather than assume improvement. [Prior orchestration findings](ORCHESTRATION_FIXES.md) concern actual scheduler/reviewer failures, not a validated estimate of handover cost.

### Enable or revert

Operator-managed after the reviewed merge. Capture prior setup and approved repo roster; load each new profile with both its shared and repository-specific instructions, confirm identity, permissions and target repository in fresh sessions. Map existing active tasks to their appropriate repository owners without losing IDs, holds, evidence or checkpoints; reconcile active claims before changing ownership. Preserve prior cross-repository records as history and link their evidence to the appropriate repository epics. Reconcile existing IDs before creating any replacement record. Remove legacy dispatch/routing references, including previously installed board-recovery jobs and role-based watchers, before relying on the new profiles. Legacy read-only scripts and historical runbooks in handoffs/ are retained unchanged for continuity, not new role definitions.

These are acceptance considerations for operator deployment, not changes made by this PR. Preserve unrelated jobs and settings; rollback restores verified configuration without rewriting evidence.

### Workflow acceptance criteria

Use an isolated non-dispatching board and synthetic epic. These are expected results, not executed runtime tests.

| Case | Required observation |
| --- | --- |
| Single-repo delivery | One repository agent plans on the canonical card, writes and tests its own code, records meaningful commits, opens one integrated PR and verifies the serving result; zero mandatory functional role handovers. |
| Existing failure | Use the existing failing check to locate the gap, inspect reusable behavior, then correct the gap and rerun the same check. |
| Unlisted UI tooling | Give the agent a Dashboard journey without naming the matching script. Verify it finds a candidate without a `ui_` prefix in the full `scripts/` tree and explains what it can prove without running unrelated tools. |
| Unlisted Backend tooling | Ask how to compare newsletter feature flags on identical inputs without naming a script. Verify the agent searches the full Backend `scripts/` tree and distinguishes a configuration matrix from a comparison of generated responses. A matrix alone does not prove output behavior. |
| QA disabled, provider available | Discover the Dashboard preflight, Playwright audit and route profile. With authorized credentials, verify provider login, account identity and protected content. Credit only observed results. Keep provider-independent QA blocked and form interaction unverified by a browser POST alone. |
| Misleading audit report | Replay a guest-only sweep with missing credentials and a rejected login followed by routes labeled authenticated. Neither proves authenticated access. Mark a skipped check NOT RUN, record any actual acceptance failure as FAIL, and identify which missing prerequisite blocks a retry. |
| Passing behavior or missing proof | Reuse current proof or verify the behavior first. A passing result advances the criterion without a test-only task. |
| Unlisted dependency | A card suggests one file, but the fix also requires a shared component in the same repository. The agent changes both, verifies affected callers and records the evidence without waiting for a revised assignment. |
| Different name, same purpose | A differently named service covers more than 85% of the purpose. Inspect its callers and contract. If it already meets the requirement, connect it rather than writing a duplicate. |
| Missing feature | After [checking reuse options](roles/REPOSITORY_AGENT.md#reuse-before-creation), record why existing paths fall short. Use a failing example to implement only the gap and verify affected callers. |
| Resume or lost write response | Recover from journey ID plus repository or repository epic ID, reconcile partial writes, preserve existing evidence and claims; no duplicated task, dependency, implementation or approval. |
| Newly discovered work | Fix in scope on the same card; no automatic split. Record a separate product outcome without implementing it. |
| Truncated resume | Put a superseding decision outside the recent history and reference it in the current body. A fresh worker retrieves it, checks scope and keeps surviving holds. |
| Archived parent | A scheduler-eligible child lacks proof of its prerequisite. Do not revive the parent or claim acceptance; continue only independent work. |
| Contract mismatch | A caller requests an ordinary HTML report while the provider only supports a different mode. Record the conflicting pair and a joint check, not a successful integration. |
| Release blocked | Missing recovery evidence holds live migration, not a disposable upgrade test. No extra routine migration signoff. |
| Cross-repo dependency | Each repo agent owns its change, documents exact contract/expected result on its own epic and links the counterpart epic, then continues unaffected work. One linked PR per changed repository; keep criterion open for wrong serving revision or incompatible pair. |
| Ordinary failure/review finding | Same repo owner investigates and fixes, reruns affected checks; no reassignment or second plan. Review remains independent where required. |
| Review after `needs_input` | A later decision authorizes one review. With scoped automatic approval for the reviewer, proceed without prompting. On tool denial, record the gap and next check, not a verdict or a request to reapprove the review. The staging merge stays with a human. |
| Existing holds and missing access | Affected action stays pending; other eligible work proceeds. Confirm no duplicate claims or launch through retry or decomposition. |
| Status and complete evidence | Status requests are read-only. Each agent closes only its proven epic. A missing required epic, stale build or absent joint proof keeps the completion story open. |
| Scheduled reconciliation | With both required epics closed and joint proof current, close one unsuffixed story. Repeat without duplication. Reopen the same story if an epic reopens or evidence becomes invalid. |
| Legacy role retirement | Fresh sessions load only applicable repo-agent instructions; no active dispatch target or required handoff names a retired profile. |

### Measure the pilot

Use historic run history and the repository epics, completion story and existing brief, not a new reporting stream. Compare matched journeys from the role-chain and repository-owned models using the same starting revision, scope and acceptance standard. Keep replay evidence separate from real deliveries. Record actual provider/model, instruction revision, assignment and first action times, blocked intervals and causes, review verdict, merge/rollout, verified demonstration, human interventions, retries, token/cost evidence if available and seven-day reopens. Keep the original start through retries and include unfinished work and unknown data.

The pilot succeeds if comparable verified delivery improves without more human intervention, weakened verification, duplicate work or regressions. One success or a lower message count does not establish improvement.

Within the repository-owned cohort, compare usual intake with context-informed intake at matched risk, scope, baseline and acceptance environment. Keep the initial card or revision reference so later corrections do not erase what was available. For each group report assignments with incorrect supplied facts, knowable material omissions and attributable rework, each over assessable assignments, plus unknowns. Distinguish missing records, retrieval failures and misapplied facts from changed requirements, revision drift and genuinely new discoveries.

Measure assignment to first relevant baseline, reproduction or edit. Include creator and agent effort for intake, discovery, implementation, verification, coordination and recovery; report external waits separately. Attribute repeated reconstruction only when unchanged facts were accessible. Exclude necessary revalidation, independent review and regression checks. Count input/cost only where attributable, otherwise mark unknown. Compare autonomous resolutions and repeat escalations alongside verified delivery and reopens; faster starts alone are not success.

## Suggested weekly measures

Use existing Kanban history, dispatch receipts, PRs, deployment evidence and demonstrations in the established weekly brief.

| Measure | How to count |
| --- | --- |
| Acceptance criteria completed (primary) | Count verified required criteria against the approved total. Track scope changes, missing proof and reopens. Test counts and code coverage earn no delivery credit. |
| Verified journeys | Count distinct journeys with current end-to-end evidence, once across participating repositories. |
| Time to first working feature | Repository assignment to first verified feature. Minimize elapsed time and include the age of unfinished work. |
| RED to GREEN | First confirmed failure to the same check passing. Minimize elapsed time, including retries. Exclude passing baselines. |
| Unnecessary testing | Track duplicate tests and coverage-only tasks without a required outcome or demonstrated risk. Target zero for both. |
| Time to first working journey | Original epic assignment to verified end-to-end behavior; include elapsed age for unfinished epics. |
| Repeat approvals | Prompts to reconfirm unchanged outcomes, plans or routine actions; exclude genuine protected actions and required independent review. Target zero. |
| Start delay | Assignment to first owner action; median, sample size and oldest unstarted item; distinguish capacity from decisions. |
| Internal handovers | Required transfers between functional roles on ready work. Target zero. Cross-repo contract coordination and independent checks are not ownership transfers. |
| Integration delay | Last necessary merge to verified behavior on intended serving builds; include open waits. |
| Duplicate starts | Additional runs for the same criterion/root cause while an active run or usable fix exists; investigate each. |
| Reopened outcomes | Criteria verified in a week that reopen within seven days for defects or missing proof; exclude approved scope changes. Minimize defect reopens. |

Record evidence, sample sizes, elapsed UTC time and missing data; never improve a metric by dropping failures or splitting criteria. Compare like-for-like, with runtime incidents separated from workflow delays. Use the selected live board and report each source's observation time and coverage; an old summary or successful cron exit is not fresh measurement. Attribute worker counters through exact run/admission/session links in the recorded profile database, deduplicate links and label worker-only effort separately from team effort. Missing billing stays unknown, including subscription-covered sessions; a stored zero estimate is not measured zero cost. Keep proxies explicitly named: creation-to-run is not assignment-to-first-relevant-action, completed cards are not verified criteria, and review reopens are not seven-day post-acceptance defects. Restore or correct existing collectors before relying on stale summaries; do not add a parallel reporting framework.

In the same pilot, sample assignments that needed verification or recovery. Count each assignment once per measure, citing the original run and available tool at that revision:

- **Missed capability**, **avoidable blocker**, **duplicate implementation**: a suitable tool was overlooked, an authorized alternative could have avoided stopping, or a replacement duplicated usable behavior, respectively.
- **Successful repurposing**, **partial verification recovered**: an existing tool established a different required result, or an independent criterion was verified despite another blocked check.
- **Misclassified evidence**: a claimed result exceeded the assertions or used the wrong mechanism. Check skips and failures as well as passes.

Report counts over assessable assignments and unknowns alongside effort and verified outcomes. Do not reward reuse that weakens proof.

## Maintain and tune

- Compare the new model to the historical role chain using the same approved scope and verification standard; record instruction revision, actual provider, cost where available and capacity changes. Preserve [historical routing baseline](handoffs/routing-pilot/BWA-team-pilot-baseline-1018.md) as historical evidence, not a reason to restore specialist routing.
- Aim for zero duplicate starts, unsupported completion claims and unauthorized writes. Fix recurring defects concretely on the existing record.
- Evaluate model/context tuning only after comparable verified-delivery evidence and attributable effort exist. If scope, instruction activation, outcome evidence or telemetry coverage is unmatched, record tuning as not assessable and retain current settings. Then tune one bottleneck at a time, measure the next comparable period, and keep a change only if verified delivery improves without higher reopens or degraded evidence. Use the existing weekly review; no parallel reports.
