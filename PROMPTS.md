# BWA epic prompts

[Continuous-improvement cycle](prompts/continuous-improvement-cycle.md) — resume a measured correction and verify whether to retain, refine or revert it.

## Deliver or resume an epic

Use the applicable [repository agent](README.md#roster). A single approved delivery instruction per participating repository covers the ordinary work needed to deliver that repository's portion, including newly discovered stories. Use the same journey ID with separate epic titles `User Journey #X - Dashboard` and `User Journey #X - Backend`. Reserve `User Journey #X` for the [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story).

**Start**

> Own and deliver repository epic `<journey name> - <Dashboard or Backend>` from `<approved pinned scope or link>` through verified staging. Reconcile `<board/task ID if known>` using authorized Kanban lookups. Select relevant code, infrastructure, data and contract references at the actual revisions. Record existing behavior, remaining discovery and **Ready when** on the canonical card. Execute the next eligible activity without routine approval. `<Limits or exceptions, if any.>`

> Assume the capability may already exist, even for a new system. Search by purpose before planning. Inspect every candidate with more than 85% purpose overlap. Reuse verified behavior first; add only the missing behavior after documenting why configuration, composition and extension cannot meet the need.

**Resume**

> Resume `<board/task ID or repository epic>`. Retrieve current decisions, dependencies, holds, attempts and evidence beyond any clipped preview. Verify ownership, WIP and changed revisions. Recheck affected readiness only and continue the next eligible action from the verified checkpoint.

> Recover the reuse decision and prior verification attempts from Dev notes. Recheck changed assumptions and complete any missing reuse search before adding functionality or carrying forward a blocker.

**Include in both start and resume prompts**

> For Dashboard UI automation or Backend automation, testing, diagnostics and operations, search the entire `scripts/` tree in the assigned repository recursively by purpose at the target revision. Named scripts are examples, not a limit. Inspect relevant tools and their side effects before choosing what to run.

> Before creating tools, escalating or stopping, find existing scripts, test profiles, fixtures, runbooks and successful runs by purpose. Apply [reuse before blocking](roles/REPOSITORY_AGENT.md#reuse-before-blocking). If one method fails, try authorized alternatives and continue independent checks. Report what each method actually proved, not what the runner called it. Keep unmet requirements visible.

Follow [start or resume](HYBRID_AGENT_KANBAN_WORKFLOW.md#start-or-resume), [reuse before creation](roles/REPOSITORY_AGENT.md#reuse-before-creation) and [autonomous execution](HYBRID_AGENT_KANBAN_WORKFLOW.md#autonomous-execution). Do not request routine exports or reconstruct the entire project.

**Status only**

> Where is BWA epic `<repository epic ID or suffixed title>` for your repository? Show verified outcomes, open work, concrete cross-repository dependencies, release status and next action. Do not change anything.

For start and resume requests, describe the outcome, observable acceptance criteria and explicit constraints. Let the agent choose and adapt the implementation, including necessary work omitted from existing task descriptions. Keep product details in the linked scope.

Resolve routine questions, implement and verify directly; no second approval of plans, features or ordinary continuation. Report only meaningful exceptions using the repository epic and brief. Agents coordinating a cross-repository contract record both owners and compatible revisions on their respective epics and cross-link them. See [delivery](DELIVERY_MODEL.md#feature-commits-and-epic-releases).
