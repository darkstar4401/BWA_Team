# BWA Kanban workflow for repository agents

This is the canonical BWA workflow for moving an approved outcome from intake to verified delivery. Each [repository agent](README.md#roster) owns its contribution throughout. Humans decide changes to product scope and protected actions. Routine investigation, fixes and retesting stay with the agent.

Use the [shared instructions](roles/REPOSITORY_AGENT.md) for authority and the [Kanban ticket standard](DELIVERY_MODEL.md#kanban-ticket-standard) for the seven fields, worked example and evidence by task type. Keep one shared epic tracker. The steps below describe work on existing records and require no new board columns or approval stages.

## Start or resume

1. Resolve the approved epic revision, repository, target and holds. Follow [index-first discovery](roles/REPOSITORY_AGENT.md#index-first-code-discovery) before investigating unfamiliar code.
2. Search all board states by epic key and behavior. Reconcile the tracker, cards, active writers, runs, branches, commits, PRs and existing proof. Resume from the last verified checkpoint. A status request is read-only.
3. Create only missing work. Put **Deliverable** and **Done when** first. Link each prerequisite to its dependent and verify the saved IDs, owner, scope, holds and dependency direction. After an uncertain write, read back before retrying.

## Work on the same card

| Situation | Repository agent action |
| --- | --- |
| Behavior already passes | Record the baseline, revision and repeatable check. Verify the remaining criteria before closing. |
| A check fails | Capture the failing case, make the smallest compatible fix and rerun focused and affected regression tests. Record commands, results and remaining gaps. |
| Another repository is needed | Record both owners, the contract, compatible revisions and a joint test on the tracker. Each agent implements its side and continues independent work. |
| Access, scope or a protected action blocks progress | Record the exact decision or permission needed, affected work and next action. Preserve holds and continue eligible work. |
| Evidence is missing, stale or inaccessible | Keep the affected item open. Record the gap, owner and next action, then replace or reverify the proof. |

## Close only the scope proven

The owning agent opens the linked output and sanitized evidence, checks the exact revision against each criterion and reads back the saved result. A tested feature commit can complete a feature card while its release remains open. A plan covers planning alone. A recurring report covers one cycle.

Follow the [integrated release rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases). Prepare one integrated staging PR per changed application repository. For E01 and wherever required, obtain affirmative independent review of the exact candidate and affected revision combination. After a change, repeat affected checks and renew required review. Contributors cannot approve their own work.

Record authorized merge and rollout separately. Verify the actual serving revisions and dated end-to-end results on the intended staging build. Once all required outcomes, dependencies, reviews and checks pass and no applicable hold remains, any participating repository owner may close the shared epic once and confirm the saved state.

**Example.** If Dashboard passes locally but staging still serves an older Backend revision, retain the local proof. Keep the joint criterion and epic open, record the observed and expected revisions, and rerun the journey after the authorized rollout.
