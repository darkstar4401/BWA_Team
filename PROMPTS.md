# BWA epic prompts

## Deliver or resume an epic

Assign one [BWA Project Owner](roles/datatradr-bwa/AGENTS.md), `datatradr-bwa`, to implement the approved outcome across Dashboard and Newsletter Backend. For a new journey use one epic titled `User Journey #X - BWA`. Reserve `User Journey #X` for the [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story) and its designated writer.

For work in flight, keep the existing records, including any `User Journey #X - Dashboard` and `User Journey #X - Backend` epics. Do not create a parallel project epic. The current owners retain their claims until an explicit operator transfer is confirmed under [writer continuity](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity). A prompt alone cannot change assignments or expand access.

**For both start and resume**

> Apply the [prerequisite check](HYBRID_AGENT_KANBAN_WORKFLOW.md#before-creating-dependent-work) before creating dependent work. Keep the outcome on the epic until each prerequisite is implemented and verified. Do not create a blocked placeholder. Inspect the actual outputs, link passing evidence and reassess what remains. Continue on the original card unless all separate correction conditions hold.

**Start**

> Own and implement `User Journey #X - BWA` from `<approved pinned scope or link>` through verified staging. Reconcile `<board/task ID if known>` through authorized Kanban lookups. Trace the actual user action across the affected applications. Check the source, infrastructure, data ownership and contracts at the relevant revisions. Record existing behavior, remaining discovery and **Ready when** on the canonical card. Implement and test the necessary changes in either or both repositories. Continue the next eligible activity without routine approval. `<Limits or exceptions, if any.>`

> Assume the capability may already exist, even for a new system. Search by purpose before planning. Inspect every candidate with more than 85% purpose overlap. Reuse verified behavior first; add only the missing behavior after documenting why configuration, composition and extension cannot meet the need.

**Resume**

> Resume `<board/task ID, project epic or existing journey records>`. Retrieve current decisions, dependencies, holds, attempts and evidence beyond any clipped preview. Check the active writer, WIP, affected worktrees, compatible revisions, open PRs and independent findings. Preserve held work and original checkpoints. Recheck affected readiness only and continue the next eligible action from the verified checkpoint.

> Recover the reuse decision and prior verification attempts from Dev notes. Recheck changed assumptions and complete any missing reuse search before adding functionality or carrying forward a blocker.

**Include in both start and resume prompts**

> For Dashboard UI automation or Backend automation, testing, diagnostics and operations, search the entire `scripts/` tree in each applicable checkout recursively by purpose at the target revision. Named scripts are examples, not a limit. Inspect relevant tools and their side effects before choosing what to run.

> Before creating tools, escalating or stopping, find existing scripts, test profiles, fixtures, runbooks and successful runs by purpose. Apply [reuse before blocking](roles/REPOSITORY_AGENT.md#reuse-before-blocking). If one method fails, try authorized alternatives and continue independent checks. Report what each method actually proved, not what the runner called it. Keep unmet requirements visible.

Follow [start or resume](HYBRID_AGENT_KANBAN_WORKFLOW.md#start-or-resume), [reuse before creation](roles/REPOSITORY_AGENT.md#reuse-before-creation) and [autonomous execution](HYBRID_AGENT_KANBAN_WORKFLOW.md#autonomous-execution). Do not request routine exports or reconstruct the entire project.

**Status only**

> Where is BWA epic `<journey ID or existing epic>`? Show verified user outcomes, affected revisions and PRs, open dependencies, review and serving status, and the next action. Separate local checks from observed staging results. Do not change anything.

For start and resume requests, describe the outcome, observable acceptance criteria and explicit constraints. Let the agent choose and adapt the implementation, including necessary work omitted from existing task descriptions. Keep product details in the linked scope.

The same owner diagnoses, implements, tests and fixes independent findings. Keep a single active writer for the change and use the existing records and brief. Preserve required independent review of the affected revision pair, one linked staging PR per changed application repository and human release decisions. Follow the [delivery rules](DELIVERY_MODEL.md#feature-commits-and-epic-releases). A routine continuation needs no repeat approval.

## Measure a continuous improvement cycle

Use the [measurement prompt](prompts/continuous-improvement-measurement.md) to establish a baseline, assess a proposed change or evaluate an observed result. Apply the [existing measurement rules](DELIVERY_MODEL.md#measure-the-pilot) where relevant.

> Measure how `[problem or change]` affects `[intended outcome]`. Start from `[cycle or evidence reference]` and use any agreed scope or time window. Return the Markdown report and JSON companion.
