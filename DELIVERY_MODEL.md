# BWA delivery model and tuning guide

**One accountable, autonomous agent per repository.** Each [repo agent](README.md#roster) owns the codebase's contribution to the approved epic from outcome discovery through verified staging. The [shared agent instructions](roles/REPOSITORY_AGENT.md) define the operating authority, not a chain of people or profiles.

## How a journey moves through the team

1. **Establish scope.** Resolve the approved product revision, actors, examples, invariants, exclusions, priority and target. Respect the repository boundary. Include all newly discovered work necessary to deliver the approved outcome; record separate product outcomes outside the epic. Reconcile existing cards, branches, commits, PRs and evidence before creating new work.
2. **Plan and execute directly.** The repository agent creates the missing stories and subtasks, sequences them, investigates, implements, tests and fixes within its repository. A delivery assignment authorizes ordinary in-scope work. No required BA analysis, Tech Lead plan, App Dev assignment, Infra Dev handoff, or user reapproval. Do not manufacture work if a criterion already passes: prove it and move on.
3. **Use one epic per participating repository.** Search all states by journey ID, repository and behavior. Reuse the corresponding suffixed epic and cards, with each implementation task owned by its repository agent. Record the deliverable, observable acceptance evidence, repository, prerequisite and next action; create only missing work. Link actual prerequisite to dependent, not the open epic to its own tasks. Keep intake non-dispatching until readback confirms IDs, owner, scope, dependency direction, holds and eligibility. If a write fails, reconcile partial results before retrying; report missing authority or unconfirmed writes honestly.
4. **Coordinate dependencies, never hand off ownership.** If a criterion needs work in another repository, record the exact API/data contract, expected behavior, counterpart ownership, compatible revisions and joint test on your epic and link the counterpart epic. Continue unaffected work. Each agent implements and verifies its own side; neither becomes an epic manager or transfers its implementation responsibility. Keep one active writer for each change and reconcile existing claims and runs before continuation.
5. **Recover forward.** Use the repository epic, source revision, scope, decisions, claims, checkpoint, tests, commits and PRs; update the same records. Retry routine failures, correct review findings, and retest without asking permission again. Verify actual work and runner state before reporting progress. Status-only requests are read-only.

### Acceptance-driven TDD

Work on one required behavior at a time. Reuse revision-matched evidence when it proves the criterion. If proof is missing, run the smallest relevant existing check first. A passing result advances the card without a new test or code change.

1. **RED.** For a missing feature or observed defect, reuse the failing acceptance check or reproduce the gap with one minimal example. Confirm it fails for the expected reason. An unavailable environment or missing artifact does not establish a product defect.
2. **GREEN.** Once the gap is established, implement the smallest compatible change immediately. Rerun the same check. If it still fails, correct the implementation before broadening tests.
3. **Refactor only as needed** for correctness, compatibility or maintainability. Repeat affected checks after changes.
4. **Deliver.** Run affected regressions and mandatory checks, verify the applicable journey and record results. Stop expanding tests once acceptance and required checks pass. Commit the change and advance to the next unmet criterion or release step.

Defer hypothetical cases unless an explicit requirement or a concrete material risk warrants a focused check. Reuse existing tests before adding one. Do not create work for coverage alone, duplicate tests, build speculative suites or introduce test infrastructure without a demonstrated need. Preserve all required security, financial correctness, data integrity and repository checks, including approved E01 assertions about service calls and work that must stay idle.

### Kanban ticket standard

The repository agent uses these seven fields on new or revised cards. Keep the first two to one line each and the rest to one sentence each.

```markdown
- **Deliverable:** <output and location>
- **Done when:** <measurable result and proof required on this card>
- **Description:** <who needs the change and why>.
- **Acceptance:** <observable behavior and what must stay unchanged>.
- **Dev notes:** <repository, scope, prerequisites, holds, next action and spec link>.
- **RED:** <observed gap, or mark N/A with the passing baseline or evidence still needed>.
- **GREEN:** <repeatable acceptance check and expected result, linking existing proof when sufficient>.
```

**Example — cleared portfolio**

- **Deliverable:** Dashboard fix and route notes in one commit with linked verification
- **Done when:** Card links the tested commit and passing browser trace showing zero personal holdings after sign-in.
- **Description:** Members should never have to remove demo holdings after clearing their portfolio.
- **Acceptance:** Personal holdings stay empty while guests still see samples.
- **Dev notes:** In Dashboard, run the [E01](#epic-1-pilot) journey locally with synthetic accounts and no staging writes.
- **RED:** After clearing the last holding and signing back in, the existing browser check finds demo positions in the personal portfolio.
- **GREEN:** Rerun that check and verify zero saved holdings, visible guest samples and an untouched second account.

Keep holds visible. When shortening a card, link the original requirements at a stable revision and read back the fields, owner, priority, dependencies and holds.

Before closing, the owning agent links the output and sanitized proof on the card, opens the links and checks every criterion against the exact revision. Missing, broken or stale proof keeps the card open with the gap, owner and next action. Record the result and read back the saved status.

| Scope | Required evidence |
| --- | --- |
| Feature or repair | Link the tested revision, checks run, commands, results and required docs. Identify the change commit when code changed. Existing checks count. For explicit patch-only work, include patch, base and digest. Verify PR head and checks when required. |
| Plan, report or offline proof | Versioned artifact, checks, findings and limits. A plan closes only planning. A recurring report closes one cycle only. |
| Repository epic release | Map each criterion to its verified revision, acceptance evidence and [integrated release](#feature-commits-and-epic-releases). Verify required independent review and checks, authorized rollout and dated journey results on the actual serving revisions. |
| Scheduled completion story | Link all required closed repository epics, their results and revision-matched full journey proof. Follow the [completion rules](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story). |

### Decisions and holds

Agents settle implementation tradeoffs, sequencing, retries and discovered in-scope tasks. Surface only the concrete decision required when an outcome changes, necessary access is unavailable, or a genuinely protected action is pending. Continue independent work. Existing holds and repository rules persist; a new policy or task does not release them. No user relay, separate queue of routine approvals or second management stream.

## Feature commits and epic releases

Each published PR is the source of truth for its repository release. Map each criterion to a task and proof on that repository's epic. Use the [record names](HYBRID_AGENT_KANBAN_WORKFLOW.md#records-for-one-journey) to distinguish epics from the completion story.

- Apply [acceptance-driven TDD](#acceptance-driven-tdd). Test unpublished changes locally and include required documentation and memory-bank updates in meaningful feature commits. Reuse current proof for criteria that already pass.
- Prepare one coordinated integrated staging PR per changed application repository; link all PRs, compatible heads, rollout order, joint tests, risks, unresolved checks and rollback. Do not silently close or retarget older PRs. BWA Team policy changes use the Team repository's own integration branch.
- For E01 and any repository or epic requiring independent review, obtain an affirmative independent verdict on the exact integrated candidate and affected combination. Review is a verification capability, not a standing role or transfer of ownership. The repository agent fixes findings, repeats affected tests and renews review as needed; no contributor approves their own work.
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
| [Hybrid Astra, PR #12](https://github.com/darkstar4401/BWA_Team/pull/12) | Autonomous implementation in an enabled E01 lane | Role chain remains the default elsewhere. |
| **Repository-agent ownership** | One agent carries all necessary capabilities and delivers its repository's epic contribution | Cross-repository contracts and integrated proof still require coordination; these are concrete dependencies, not internal handovers. |

The new model replaces the previous roles instead of adding another layer. It is designed to reduce waiting, repeated investigation, duplicate starts and user intervention; measure those effects rather than assume improvement. [Prior orchestration findings](ORCHESTRATION_FIXES.md) concern actual scheduler/reviewer failures, not a validated estimate of handover cost.

## Epic 1 pilot

[E01](BOOT.md#e01--user-journeys) remains the product source; preserve its approved pinned revision and prior evidence. The following illustrates how repo ownership works, not a new assignment or a replacement for seven workstreams.

| Journey | Repository ownership and joint proof |
| --- | --- |
| Empty portfolio/demo isolation | Dashboard owns user-visible empty state, identity and local behavior; Backend owns its API/data and demo isolation. Verify new account, clear, remove last holding, refresh, sign-in and guest demo without personal inserts. |
| Partial import and persistence | Each owns its parser/API/UI/persistence slice. Verify 95 valid and five rejected rows, exported five, correction and retry into 100 unique rows without losing saved positions. |
| Calculations and briefing | Backend owns deterministic simulation, shared market facts, eligibility and dated summary. Dashboard renders and refreshes the selected portfolio faithfully. Verify one briefing per eligible populated portfolio/session, no refresh-triggered AI generation, correct drift/cash, freshness and actual owning portfolio. |
| Integrated editor and reports | Test real user interactions and served API revisions; verify saved state and report identity agree for the same selected portfolio and owner. |

Reconcile work already completed for E01 and retain current valid evidence. Unfinished requirements and pending release proof remain open; existing holds are not changed by this policy.

### Enable or revert

Operator-managed after the reviewed merge. Capture prior setup and approved repo roster; load each new profile with both its shared and repository-specific instructions, confirm identity, permissions and target repository in fresh sessions. Map existing active tasks to their appropriate repository owners without losing IDs, holds, evidence or checkpoints; reconcile active claims before changing ownership. Preserve prior cross-repository records as history and link their evidence to the appropriate repository epics. Reconcile existing IDs before creating any replacement record. Remove legacy dispatch/routing references, including previously installed board-recovery jobs and role-based watchers, before relying on the new profiles. Legacy read-only scripts and historical runbooks in handoffs/ are retained unchanged for continuity, not new role definitions.

These are acceptance considerations for operator deployment, not changes made by this PR. Preserve unrelated jobs and settings; rollback restores verified configuration without rewriting evidence.

### Workflow acceptance criteria

Use an isolated non-dispatching board and synthetic epic. These are expected results, not executed runtime tests.

| Case | Required observation |
| --- | --- |
| Single-repo delivery | One repository agent plans, creates missing tasks, writes and tests its own code, records meaningful commits, opens one integrated PR and verifies the serving result; zero mandatory functional role handovers. |
| Existing failure | An existing check reproduces the gap. Implementation follows immediately and the agent reruns that check without creating a duplicate. |
| Passing behavior or missing proof | Reuse current proof or verify the behavior first. A passing result advances the criterion without a test-only task. |
| Missing feature | One failing acceptance example leads directly to implementation. Verify affected behavior and mandatory checks before advancing. |
| Resume or lost write response | Recover from journey ID plus repository or repository epic ID, reconcile partial writes, preserve existing evidence and claims; no duplicated task, dependency, implementation or approval. |
| Newly discovered task | Necessary in-repo work is created and executed without owner approval; separate product outcome is recorded separately. |
| Cross-repo dependency | Each repo agent owns its change, documents exact contract/expected result on its own epic and links the counterpart epic, then continues unaffected work. One linked PR per changed repository; keep criterion open for wrong serving revision or incompatible pair. |
| Ordinary failure/review finding | Same repo owner investigates and fixes, reruns affected checks; no reassignment or second plan. Review remains independent where required. |
| Existing holds and missing access | Affected action stays pending; other eligible work proceeds. Confirm no duplicate claims or launch through retry or decomposition. |
| Status and complete evidence | Status requests are read-only. Each agent closes only its proven epic. A missing required epic, stale build or absent joint proof keeps the completion story open. |
| Scheduled reconciliation | With both required epics closed and joint proof current, close one unsuffixed story. Repeat without duplication. Reopen the same story if an epic reopens or evidence becomes invalid. |
| Legacy role retirement | Fresh sessions load only applicable repo-agent instructions; no active dispatch target or required handoff names a retired profile. |

### Measure the pilot

Use historic run history and the repository epics, completion story and existing brief, not a new reporting stream. Compare matched journeys from the role-chain and repository-owned models using the same starting revision, scope and acceptance standard. Keep replay evidence separate from real deliveries. Record actual provider/model, instruction revision, assignment and first action times, blocked intervals and causes, review verdict, merge/rollout, verified demonstration, human interventions, retries, token/cost evidence if available and seven-day reopens. Keep the original start through retries and include unfinished work and unknown data.

The pilot succeeds if comparable verified delivery improves without more human intervention, weakened verification, duplicate work or regressions. One success or a lower message count does not establish improvement.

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

Record evidence, sample sizes, elapsed UTC time and missing data; never improve a metric by dropping failures or splitting criteria. Compare like-for-like, with runtime incidents separated from workflow delays.

## Maintain and tune

- Compare the new model to the historical role chain using the same approved scope and verification standard; record instruction revision, actual provider, cost where available and capacity changes. Preserve [historical routing baseline](handoffs/routing-pilot/BWA-team-pilot-baseline-1018.md) as historical evidence, not a reason to restore specialist routing.
- Aim for zero duplicate starts, unsupported completion claims and unauthorized writes. Fix recurring defects concretely on the existing record.
- Tune one bottleneck at a time, measure the next comparable period, and keep a change only if verified delivery improves without higher reopens or degraded evidence. Use the existing weekly review; no parallel reports.
