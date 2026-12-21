# BWA Kanban workflow for repository agents

This is the canonical BWA workflow for moving an approved outcome from intake to verified delivery. Each [repository agent](README.md#roster) owns its contribution throughout. Humans decide changes to product scope and protected actions. Routine investigation, fixes and retesting stay with the agent.

Use the [shared instructions](roles/REPOSITORY_AGENT.md) for authority and the [Kanban ticket standard](DELIVERY_MODEL.md#kanban-ticket-standard) for the seven fields, worked example and evidence by task type. Use the approved journey ID to link separate repository epics. Reserve the unsuffixed title for the scheduled completion story.

## Records for one journey

| Type | Example title | Responsibility |
| --- | --- | --- |
| Epic | `User Journey #X - Dashboard` | Dashboard Agent owns Dashboard tasks, PR and verified results. |
| Epic | `User Journey #X - Backend` | Newsletter Backend Agent owns Backend tasks, PR and verified results. |
| Story | `User Journey #X` | A future scheduled task consolidates the closed epics and records full journey completion. |

Create an epic only for a participating repository. Derive the expected repositories from approved scope, never from whichever cards happen to be closed. The scheduled task links each required epic as a prerequisite of the story. Repository work never waits for the story.

## Start or resume

1. Resolve the approved epic revision, repository, target and holds. Follow [index-first discovery](roles/REPOSITORY_AGENT.md#index-first-code-discovery) before investigating unfamiliar code.
2. Search all board states by journey ID, repository and behavior. Reconcile the repository epic, cards, active writers, runs, branches, commits, PRs and existing proof. Resume from the last verified checkpoint. A status request is read-only.
3. Create only missing work in your own epic. Keep new cards non-dispatching until the readback below confirms eligibility, including holds. Put **Deliverable** and **Done when** first. Link each prerequisite to its dependent and verify the saved IDs, owner, scope, holds and dependency direction. After an uncertain write, read back before retrying.

## Work on the same card

Use the approved outcome to decide what to change. If a card names one file or technique, follow the evidence to any other necessary changes in the owned repository. Record discoveries and results on the card as you go. Preserve explicit constraints and holds.

Apply [acceptance-driven TDD](DELIVERY_MODEL.md#acceptance-driven-tdd) on the feature card. RED and GREEN record evidence. Neither field requires a new test or separate task.

| Situation | Repository agent action |
| --- | --- |
| Behavior already passes | If there was no prior failure, mark RED as N/A. Link the passing check and revision under GREEN. Move to the next criterion. |
| Feature is missing or a defect is observed | Reuse the failing check or establish one minimal failing example. Start implementation immediately. |
| Required behavior fails a check | Fix the implementation and rerun that check. Refactor only for correctness, compatibility or maintainability. |
| Only optional test coverage is missing | Create no task. Defer speculative cases unless explicitly required or justified by material risk. |
| Required behavior passes after a fix | Run affected regressions and mandatory checks, verify the applicable journey and record the results. Stop adding tests, commit and advance the card. |
| Another repository is needed | Record both owners, the contract, compatible revisions and a joint test on your epic and link the counterpart epic. Each agent implements its side and continues independent work. |
| Access, scope or a protected action blocks progress | Record the exact decision or permission needed, affected work and next action. Preserve holds and continue eligible work. |
| Evidence is missing, stale or inaccessible | Keep the criterion open, record the gap and reverify with an existing check where possible. Treat a confirmed behavior failure as RED. |

## Close only the scope proven

The owning agent opens the linked output and sanitized evidence, checks the exact revision against each criterion and reads back the saved result. A tested feature commit can complete a feature card while its release remains open. A plan covers planning alone. A recurring report covers one cycle.

Follow the [integrated release rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases). Prepare one integrated staging PR per changed application repository. When required by the approved scope or repository, obtain affirmative independent review of the exact candidate and affected revision combination. After a change, repeat affected checks and renew required review. Contributors cannot approve their own work.

Record authorized merge and rollout separately. Each agent closes only its own epic after verifying its assigned criteria on the intended serving revision, required checks and reviews, and absence of applicable holds. Read back the result. Preserve joint requirements wherever they apply. An unrelated open item in another repository does not block local closure.

## Scheduled completion story

The future scheduled task is the sole writer of the unsuffixed story. Reuse one story per journey ID across all states and retries. Reconcile uncertain writes before retrying. This task combines evidence only. It cannot merge code, deploy, approve work or close repository epics.

Use the seven fields. In **Description**, summarize what each closed epic delivered, link its ID, merged PR and revision where applicable, and describe the combined user-visible result. In the evidence fields, include dated joint test results, serving revisions and links to sanitized proof. Record any missing evidence or unresolved dependency.

Close the story only after every expected epic is closed, all required reviews and checks are current, the full journey passes on the intended serving revisions and no applicable hold remains. Read back the saved status. If a required epic reopens or proof becomes invalid, reopen the same story and record the gap. A repeat run with unchanged evidence makes no duplicate or status change.

**Example.** If one repository has verified its changes while another still serves an older build, record the verified result and keep the story open until both epics close and the combined journey passes on the reviewed builds.

This policy defines the future task. Scheduling and activation remain separate operator work.
