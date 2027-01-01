# BWA delivery model and tuning guide

**Codex owns engineering. [Hermes](roles/datatradr-bwa/AGENTS.md) owns independent QA.** Codex investigates the technical baseline, designs the architecture and features, implements, refactors, fixes defects, writes automated tests and verifies the implementation. Hermes reviews compliance, investigates private runtime behavior and records independent verification. Both follow the [shared requirements](roles/REPOSITORY_AGENT.md) and applicable repository rules.

## How a journey moves through the team

1. **Establish scope.** Resolve the approved product revision, actors, examples, invariants, exclusions, priority and target. Identify the affected BWA applications. Include newly discovered work necessary to deliver the approved outcome. Record separate product outcomes outside the epic. Reconcile existing cards, branches, commits, PRs and evidence before creating new work.
2. **Plan and execute directly.** Codex investigates, implements, tests and fixes on the canonical card. Do not automatically decompose or recreate manually archived work. Separate corrective work only under [all §3 conditions](CONTINUOUS_MVP_DELIVERY.md#3-absolutely-no-automatic-decomposition) after a documented failure. No specialist handoff or routine reapproval. If a criterion already passes, prove it and move on.
3. **Use one project epic for each new journey.** Search all states by journey ID and behavior before creating `User Journey #X - BWA`. Follow the [record and transfer rules](HYBRID_AGENT_KANBAN_WORKFLOW.md#records-for-one-journey) for existing work. Keep the deliverable, affected repositories, observable acceptance evidence, prerequisites and next action on the same card. Keep dependent outcomes on the epic until the [prerequisite check](HYBRID_AGENT_KANBAN_WORKFLOW.md#before-creating-dependent-work) passes. Apply it before creating a card in any state. The epic never blocks its own tasks. Keep intake non-dispatching until readback confirms IDs, owner, scope, dependency direction, holds and eligibility. Reconcile partial writes before retrying and report missing authority or unconfirmed writes.
4. **Follow the behavior across both applications.** Trace the actual caller, handler and persistent state. Record the contract, expected behavior, compatible revisions and joint check once. Codex fixes either side as required, runs independent checks concurrently where supported and checks the integration before independent Hermes QA. Keep [one active writer per change](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity). Respect the existing WIP limits and continue unaffected work.
5. **Recover forward.** Resume on the original records with the approved scope, decisions, claims, checkpoints, tests, commits and PRs for each affected revision. Retry routine failures, correct review findings, and retest without asking permission again. Verify actual work and runner state before reporting progress. Status-only requests are read-only.

### Acceptance-driven TDD

Codex follows this cycle. Hermes reviews the evidence and independently checks the outcome. Work on one required behavior at a time. Reuse current proof where sufficient. If proof is missing, run the smallest relevant existing check first. A passing result advances the card without a new test or code change.

1. **RED.** For a missing feature or observed defect, reuse the failing acceptance check or reproduce the gap with one minimal example. Confirm it fails for the expected reason. An unavailable environment or missing artifact does not establish a product defect.
2. **GREEN.** Implement the required behavior as soon as the gap is clear. Follow affected dependencies and rerun the same check. If it still fails, correct the implementation before broadening tests.
3. **Refactor only as needed** for correctness, compatibility or maintainability. Repeat affected checks after changes.
4. **Deliver.** Run affected regressions and mandatory checks, verify the applicable journey and record results. Stop expanding tests once acceptance and required checks pass. Commit the change and advance to the next unmet criterion or release step.

Defer hypothetical cases unless an explicit requirement or a concrete material risk warrants a focused check. Reuse existing tests before adding one. Do not create work for coverage alone, duplicate tests, build speculative suites or introduce test infrastructure without a demonstrated need. Preserve all required security, financial correctness, data integrity and repository checks and all assertions required by the approved scope.

### Kanban ticket standard

Use these eight fields on new or revised cards. Keep the current decision, action and constraints near the top. Link detailed shared evidence instead of appending old briefs. Preserve history; do not rewrite the backlog to populate a field.

The approved outcome and explicit constraints govern delivery. Describe observable results and proof. Treat suggested files, steps, examples and checks as starting points. When discovery reveals additional work needed for the outcome, Codex implements it in the affected BWA application repositories and Hermes tracks the changes and evidence on the card. No separate approval or prerequisite rewrite is needed. Respect explicit exclusions, holds, repository rules and protected actions.

```markdown
- **Deliverable:** <outcome and affected BWA application repositories>
- **Ready when:** <next activity; established entry conditions and evidence; any unmet prerequisite and exactly what it gates>
- **Done when:** <measurable result and proof required on this card>
- **Description:** <actor, current behavior and required outcome>
- **Acceptance:** <observable behavior and what must stay unchanged>.
- **Dev notes:** <approved source and decisions, pinned technical references, Codex writer, Hermes QA status, action and evidence, dependencies, holds and next check>
- **RED:** <observed gap, or mark N/A with the passing baseline or evidence still needed>.
- **GREEN:** <repeatable acceptance check and expected result, linking existing proof when sufficient>.
```

**Readiness is specific to the next activity.** An investigation can run on the epic while a prerequisite is unresolved. Its readiness cannot authorize a dependent ticket. The creator selects material facts and their sources; each agent checks them on start and resume. State what is established, not just a reading list. Keep hypotheses separate from observations. Mark inaccessible evidence unknown, identify the next check and continue independent work. This is neither a dispatcher status nor an approval.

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
| Project or retained epic release | Map each criterion to its serving revision, independent Hermes acceptance evidence and [integrated release](#feature-commits-and-epic-releases). Verify required independent review and checks, authorized rollout and dated journey results on the actual serving revisions. |
| Scheduled completion story | Link the closed project epic or all required closed legacy epics, their results and revision-matched full journey proof. Follow the [completion rules](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story). |

### Decisions and holds

Apply the [routine decision rule](HYBRID_AGENT_KANBAN_WORKFLOW.md#routine-decisions). Codex settles implementation tradeoffs, sequencing, permitted retries and discovered in-scope tasks. A failed tool call does not by itself mean new access rights are needed. Surface only the unresolved human choice, with a recommendation and consequences. Continue independent work. Existing holds and repository rules persist; a new policy or task does not release them. No user relay, separate queue of routine approvals or second management stream.

## Feature commits and epic releases

The PR records the complete feature request, acceptance criteria and release history. Component commits let reviewers isolate regressions and target corrections. Map both to the [canonical records](HYBRID_AGENT_KANBAN_WORKFLOW.md#records-for-one-journey). Team cache changes follow the Team integration target (`main`).

1. Codex verifies the current remote `staging` tip in each affected application repository and creates the feature branch from that revision.
2. Apply [acceptance-driven TDD](#acceptance-driven-tdd). Make a separate, independently reviewable commit for each logically distinct component, including its tests and required documentation or memory-bank updates. Identify the behavior and checks in the commit.
3. Codex groups related commits into one feature PR per changed repository targeting `staging`. Map criteria to component SHAs and evidence. Link counterpart PRs, compatible heads, joint tests, risks, unresolved checks, rollout order and rollback. Preserve existing PRs unless explicitly reconciled.
4. Before merge, review each commit and the complete feature. Require passing mandatory checks and affirmative independent review of the exact candidate and affected revision pair. Contributors cannot approve their own changes. Codex resolves findings and repeats affected checks. Renew review on changed candidates.
5. Humans decide staging merges. Merge only an approved PR and retain component history, using a merge commit where needed. Do not squash away component commits. Record the merge revision and authorized rollout separately.
6. After deployment Hermes independently verifies the actual serving revisions on staging with authorized isolated data. Exercise the complete journey and affected regressions. Record criterion-level evidence and failures on the card. Codex corrects defects through the same review process and Hermes retests the updated build.

Close the project epic after all assigned criteria pass on the intended serving revisions, release proof, required checks and reviews are current and applicable holds are clear. For retained epics, apply this rule to each approved scope including joint criteria. Confirm the saved state. Only the scheduled task writes the unsuffixed completion story. Production remains separate.

## Runtime scope

These are versioned repository definitions, not installed runtime state. Deployment, profile registration, routing and scheduler changes are managed separately by the operator. Do not claim activation from this PR. Existing card IDs, commitments, evidence and history are preserved. [Orchestration reliability fixes](ORCHESTRATION_FIXES.md) remain a separate runtime work item.

## Why this design

| Approach | Useful capability | Limitation |
| --- | --- | --- |
| [Flat role files](https://github.com/darkstar4401/BWA_Team/tree/e1a815f30d5367eb71ad928730e04047221b8e6d/roles) | Familiar role boundaries | Unclear recovery and delivery ownership. |
| [Functional delegation, PR #5](https://github.com/darkstar4401/BWA_Team/pull/5) | Defined business and technical responsibilities | Technical work waits on a Tech Lead handover. |
| [PM delivery prompt, PR #11](https://github.com/darkstar4401/BWA_Team/pull/11) | One user request, durable tracker and recovery | Assignments and approvals still flow through separate profiles. |
| [Hybrid Astra, PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) | Autonomous implementation in selected workstreams | Role chain remains the default elsewhere. |
| [PM epic ownership, PR #13](https://github.com/darkstar4401/BWA_Team/pull/13) | One accountable PM tracked delivery through staging | Technical direction and implementation could still move among profiles. |
| [Repository ownership, PR #15](https://github.com/darkstar4401/BWA_Team/pull/15) | Each application owner could investigate, implement and verify its own changes | A single failing journey could require two assignments and reconciliation of the same contract. |
| **Codex and Hermes** | One engineering writer and independent staging QA | Deployment or private access delays can leave verification pending |

Measure engineering and QA waits separately using existing records.

### Enable or revert

After a reviewed merge, the authorized operator captures the current profiles, routes, active claims and checkpoints. Verify that a fresh `datatradr-bwa` session loads the shared and BWA instructions, resolves both approved checkouts and has the required application tools, tests, review path and scoped access. Confirm that unrelated repositories, credentials, release authority and WIP limits remain protected.

Route engineering to Codex and QA to Hermes under [writer continuity](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity). Preserve IDs, history, evidence, dependencies and holds. Check dispatch routes, recovery jobs and watchers for duplicate launches. A reporting recipient has no implementation authority from that address alone. Keep historical scripts and runbooks for reference.

These are deployment checks. A source merge does not establish activation. Preserve unrelated jobs and settings. To roll back, pause new assignments, reconcile active writers and checkpoints, restore the verified prior routing and configuration and confirm effective access before resuming. Retain all evidence and existing holds.

### Workflow acceptance criteria

Use an isolated non-dispatching board and synthetic epic. These are expected results, not executed runtime tests.

| Case | Required observation |
| --- | --- |
| Single-repo delivery | Codex branches from current staging and publishes one PR with reviewable component commits. Review covers each commit and the full diff. The approved merge preserves history. Hermes records independent staging proof. |
| Existing failure | Use the existing failing check to locate the gap, inspect reusable behavior, then correct the gap and rerun the same check. |
| Unlisted UI tooling | Give the agent a Dashboard journey without naming the matching script. Verify it finds a candidate without a `ui_` prefix in the full `scripts/` tree and explains what it can prove without running unrelated tools. |
| Unlisted Backend tooling | Ask how to compare newsletter feature flags on identical inputs without naming a script. Verify the agent searches the full Backend `scripts/` tree and distinguishes a configuration matrix from a comparison of generated responses. A matrix alone does not prove output behavior. |
| QA disabled, provider available | Discover the Dashboard preflight, Playwright audit and route profile. With authorized credentials, verify provider login, account identity and protected content. Credit only observed results. Keep provider-independent QA blocked and form interaction unverified by a browser POST alone. |
| Misleading audit report | Replay a guest-only sweep with missing credentials and a rejected login followed by routes labeled authenticated. Neither proves authenticated access. Mark a skipped check NOT RUN, record any actual acceptance failure as FAIL, and identify which missing prerequisite blocks a retry. |
| Passing behavior or missing proof | Reuse current proof or verify the behavior first. A passing result advances the criterion without a test-only task. |
| Unlisted dependency | A card suggests one file, but the fix also requires a shared component in the same repository. Codex changes both, verifies affected callers and records the evidence without waiting for a revised assignment. |
| Different name, same purpose | A differently named service covers more than 85% of the purpose. Inspect its callers and contract. If it already meets the requirement, connect it rather than writing a duplicate. |
| Missing feature | After [checking reuse options](roles/REPOSITORY_AGENT.md#reuse-before-creation), record why existing paths fall short. Use a failing example to implement only the gap and verify affected callers. |
| Resume or lost write response | Recover by journey ID or original epic ID. Reconcile partial writes and both affected worktrees. Preserve evidence and claims without duplicating tasks, dependencies, implementation or approvals. |
| Newly discovered work | Fix in scope on the same card; no automatic split. Record a separate product outcome without implementing it. |
| Truncated resume | Put a superseding decision outside the recent history and reference it in the current body. A fresh worker retrieves it, checks scope and keeps surviving holds. |
| Unverified prerequisite | A proposed contract, a merged change without a passing check, or only one of two verified outputs leaves the dependent outcome on the epic. Inspect all states for zero new dependent cards, including blocked and draft cards. Independent work continues. |
| Verified output changes scope | Replay returns the original portfolio. Reassess the caller against the observed contract. If recovery already passes, record proof and create zero tasks. Otherwise update the epic with the actual gap. |
| Necessary separate correction | All outputs have current passing proof and every §3 condition holds. Create one eight-field correction with evidence links. Repeat after a lost write response and verify the same ID, with no duplicate. |
| Invalidated proof | Reopen or change a prerequisite after a dependent card exists. Preserve that card and its holds. Pause affected work until fresh proof and scope review, then reuse the same ID if needed. |
| Archived parent | A scheduler-eligible child lacks proof of its prerequisite. Do not revive the parent or claim acceptance; continue only independent work. |
| Contract mismatch | A caller requests an ordinary HTML report while the provider only supports a different mode. Record the conflicting pair and a joint check, not a successful integration. |
| Release blocked | Missing recovery evidence holds live migration, not a disposable upgrade test. No extra routine migration signoff. |
| Cross-repo dependency | Codex follows a Dashboard request into Backend, fixes both sides when needed and records the contract, paired revisions and joint result on one card. Link one PR per changed repository. A wrong serving revision or incompatible pair keeps the criterion open. |
| Ordinary failure/review finding | Hermes provides reproduction evidence, Codex corrects and reruns checks, and Hermes retests the corrected serving revision. |
| Review after `needs_input` | A later decision authorizes one review. With scoped automatic approval for the reviewer, proceed without prompting. On tool denial, record the gap and next check, not a verdict or a request to reapprove the review. The staging merge stays with a human. |
| Existing holds and missing access | Affected action stays pending; other eligible work proceeds. Confirm no duplicate claims or launch through retry or decomposition. |
| Status and complete evidence | Status requests are read-only. Close only proven epic scope. A missing required record, stale build or absent joint proof keeps the completion story open. |
| Scheduled reconciliation | Once the project epic or all required retained epics close with current joint proof, the scheduled writer closes one unsuffixed story. Repeat without duplication. Reopen that story if a required epic reopens or evidence becomes invalid. |
| Legacy role retirement | New QA assignments reach `datatradr-bwa`. Only Codex receives implementation work. No legacy profile starts a second writer. |
| Existing repository epic | A live or uncertain writer blocks overlapping succession even with no running cards. After verified stop and checkpoint, the operator retires a stale profile reservation without a reply. Verify one writer on the same IDs with original holds and evidence. |
| Interrupted transition | A partial route or assignment update keeps launches paused. Reconcile or restore; retrying a verified transition starts no duplicate work. A same-profile update needs no transfer. |

### Measure the pilot

Use existing run history, epic records, completion story and established brief. Compare matched journeys across the historical role chain, repository ownership and project ownership using the same starting revision, scope and acceptance standard. Keep replay evidence separate from real deliveries. Record actual provider/model, instruction revision, assignment and first action times, blocked intervals and causes, review verdict, merge/rollout, verified demonstration, human interventions, retries, token/cost evidence if available and seven-day reopens. Keep the original start through retries and include unfinished work and unknown data.

The pilot succeeds if comparable verified delivery improves without more human intervention, weakened verification, duplicate work or regressions. One success or a lower message count does not establish improvement.

Within each ownership cohort, compare usual intake with context-informed intake at matched risk, scope, baseline and acceptance environment. Keep the initial card or revision reference so later corrections do not erase what was available. For each group report assignments with incorrect supplied facts, knowable material omissions and attributable rework, each over assessable assignments, plus unknowns. Distinguish missing records, retrieval failures and misapplied facts from changed requirements, revision drift and genuinely new discoveries.

Measure assignment to first relevant baseline, reproduction or edit. Include creator and agent effort for intake, discovery, implementation, verification, coordination and recovery; report external waits separately. Attribute repeated reconstruction only when unchanged facts were accessible. Exclude necessary revalidation, independent review and regression checks. Count input/cost only where attributable, otherwise mark unknown. Compare autonomous resolutions and repeat escalations alongside verified delivery and reopens; faster starts alone are not success.

## Suggested weekly measures

Use existing Kanban history, dispatch receipts, PRs, deployment evidence and demonstrations in the established weekly brief.

| Measure | How to count |
| --- | --- |
| Acceptance criteria completed (primary) | Count verified required criteria against the approved total. Track scope changes, missing proof and reopens. Test counts and code coverage earn no delivery credit. |
| Verified journeys | Count distinct journeys with current end-to-end evidence, once across participating repositories. |
| Time to first working feature | Original assignment to first verified feature. Minimize elapsed time and include the age of unfinished work. |
| RED to GREEN | First confirmed failure to the same check passing. Minimize elapsed time, including retries. Exclude passing baselines. |
| Unnecessary testing | Track duplicate tests and coverage-only tasks without a required outcome or demonstrated risk. Target zero for both. |
| Time to first working journey | Original epic assignment to verified end-to-end behavior; include elapsed age for unfinished epics. |
| Repeat approvals | Prompts to reconfirm unchanged outcomes, plans or routine actions; exclude genuine protected actions and required independent review. Target zero. |
| Start delay | Assignment to first owner action; median, sample size and oldest unstarted item; distinguish capacity from decisions. |
| Internal handovers | Required transfers between functional roles on ready work. Target zero. Cross-repo contract coordination and independent checks are not ownership transfers. |
| Review pickup | First recorded review readiness to actual reviewer pickup. Keep the original time through retries and report verdict time separately. |
| Correction pickup | Actionable finding to the continuing writer’s first verified response or correction. Distinguish acknowledgment from new tested evidence. |
| Dependency delay | Separate work waiting for a prerequisite, promotion to claim, and the first relevant action. Preserve the reason for shared-writer sequencing. Missing timestamps stay unknown. |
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

- Compare project ownership with repository ownership and the historical role chain using the same approved scope and verification standard. Record instruction revision, actual provider, cost where available and capacity changes. Preserve [historical routing baseline](handoffs/routing-pilot/BWA-team-pilot-baseline-1018.md) as historical evidence, not a reason to restore specialist routing.
- Aim for zero duplicate starts, unsupported completion claims and unauthorized writes. Fix recurring defects concretely on the existing record.
- Evaluate model/context tuning only after comparable verified-delivery evidence and attributable effort exist. If scope, instruction activation, outcome evidence or telemetry coverage is unmatched, record tuning as not assessable and retain current settings. Then tune one bottleneck at a time, measure the next comparable period, and keep a change only if verified delivery improves without higher reopens or degraded evidence. Use the existing weekly review; no parallel reports.
