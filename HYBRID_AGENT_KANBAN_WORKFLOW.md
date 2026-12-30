# BWA Kanban workflow for repository agents

This is the canonical BWA workflow for moving an approved outcome from intake to verified delivery. Each [repository agent](README.md#roster) owns its contribution throughout. Humans decide changes to product scope and protected actions. Routine investigation, fixes and retesting stay with the agent.

Use the [shared instructions](roles/REPOSITORY_AGENT.md) for authority and the [Kanban ticket standard](DELIVERY_MODEL.md#kanban-ticket-standard) for the eight fields, worked example and evidence by task type. Use the approved journey ID to link separate repository epics. Reserve the unsuffixed title for the scheduled completion story.

## Records for one journey

| Type | Example title | Responsibility |
| --- | --- | --- |
| Epic | `User Journey #X - Dashboard` | Dashboard Agent owns Dashboard tasks, PR and verified results. |
| Epic | `User Journey #X - Backend` | Newsletter Backend Agent owns Backend tasks, PR and verified results. |
| Story | `User Journey #X` | A future scheduled task consolidates the closed epics and records full journey completion. |

Create an epic only for a participating repository. Derive the expected repositories from approved scope, never from whichever cards happen to be closed. The scheduled task links each required epic as a prerequisite of the story. Repository work never waits for the story.

## Start or resume

Use the authorized live board directly. Exports are dated fallback evidence, not proof of current authority or claims. Status and preview requests are read-only. For a new assignment capture the intent immediately; before releasing work, the creator selects the relevant facts below. On resume the repository owner verifies what changed.

1. **Retrieve.** Start with board and task ID (`kanban_show` where available), linked epic, approved scope and applicable decisions. Follow direct dependencies, counterpart records, prior attempts, open findings and referenced attachments. Read relevant attachment contents; a path is not its contents. Rendered bodies and recent history can be clipped. Retrieve the full record and referenced older decisions explicitly, including targeted searches by journey, repository and behavior across archived boards when indicated. Never assume silence means approval.
2. **Reconcile.** Check active claims and writers, working directory, applicable instructions, target, HEAD, WIP, worktrees, unpublished candidates, accessible remote branches and PRs. Keep intake, merged, candidate, tested pair and dated serving revisions separate. Preserve prior work. Resolve supersession by authority and scope, not timestamp alone; retain surviving restrictions. Replace superseded instructions in the current body with the applicable ruling and source pointer; preserve earlier briefs and proof in history or existing attachments, not competing current sections. After an approved scope change, classify affected criteria as retained, already proven, transferred to an existing record, or explicitly retired by that decision. Reconcile real dependency edges as well as prose without releasing surviving ownership, access or human release holds.
3. **Inspect.** Use [index-first discovery](roles/REPOSITORY_AGENT.md#index-first-code-discovery). Trace only the relevant journey from actor to result. Compare actual caller and handler at named revisions: method, identity, authorization, payload, errors and retry. Identify authoritative storage and any transition from the previous installation through deployment and recovery. Link the counterpart epic, owners, compatible pair or known conflict, and joint check. A source comparison is not runtime proof.
4. **Check readiness.** Record the established facts, references, any unmet prerequisite and next check under **Ready when** and **Dev notes**. Separate implementation dependencies from integration and live gates. A `done` or `archived` parent can satisfy scheduling without proving the result. Verify the required behavior; never revive archived work automatically. Keep intake non-dispatching until readback confirms IDs, owner, scope, holds, prerequisite direction and next eligible activity. Reconcile uncertain writes before retrying. Recheck affected assumptions after a merge, decision, failed check or changed dependency.

Before implementation planning, apply [reuse before creation](roles/REPOSITORY_AGENT.md#reuse-before-creation). Record the verified reuse path or the remaining gap in **Dev notes**. A failing journey may mean an existing function is not wired in, not that a new function is needed. On resume, reuse current findings and check only changed or missing evidence.

### Writer continuity

Your assigned profile defines which repository you own. You retain ownership through pauses, review and recovery. Check active claims and runs, then compare the worktree, HEAD and local changes with the last verified checkpoint. Resume your own work without renewed clearance or cross-session proof of exclusivity. A standing reservation protects the named writer until explicitly released.

Keep one active writer per change. Never launch a second writer, even under the same profile. Only an actual writer conflict, an unexplained checkpoint change or a proposed transfer justifies an ownership hold. Before transfer, verify that the current writer has stopped, the checkpoint is saved and the claim and any reservation have been explicitly released.

Publication-only restrictions, such as a hold on an overlapping PR, do not block authorized local edits or tests. Tool consent is separate from ownership, which grants no additional permissions. WIP limits, protected holds, independent review and approval requirements still apply.

### Routine decisions

When creating, updating or recovering a card, **take the recommended action** if it is reversible, in scope and already authorized. Make local fixes, run tests, obtain required independent review and retry only within existing limits. Record the owner, action, evidence, next step and any remaining hold on the card instead of asking the user to reconfirm.

Trace `needs_input` to the actual event, run and reason. Check later applicable decisions and current state before treating it as an open question. A comment may cite a decision; it neither changes status nor grants permission.

Before launch, check tool access for the actual executor, including a reviewer. Approval in a parent session alone is not enough. Honor existing scoped automatic approval for that executor and operation without adding an interactive prompt.

On a tool timeout, unsupported operation or denial, stop the affected operation. Reconcile what ran and any partial effects. Record the capability gap and next check, not a request to reapprove scope. Never change permissions, replay a denied call or bypass controls.

Resolve tradeoffs within your authority. Ask only for a human decision about changed scope, cost, access rights, security or data handling, a breaking or irreversible change, a protected action such as a staging merge, or a conflict between mandatory requirements that you cannot resolve under existing decisions and authority. Present only the necessary choice once, with a recommendation, consequence and exact release condition. Preserve stricter holds and review gates. Continue unaffected authorized work.

### When a verification method fails

Apply [reuse before blocking](roles/REPOSITORY_AGENT.md#reuse-before-blocking) on the same card. In **Ready when**, identify which checks can run and the prerequisites specific to each method. In **Dev notes**, link the existing runner or prior attempt, alternatives considered and any constraint that rules them out. Reuse current findings on resume.

Keep setup errors and skips separate from **RED** (an observed acceptance failure). Under **GREEN**, identify the method and actual assertions for each verified result. If an alternative proves only part of the outcome, credit only that part. Keep the required unverified mechanism open with its reason and next action. No new card or approval is needed to continue authorized independent checks.

## Autonomous execution

Continue on the selected card without waiting for routine human input. Do not turn phases into new tasks.

1. **Plan and isolate.** Record at most 250 words and three implementation steps: task, revision, current versus required behavior, gap, references, likely files, focused checks, unknowns and real blockers. Follow [writer continuity](#writer-continuity) and reuse an approved isolated worktree, existing configuration and dependencies. Preserve unrelated WIP. Stop at preview if requested.
2. **Reproduce and correct.** Apply the [same-card rules](#work-on-the-same-card). Check what existing assertions prove. When a changed requirement invalidates an old expectation, preserve the old result and run the corrected check against unchanged code. Verify the intended failure, not a setup error. Make the smallest correct change, rerun the check and investigate unexpected failures before changing assertions.
3. **Verify and maintain.** Run affected regressions and mandatory checks. Record exact commands, exits, pass/fail/skip counts, environment, revision or patch identity and limitations. Separate mock, isolated paired, browser, image and serving evidence. Update affected maintained references and memory bank with reusable facts; keep incident receipts on the card.
4. **Review and publish.** Inspect `git status`, diffs, stats and `git diff --check`; stage only intended files and inspect the staged diff. Follow repository review order. Check applicable authority, access, target tip and existing PR before publishing. Use normal hooks, no bypass or overwrite. Verify remote head, PR number, URL and base. Publication does not grant merge or deployment authority.
5. **Record and resume.** On the same card record start/end revisions, changed files, RED/GREEN, regressions, review, PR if published, limitations and next eligible action. Score each criterion PASS, FAIL, BLOCKED or NOT RUN; label older proof HISTORICAL. Read back saved results. Resume at the last verified checkpoint, not from scratch. State the next unmet criterion, exact candidate and counterpart revisions, reusable proof, responsible owner and next permitted action. Once source acceptance passes, advance through the existing review/publication/integration path rather than repeating implementation; refresh only evidence invalidated by a changed revision, environment or requirement, plus mandatory checks. Stop at the selected boundary. Before retrying a recurring block or review transition, inspect its actual reason and prior attempt: distinguish a reproduced defect, unavailable verification prerequisite, protected action, stale scope and scheduler failure. A transition count is not a diagnosis; do not reset claims or re-request unchanged approvals to improve status counts.

## Work on the same card

Use the approved outcome to decide what to change. If a card names one file or technique, follow the evidence to any other necessary changes in the owned repository. Record discoveries and results on the card as you go. Preserve explicit constraints and holds.

Apply [acceptance-driven TDD](DELIVERY_MODEL.md#acceptance-driven-tdd) on the feature card. RED and GREEN record evidence. Neither field requires a new test or separate task.

| Situation | Repository agent action |
| --- | --- |
| Behavior already passes | If there was no prior failure, mark RED as N/A. Link the passing check and revision under GREEN. Move to the next criterion. |
| Feature is missing or a defect is observed | Reuse the failing check or establish one minimal failing example. Start implementation when its entry conditions hold. |
| Required behavior fails a check | Fix the implementation and rerun that check. Refactor only for correctness, compatibility or maintainability. |
| Only optional test coverage is missing | Create no task. Defer speculative cases unless explicitly required or justified by material risk. |
| Required behavior passes after a fix | Run affected regressions and mandatory checks, verify the applicable journey and record the results. Stop adding tests, commit and advance the card. |
| Another repository is needed | Record both owners, the contract, compatible revisions and a joint test on your epic and link the counterpart epic. Each agent implements its side and continues independent work. |
| A prerequisite blocks progress | [Distinguish a capability gap from a human decision](#routine-decisions). Record what is blocked and what would release it. Continue eligible work. |
| Evidence is missing, stale or inaccessible | Keep the criterion open, record the gap and reverify with an existing check where possible. Treat a confirmed behavior failure as RED. |

## Close only the scope proven

The owning agent opens the linked output and sanitized evidence, checks the exact revision against each criterion and reads back the saved result. A tested feature commit can complete a feature card while its release remains open. A plan covers planning alone. A recurring report covers one cycle.

Follow the [integrated release rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases). Prepare one integrated staging PR per changed application repository. When required by the approved scope or repository, obtain affirmative independent review of the exact candidate and affected revision combination. After a change, repeat affected checks and renew required review. Contributors cannot approve their own work.

Record authorized merge and rollout separately. Each agent closes only its own epic after verifying its assigned criteria on the intended serving revision, required checks and reviews, and absence of applicable holds. Read back the result. Preserve joint requirements wherever they apply. An unrelated open item in another repository does not block local closure.

## Scheduled completion story

The future scheduled task is the sole writer of the unsuffixed story. Reuse one story per journey ID across all states and retries. Reconcile uncertain writes before retrying. This task combines evidence only. It cannot merge code, deploy, approve work or close repository epics.

Use the eight fields. **Ready when** identifies the expected repository epics and available joint proof for reconciliation. In **Description**, summarize what each closed epic delivered, link its ID, merged PR and revision where applicable, and describe the combined user-visible result. In the evidence fields, include dated joint test results, serving revisions and links to sanitized proof. Record any missing evidence or unresolved dependency.

Close the story only after every expected epic is closed, all required reviews and checks are current, the full journey passes on the intended serving revisions and no applicable hold remains. Read back the saved status. If a required epic reopens or proof becomes invalid, reopen the same story and record the gap. A repeat run with unchanged evidence makes no duplicate or status change.

**Example.** If one repository has verified its changes while another still serves an older build, record the verified result and keep the story open until both epics close and the combined journey passes on the reviewed builds.

This policy defines the future task. Scheduling and activation remain separate operator work.
