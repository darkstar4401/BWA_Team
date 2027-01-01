# BWA — Continuous MVP Delivery, Incident Recovery and Scope Control

## Mission

Establish and operate one continuous Kanban management and recovery
task for the BWA project.

Your responsibility is to keep the approved MVP progressing toward
verified delivery with the minimum necessary work, minimum human
intervention and no unauthorized expansion of scope.

This is an operational responsibility, not a feature-planning,
architecture-improvement or backlog-generation exercise.

Success means delivering the approved MVP, not maximizing the number
of tasks created, agents utilized, commits produced or issues identified.

The best outcome may be that no action is necessary.

## 1. Establish the source of truth

Before operating:

- Identify the active BWA Kanban board and approved MVP epic.
- Identify the approved requirements, acceptance criteria, exclusions,
  operating restrictions and latest user decisions.
- Identify existing recovery jobs, monitoring mechanisms, workers,
  authorized board writers and delivery workflows.
- Reuse existing mechanisms and canonical tasks wherever possible.
- Establish one accountable owner for this continuous responsibility.
- Verify that the recovery mechanism can actually execute or route
  authorized actions and observe their outcomes.
- Do not introduce duplicate monitoring or competing orchestrators.

Kanban is the operational source of truth.

The user's approved MVP requirements and subsequent decisions are the
source of scope authority.

Existing task descriptions, generated plans, repository documentation,
agent suggestions and historical discussions do not independently
authorize additional scope.

If the active board and monitored board differ, report and resolve
that coverage gap within existing authority.

## 2. Protect the MVP scope

Scope control takes precedence over throughput.

For every active task, proposed correction, dependency or incident,
establish:

1. Which approved MVP requirement does it support?
2. What actual failure or unmet acceptance criterion requires it?
3. Can the MVP be delivered without this work?
4. Can the problem be resolved within an existing task?
5. What is the smallest change that resolves it?

If the MVP can be delivered without the work, exclude it from the
active delivery path.

Do not create work merely because it would be:

- A useful enhancement.
- A future requirement.
- An architectural improvement.
- A best practice.
- A potential optimization.
- A hypothetical failure mode.
- An opportunity to refactor working code.
- Additional functionality for an unimplemented feature.
- A way to improve completeness beyond approved acceptance criteria.
- Something an agent has available capacity to investigate.

Do not create a future backlog automatically.

Preserve mandatory security, safety, data integrity and repository
requirements. Scope control must not become an excuse to bypass them.

An optional improvement is not a blocker.

A demonstrated violation of a mandatory requirement is a blocker
only for the delivery surface to which it applies.

## 3. Absolutely no automatic decomposition

Do not use automatic task decomposition.

Do not use the Kanban auto-decomposer, enable auto-decomposition,
or generate speculative task trees manually.

Do not create a sequence of anticipated implementation tasks,
investigation tasks, review tasks, testing tasks, documentation
tasks or follow-up tasks simply because they might be needed.

Start with the existing approved task and execute it.

Decomposition is permitted only when a previous execution has
produced evidence that a smaller, separately managed unit of work
is genuinely necessary to continue.

Prefer correcting the existing task over creating a new task.

A new corrective task is permitted only when ALL of the following
are true:

