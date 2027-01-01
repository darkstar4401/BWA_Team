<a id="bwa-kanban-workflow-for-repository-agents"></a>

# BWA Kanban workflow for engineering and QA

Codex owns implementation across Dashboard and Backend. [Hermes](roles/datatradr-bwa/AGENTS.md) tracks the journey, reviews compliance, investigates private runtime failures and verifies staging independently. Humans decide scope changes and protected actions.

Follow the [shared instructions](roles/REPOSITORY_AGENT.md), the applicable instructions in each checkout and the [Kanban ticket standard](DELIVERY_MODEL.md#kanban-ticket-standard). Keep the eight fields on the existing card. A repository boundary alone never creates a second implementation assignment.

## Records for one journey

| Type | Example title | Responsibility |
| --- | --- | --- |
| Project epic | `User Journey #X - BWA` | Track the Codex writer and Hermes QA result together. Board assignment for QA never authorizes implementation. |
| Existing repository epics | `User Journey #X - Dashboard`, `User Journey #X - Backend` | Preserve existing records, claims and evidence. Do not create these for new journeys. |
| Completion story | `User Journey #X` | Reserved for the scheduled task to reconcile verified delivery. |

For a new journey, use one project epic even if only one repository needs changes. Derive required behavior, repositories and proof from approved scope. Apply the [prerequisite check](#before-creating-dependent-work) before writing any dependent card. Implementation never waits for the completion story.

For existing work, search every state by journey ID and behavior. Continue on the original records. Preserve IDs, links, valid proof, holds and checkpoints. Follow [writer continuity](#writer-continuity) for changes of executor. Never dispatch the same work to both a repository profile and the QA profile. Link joint proof across retained records; do not create a replacement epic.

## Before creating dependent work

**Keep dependent work on the epic until every prerequisite it relies on is implemented and verified.** Check before creating a dependent task manually or through automation, including on retries and recovery. A draft, backlog entry, blocked placeholder or dependency link still creates a task. Readiness for dispatch is a later check.

1. **Identify the dependency.** Could the actual result change whether the work is needed, its scope, implementation or acceptance criteria? Does the work require that result to proceed? If either answer is yes or uncertain, keep the intended outcome, prerequisite, required proof and next check in the epic’s **Ready when** and **Dev notes**. Work on the prerequisite and continue independent work within existing limits.
2. **Verify the result.** At each prerequisite checkpoint, inspect the delivered behavior or contract. Record the implementation revision or artifact, the check run, its observed result and a link to the evidence on the epic. Require current passing proof for each required output at the boundary the dependent work uses. A plan, mock of the missing output, merge, status change or elapsed time alone cannot satisfy this check. Missing, failed, stale or inaccessible proof keeps the work on the epic.
3. **Reassess before writing.** Compare the actual result with the approved outcome. Drop obsolete work, revise changed assumptions and continue any in-scope gap on the original card by default. Verification never automatically creates a child. Only if a separate correction still meets [every corrective-task condition](CONTINUOUS_MVP_DELIVERY.md#3-absolutely-no-automatic-decomposition), search all states and reconcile uncertain writes, then create only that correction using the [eight fields](DELIVERY_MODEL.md#kanban-ticket-standard). Link the epic and verified prerequisite evidence, record why separate work remains necessary and read back the saved record.

If a dependent card already exists, preserve its ID, evidence, claims and holds. Record the unresolved dependency on the epic and pause the affected work. Revalidate before dispatch or resumption, including when a prerequisite changes or reopens. Reuse the existing record if still needed. Do not duplicate, delete or automatically revive it.

**Example.** The epic calls for recovery after a lost portfolio creation response. Until the handler’s retry behavior is implemented and tested, keep the recovery outcome on the epic. If replay returns the original portfolio, test the caller against that behavior. If recovery already works, record the proof and create nothing.

## Start or resume

Use the authorized live board directly. Exports are dated fallback evidence, not proof of current authority or claims. Status and preview requests are read-only. For a new assignment capture the intent immediately; before releasing work, the creator selects the relevant facts below. On resume the continuing owner verifies what changed.

1. **Retrieve.** Start with board and task ID (`kanban_show` where available), linked epic, approved scope and applicable decisions. Follow direct dependencies, linked records in both repositories, prior attempts, open findings and referenced attachments. Read relevant attachment contents; a path is not its contents. Rendered bodies and recent history can be clipped. Retrieve the full record and referenced older decisions explicitly, including targeted searches by journey, repository and behavior across archived boards when indicated. Never assume silence means approval.
2. **Reconcile.** Check active claims and writers, working directory, applicable instructions, target, HEAD, WIP, worktrees, unpublished candidates, accessible remote branches and PRs. Keep intake, merged, candidate, tested pair and dated serving revisions separate. Preserve prior work. Resolve supersession by authority and scope, not timestamp alone; retain surviving restrictions. Replace superseded instructions in the current body with the applicable ruling and source pointer; preserve earlier briefs and proof in history or existing attachments, not competing current sections. After an approved scope change, classify affected criteria as retained, already proven, transferred to an existing record, or explicitly retired by that decision. Reconcile real dependency edges as well as prose without releasing surviving ownership, access or human release holds.
3. **Inspect.** Use [index-first discovery](roles/REPOSITORY_AGENT.md#index-first-code-discovery). Trace only the relevant journey from actor to result. Compare actual caller and handler at named revisions: method, identity, authorization, payload, errors and retry. Identify authoritative storage and any transition from the previous installation through deployment and recovery. Record the affected repositories, exact revision pair or known conflict, and joint check on the same card. A source comparison is not runtime proof.
4. **Check readiness.** Record the established facts, references, any unmet prerequisite and next check under **Ready when** and **Dev notes**. Separate implementation dependencies from integration and live gates. A `done` or `archived` parent can satisfy scheduling without proving the result. Verify the required behavior; never revive archived work automatically. Keep intake non-dispatching until readback confirms IDs, owner, scope, holds, prerequisite direction and next eligible activity. Reconcile uncertain writes before retrying. Recheck affected assumptions after a merge, decision, failed check or changed dependency.

Before implementation planning, apply [reuse before creation](roles/REPOSITORY_AGENT.md#reuse-before-creation). Record the verified reuse path or the remaining gap in **Dev notes**. A failing journey may mean an existing function is not wired in, not that a new function is needed. On resume, reuse current findings and check only changed or missing evidence.

### Writer continuity

**Ownership belongs to the project.** A profile executes work; its name is not a permanent lock. When instructions or models change under the same executor, check current claims, runs and checkpoints and resume without a new handover. When the executor changes, one explicit operator authorization for the project transition covers both repositories and all in-scope open application cards. No per-ticket sign-off is required. Creating a profile or merging policy is not activation.

Keep one active writer per change, including interactive sessions. For an authorized transition:

1. Pause affected launches and retries. Confirm successor readiness, rights in each checkout and rollback arrangements. Check claims, workers, interactive sessions and pending writes. Verify prior writers have stopped. An empty queue, expired lease or silence is not proof. Save and verify each worktree, HEAD, staged, unstaged and untracked work, unpublished branches, PRs and pending reviews. Pause only affected changes on conflict, uncertainty or unexplained drift.
2. The operator clears stopped claims through supported controls and records which obsolete profile reservations the transition supersedes on the original cards. No reply from a retired profile is required. Preserve explicit human restrictions, independent holds, dependencies, evidence and WIP limits. Reconcile current card instructions, assignments, workspaces and dispatch/recovery routes together while launches remain paused. Keep history; do not reactivate archived or held work.
3. Read back every affected assignment, route, checkpoint and hold. Verify the previous route cannot launch and a fresh session resolves the correct executor for each role. Resume eligible work once. On partial failure, keep affected launches paused and reconcile or restore the saved routing and assignments before resuming. Repeating a verified transition does not start another writer.

Publication-only restrictions, such as a hold on an overlapping PR, do not block authorized local edits or tests. Tool consent is separate from ownership, which grants no additional permissions. WIP limits, protected holds, independent review and approval requirements still apply.

### Routine decisions

When creating, updating or recovering a card, **take the recommended action** if it is reversible, in scope and already authorized. Codex makes local fixes and runs tests. Hermes reviews and verifies. Retry only within existing limits. Record the owner, action, evidence, next step and any remaining hold on the card instead of asking the user to reconfirm.

Trace `needs_input` to the actual event, run and reason. Check later applicable decisions and current state before treating it as an open question. A comment may cite a decision; it neither changes status nor grants permission.

Before launch, check tool access for the actual executor, including a reviewer. Approval in a parent session alone is not enough. Honor existing scoped automatic approval for that executor and operation without adding an interactive prompt.

On a tool timeout, unsupported operation or denial, stop the affected operation. Reconcile what ran and any partial effects. Record the capability gap and next check, not a request to reapprove scope. Never change permissions, replay a denied call or bypass controls.

Resolve tradeoffs within your authority. Ask only for a human decision about changed scope, cost, access rights, security or data handling, a breaking or irreversible change, a protected action such as a staging merge, or a conflict between mandatory requirements that you cannot resolve under existing decisions and authority. Present only the necessary choice once, with a recommendation, consequence and exact release condition. Preserve stricter holds and review gates. Continue unaffected authorized work.

### When a verification method fails

Apply [reuse before blocking](roles/REPOSITORY_AGENT.md#reuse-before-blocking) on the same card. In **Ready when**, identify which checks can run and the prerequisites specific to each method. In **Dev notes**, link the existing runner or prior attempt, alternatives considered and any constraint that rules them out. Reuse current findings on resume.

Keep setup errors and skips separate from **RED** (an observed acceptance failure). Under **GREEN**, identify the method and actual assertions for each verified result. If an alternative proves only part of the outcome, credit only that part. Keep the required unverified mechanism open with its reason and next action. No new card or approval is needed to continue authorized independent checks.

## Autonomous execution

Continue the next authorized action on the selected card. Codex follows steps 1–5 for engineering. Hermes can investigate and review concurrently, then records independent results using step 5. Keep one implementation writer across application boundaries. Do not turn phases into tasks.

In **Dev notes**, link the feature PR, component SHAs, acceptance criteria, review, merge and rollout. Hermes records PASS, FAIL, BLOCKED or NOT RUN per criterion with time, environment, serving revisions, reproduction steps, expected and actual results and sanitized evidence. Distinguish setup failures from defects. Identify the affected component when known and direct fixes to Codex. Preserve prior failures, link the correction and independently retest on updated staging. If board access is read-only, return the proposed update to the authorized board writer.

1. **Plan and isolate.** Record at most 250 words and three implementation steps: task, revision, current versus required behavior, gap, references, likely files, focused checks, unknowns and real blockers. Follow [writer continuity](#writer-continuity) and reuse approved isolated worktrees, existing configuration and dependencies for each affected repository. Preserve unrelated WIP. Stop at preview if requested.
2. **Reproduce and correct.** Apply the [same-card rules](#work-on-the-same-card). Check what existing assertions prove. When a changed requirement invalidates an old expectation, preserve the old result and run the corrected check against unchanged code. Verify the intended failure, not a setup error. Make the smallest correct change, rerun the check and investigate unexpected failures before changing assertions.
3. **Verify and maintain.** Run affected regressions and mandatory checks. Record exact commands, exits, pass/fail/skip counts, environment, revision or patch identity and limitations. Separate mock, isolated paired, browser, image and serving evidence. Update affected maintained references and memory bank with reusable facts; keep incident receipts on the card.
4. **Review and publish.** Inspect `git status`, diffs, stats and `git diff --check`; stage only intended files and inspect the staged diff. Follow each repository’s review order. Check applicable authority, access, target tip and existing PR before publishing. Use normal hooks, no bypass or overwrite. Verify remote head, PR number, URL and base. Publication does not grant merge or deployment authority.
5. **Record and resume.** On the same card record start/end revisions, changed files, RED/GREEN, regressions, review, PR if published, limitations and next eligible action. Score each criterion PASS, FAIL, BLOCKED or NOT RUN; label older proof HISTORICAL. Read back saved results. Resume at the last verified checkpoint, not from scratch. State the next unmet criterion, exact candidate and counterpart revisions, reusable proof, responsible owner and next permitted action. Once source acceptance passes, advance through the existing review/publication/integration path rather than repeating implementation; refresh only evidence invalidated by a changed revision, environment or requirement, plus mandatory checks. Stop at the selected boundary. Before retrying a recurring block or review transition, inspect its actual reason and prior attempt: distinguish a reproduced defect, unavailable verification prerequisite, protected action, stale scope and scheduler failure. A transition count is not a diagnosis; do not reset claims or re-request unchanged approvals to improve status counts.

### Keep the correction moving

When a candidate is ready for review, use the existing authorized review path in the same run when available. Identify the candidate, the independent reviewer and the continuing writer. Route findings directly to that writer. Resume the next eligible correction without adding a PM relay, a new assignment or a fresh discovery phase. If the run must end, record the exact pending event, revision pair, next permitted action and responsible owner for recovery. A message or successful dispatch alone does not prove pickup.

Separate a missing output from a shared-writer queue. Record the behavior or artifact needed for the next check. Keep explicit ordering, holds and real dependencies in force. A blocked staging check need not stop permitted local work. Neither a completed parent nor a cleared queue proves the product behavior or releases a protected action.

## Work on the same card

Codex uses the approved outcome to decide what to change. If a card names one file or technique, follow the evidence to any other necessary changes in either approved BWA application repository. Record discoveries and results on the card as you go. Preserve explicit constraints and holds.

Apply [acceptance-driven TDD](DELIVERY_MODEL.md#acceptance-driven-tdd) on the feature card. RED and GREEN record evidence. Neither field requires a new test or separate task.

| Situation | Codex engineering action |
| --- | --- |
| Behavior already passes | If there was no prior failure, mark RED as N/A. Link the passing check and revision under GREEN. Move to the next criterion. |
| Feature is missing or a defect is observed | Reuse the failing check or establish one minimal failing example. Start implementation when its entry conditions hold. |
| Required behavior fails a check | Fix the implementation and rerun that check. Refactor only for correctness, compatibility or maintainability. |
| Only optional test coverage is missing | Create no task. Defer speculative cases unless explicitly required or justified by material risk. |
| Required behavior passes after a fix | Run affected regressions and mandatory checks, verify the applicable journey and record the results. Stop adding tests, commit and advance the card. |
| Both BWA applications are involved | Trace the caller and handler, record the contract and compatible revisions, fix the affected sides and run a joint check on the same card. Continue independent work if one check is blocked. |
| A prerequisite blocks progress | [Distinguish a capability gap from a human decision](#routine-decisions). Record what is blocked and what would release it. Continue eligible work. |
| Evidence is missing, stale or inaccessible | Keep the criterion open, record the gap and reverify with an existing check where possible. Treat a confirmed behavior failure as RED. |

## Close only the scope proven

The owning agent opens the linked output and sanitized evidence, checks the exact revision against each criterion and reads back the saved result. A tested component commit can complete explicitly implementation-only work while its release remains open. A plan covers planning alone. A recurring report covers one cycle.

Follow the [feature release rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases). Require review of each commit and the whole feature. Keep the release open until Hermes verifies the deployed staging journey independently, including joint proof where applicable.

Staging merges require a human decision. Record authorized merge and rollout separately. Close the project epic only when all assigned criteria pass on the intended serving revisions, required checks and reviews are current and applicable holds are clear. For retained repository epics, close only the scope proven on each, including its joint requirements. Unrelated work does not block closure. Read back the result.

## Scheduled completion story

The future scheduled task is the sole writer of the unsuffixed story. Reuse one story per journey ID across all states and retries. Before first creation, apply the [prerequisite check](#before-creating-dependent-work) to the required implementation outputs. While proof is incomplete, record gaps on the applicable epics. Reconcile uncertain writes before retrying. This task combines evidence only. It cannot merge code, deploy, approve work or close implementation epics.

Use the eight fields. Under **Ready when**, identify the project epic or required retained epics and the joint proof needed for reconciliation. Under **Description**, link each applicable epic, merged PR and revision and describe the combined user-visible result. Include dated journey tests, serving revisions and sanitized evidence. Record missing proof or unresolved dependencies.

Before closure, confirm that every required implementation record for the journey is closed, whether one project epic or the retained repository epics. Close the story only when all required reviews and checks are current, the full journey passes on the intended serving revisions and no applicable hold remains. Read back the saved status. If a required epic reopens or proof becomes invalid, reopen the same story and record the gap. A repeat run with unchanged evidence makes no duplicate or status change.

**Example.** Dashboard and Backend pass a joint local test. Staging still serves an older Backend build. Retain the local result on the epic. Defer story creation or keep an existing story open until the reviewed pair passes on staging and the required epic records close.

This policy defines the future task. Scheduling and activation remain separate operator work.