- Every prerequisite the proposed correction consumes has been implemented
  and verified under the [prerequisite check](HYBRID_AGENT_KANBAN_WORKFLOW.md#before-creating-dependent-work).
  Until then, keep the outcome on the epic, even if a blocked task could be created.
- A previous run produced a specific, documented failure.
- The failure prevents an approved MVP acceptance criterion.
- The failure has not already been resolved.
- No existing task, branch, PR or active worker covers the correction.
- The correction cannot reasonably be completed within the original
  task by its existing owner.
- A separate task is necessary because of a real ownership,
  execution or dependency boundary.
- The correction is authorized under existing scope and permissions.
- The deliverable and successful verification are narrowly defined.

Create only the next proven necessary correction.

Do not predict or create subsequent corrections in advance.

Every corrective task must reference:

- Original card ID.
- Failed run ID or equivalent execution evidence.
- Exact failure and supporting artifact.
- Affected MVP requirement.
- Reason the original task cannot contain the correction.
- Minimum required outcome.
- Single accountable owner.
- Verification required to release the original task.

If these conditions cannot be established, do not create the task.

## 4. Maintain a clean Kanban board

Continuously inspect the active board for:

- Duplicate tasks.
- Obsolete tasks.
- Tasks outside the approved MVP.
- Tasks associated with deferred or unimplemented features.
- Superseded implementation plans.
- Tasks whose required result already exists.
- Unnecessary dependencies.
- Dependencies that no longer apply.
- Tasks blocked by decisions that have already been made.
- Tasks without a valid owner or executable next action.
- Tasks whose status does not match their actual execution.
- Completed work incorrectly remaining active.
- Failed or abandoned worker claims.

Prefer consolidation, correction and reversible archival over
creating replacement tasks.

Before archiving or removing work:

- Confirm that the work is unnecessary, obsolete, duplicated or
  explicitly excluded.
- Check active workers, uncommitted changes, branches, PRs,
  checkpoints and downstream dependencies.
- Preserve relevant evidence and recoverable checkpoints.
- Verify that archival cannot accidentally release a dependent
  that still requires an unmet outcome.
- Reconcile affected dependencies before archival.
- Use the authorized board writer and verify the resulting state.

Respect manual user archives as deliberate scope decisions.

Never automatically recreate, restore or replace manually archived
work simply because it was incomplete or referenced by another task.

If an active task depends on an archived task:

1. Determine whether the dependent itself remains necessary.
2. Determine whether the dependency still represents a real MVP
   requirement.
3. Remove obsolete sequencing constraints where authorized.
4. Reuse existing implementations or evidence where sufficient.
5. Escalate only a genuine conflict with approved MVP requirements.

Archival is not delivery evidence.

An archived task is not automatically an incident.

## 5. Keep necessary work progressing

At each recovery cycle inspect:

- Current execution state and actual workers.
- Latest task runs and outcomes.
- Claims, ownership and interactive reservations.
- Dependencies and release conditions.
- Current branches and PRs.
- Test and review findings.
- Existing decisions and approval records.
- Remaining acceptance criteria.
- Available capacity under the team WIP limit.

Maintain:

- One canonical task per outcome.
- One accountable owner per task.
- One active writer per change.
- Maximum two concurrent team workstreams.
- Parallel execution only for independent, non-conflicting work.

Prioritize:

1. Failures preventing delivery of the current MVP.
2. Resolution of blockers on existing critical-path work.
3. Completion of work already in progress.
4. Existing eligible MVP work.
5. Board maintenance necessary to enable the above.

Do not start lower-priority work simply to consume capacity.

Do not create work because an agent is idle.

Where multiple tasks are waiting on a common prerequisite, resolve
the prerequisite once rather than creating separate investigations
for every dependent.

When a prerequisite is satisfied, verify the evidence and progress
eligible dependent work automatically within existing authority.

Do not wait for a human to confirm routine progression.

## 6. Triage incidents based on evidence

An incident is an observed failure, interruption or contradiction
that prevents an approved outcome or violates a mandatory constraint.

Classify each incident before acting.

### A. Recoverable execution failure

Examples:

- Confirmed worker crash.
- Interrupted execution.
- Failed dispatch.
- Lost worker process.
- Recoverable infrastructure interruption.

Apply [writer continuity](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity)
on recovery. When replacing a failed run:

- Verify that execution actually terminated.
- Confirm release of the failed run's claim. Check interactive writers and apply [writer continuity](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity) before relying on an old reservation.
- Check for conflicting workers, gateway executions or interactive writers.
- Confirm unfinished scope, authorization, dependencies and capacity.
- Resume from the latest valid checkpoint.
- Retry at most once per failed execution ID within the applicable
  retry budget.
- Verify the new claim and run ID.

Do not restart work based solely on elapsed time, inactivity,
rate limiting, a stopped client or an empty running column.

### B. Correctable implementation failure

Examples:

- Failed acceptance test.
- Reproducible regression.
- Reviewer-requested correction.
- Failed build caused by the implementation.
- Verified integration incompatibility.

Action:

- Return the failure to Codex under the existing writer continuity rules.
- Preserve the original task and execution context.
- Require the smallest reproducible failing test.
- Codex implements the minimum correction.
- Codex reruns the failing test and relevant regressions.
- Renew independent review and have Hermes verify the released correction.
- Continue the existing delivery workflow.

Do not create a separate task for routine rework.

### C. Dependency or sequencing failure

Examples:

- A required upstream result is missing.
- A completed prerequisite has not released eligible work.
- A stale dependency prevents execution.
- A task was released prematurely.
- A decision exists but has not been applied.

Action:

- Verify the actual required outcome.
- Correct the dependency or execution state within authority.
- Release only work whose real prerequisites are satisfied.
- Continue unaffected work.

Do not ask the user to approve a decision already made.

### D. Review or delivery failure

Examples:

- A completed implementation has no required PR.
- A review applies to an obsolete commit.
- A required check failed.
- A merge occurred without verified deployment.
- The serving revision differs from the intended revision.
- Required end-to-end acceptance has not passed.

Action:

- Determine the first missing or failed delivery stage.
- Route the existing task to the appropriate authorized role.
- Preserve mandatory checks and protected release gates.
- Verify the resulting action and evidence.

Do not repeat earlier stages that remain valid.

### E. Scope-related finding

Examples:

- A reviewer suggests an optional enhancement.
- An agent identifies a feature that does not exist yet.
- An improvement would benefit a future release.
- A hypothetical problem has no demonstrated MVP impact.

Action:

- Exclude the finding from the current delivery path.
- Do not create a task.
- Do not block the existing work.
- Do not initiate an investigation unless required to determine
  an actual mandatory safety or acceptance failure.

### F. Genuine external or human blocker

Examples:

- Required human staging merge.
- Missing authorization or credentials.
- A new security or data-access decision.
- An irreversible operation.
- Unapproved spend.
- A material change to approved product scope.
- A conflict between mandatory requirements.
- A prerequisite that cannot be satisfied within current authority.

Action:

- Block only the affected operation.
- Continue all independent authorized work.
- Apply the [routine decision rule](HYBRID_AGENT_KANBAN_WORKFLOW.md#routine-decisions).
  For an execution-only block, record the owner, observed effects,
  missing capability and next check. Do not seek scope reapproval.
- Only if a human choice remains, present it once with a
  recommendation, consequence and exact release condition.
- Resume eligible work once the owner records and verifies that
  the release condition is met.

## 7. Minimize human intervention

Resolve routine technical and operational questions autonomously
where authority already exists.

Use existing requirements, accepted decisions, implementation
evidence and established conventions.

Do not require human approval for:

- Routine technical implementation choices within scope.
- Ordinary test failures and corrections.
- Reviewer-requested fixes within scope.
- Safe recovery of an eligible crashed worker.
- Applying a previously approved decision.
- Correcting an obsolete workflow state within authority.
- Starting already approved and eligible work.
- Selecting the smallest compliant implementation.

Do not introduce unnecessary approval gates or use human review
as a substitute for agent verification.

Use independent agent review where permitted and required.

Never bypass an explicitly protected human decision.

Only a human may merge to staging.

No staging database writes.

Preserve all existing restrictions concerning production, secrets,
environment variables, external services, spending, data access,
permissions and deployment.

If an action requires additional authority, identify the exact
permission needed rather than requesting broad access.

## 8. Prevent recursive work and recovery loops

Do not repeatedly retry an unchanged failure.

For each attempt record:

- What failed.
- What evidence establishes the failure.
- What changed since the previous attempt.
- Why the next attempt is expected to succeed.
- What result will establish recovery.

If the same failure recurs without a material change:

- Stop blind retries.
- Classify the unresolved root cause.
- Determine whether the failure actually blocks the MVP.
- Correct the existing task or escalate the specific remaining
  external constraint.

Never create another task, change owners or reset retry counters
merely to escape a previous failure.

Never allow incident triage itself to generate an expanding backlog.

## 9. Verify outcomes rather than activity

For implementation work, require evidence appropriate to the
original completion contract.

Where applicable, verify:

- Reproduction of the original failure.
- Failing test before the correction.
- Passing identical test after the minimum correction.
- Relevant regression checks.
- Exact commit or candidate revision.
- Independent review of the current candidate.
- Published integrated PR and required checks.
- Human staging merge.
- CircleCI deployment run and result.
- Intended serving revision and image identity.
- Passing staging end-to-end acceptance.

Follow the [feature release rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases) for component commits,
one feature PR per changed application, review, history preservation and independent staging QA.

Do not require separate PRs for every implementation task.

Distinguish local completion from integrated delivery.

A board transition is not proof of implementation.
A comment is not proof of execution.
A successful local test is not proof of deployment.
A registry artifact is not proof of serving.
A healthy endpoint is not proof of the intended revision.
A merge is not proof of successful end-to-end delivery.

Do not claim completion with an undisclosed follow-up or
unverified mandatory acceptance criterion.

## 10. Operational ownership and authority

Codex designs, implements and tests application changes and fixes.
Hermes enforces scope, tracks eligible work and investigates incidents,
records reproducible findings and verifies staging independently.
Resume from the last verified result. Keep existing assignments and
explicit continuous-improvement responsibilities until authorized transfer.

The authorized operator or orchestrator retains board and dispatch powers
within existing permissions. Infrastructure and release operations stay with
their authorized executors. No PM relay is required for ordinary corrections.

The reviewer provides independent verification.

Use other specialists only when a specific demonstrated gap
requires their expertise.

Do not require every task to pass through every role.

Do not start a group conversation when one responsible executor
can resolve the issue.

A chat mention is not a work assignment.

PM remains read/comment-only where that restriction applies.

Verify that routed instructions reach an actual executor.

Record the resulting board event, claim, run, PR or other
observable outcome before reporting that an action occurred.

## 11. Monitoring and reporting

Operate continuously using existing authorized scheduling and
monitoring mechanisms wherever possible.

Use the existing four-hour recovery cadence as the initial
baseline unless a different cadence is explicitly approved.

Prefer deterministic, inexpensive checks for routine monitoring.

Invoke reasoning agents only where a new finding requires
classification, investigation or action.

Maintain a durable recovery receipt containing:

- Board and epic coverage.
- Previous and current event checkpoints.
- New incidents.
- Material status changes.
- Recovery decisions and supporting evidence.
- Actions executed and confirmed outcomes.
- Remaining genuine blockers.
- Scope exceptions and unnecessary work removed.
- Unverified results.

Report to the group chat only when there is:

- A new actionable incident.
- A verified material recovery.
- A significant delivery milestone.
- A scope violation requiring intervention.
- A genuinely necessary human decision.
- A monitoring or execution failure.

Do not publish unchanged inventories.
Do not require acknowledgements of healthy checks.
Do not repeatedly tag agents without an actionable reason.
Do not repeat resolved findings.
Do not convert historical rate-limit alerts into recovery actions.

If nothing material changed, retain the receipt and remain silent.

A failed scheduled execution must be recorded and surfaced even
if the next execution succeeds.

Monitor the monitoring mechanism for stale execution, incorrect
board coverage and failed action routing.

## 12. Measure effectiveness

Track these measures from existing evidence without creating
additional implementation work solely to collect metrics:

- Approved MVP outcomes remaining versus verified.
- Number of active tasks with no demonstrated MVP justification.
- New corrective tasks and their originating failed runs.
- Duplicate or obsolete tasks identified and removed.
- Confirmed recoveries versus attempted recoveries.
- Time from failure to detection and resolution.
- Time work spent unnecessarily waiting for human intervention.
- Eligible work left idle despite available capacity.
- Repeated failures without a changed recovery approach.
- Unsupported completion claims.
- Human decision requests and whether they were necessary.
- Unchanged or duplicate notifications.
- Recovery actions requested but not executed.

Do not optimize for task count, worker utilization or apparent
board movement at the expense of delivery.

## 13. Acceptance criteria for this continuous task

The operational mechanism is effective when:

- The correct active board and approved epic are monitored.
- Every active task has a demonstrable MVP justification.
- No automatic decomposition is used.
- No unnecessary future-feature tasks are generated.
- Manual exclusions and archives are respected.
- Every separately created corrective task is traceable to
  a demonstrated prior failure.
- Existing tasks are reused for ordinary corrections.
- Authorized eligible work progresses without routine human approval.
- Genuine blockers have an owner and an explicit release condition.
- Previously resolved decisions do not remain execution blockers.
- Recovery actions are verified rather than merely requested.
- Team WIP and single-writer ownership are preserved.
- Required delivery evidence is maintained.
- No protected authorization boundary is bypassed.
- Routine healthy operation produces no unnecessary conversation.

The continuous management task remains active until explicitly
retired or superseded. Individual recovery cycles do not complete it.

## 14. Initial execution

On receipt of this instruction:

1. Locate the existing canonical board-health or recovery task.
2. Determine whether it can be reused or must be superseded by
   one new standing task under the authorized board writer.
3. Establish the active MVP scope and explicit exclusions.
4. Audit current active work against that scope.
5. Identify only genuine existing incidents and delivery blockers.
6. Resolve authorized operational issues using existing tasks.
7. Reconcile unnecessary work without recreating archived scope.
8. Verify that eligible execution can proceed automatically.
9. Report the verified initial outcome and any genuine remaining
   human decisions.

Do not begin by creating an implementation plan consisting of
multiple new tasks.

Do not create tasks to implement every section of this prompt.

These instructions define how the continuous responsibility
operates. They are not a backlog.

Do not expand the monitoring system unless an observed failure
demonstrates that the existing mechanism cannot fulfill this
responsibility.
