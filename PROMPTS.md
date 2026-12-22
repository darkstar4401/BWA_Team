# BWA epic prompts

## Deliver or resume an epic

Use the applicable [repository agent](README.md#roster). A single approved delivery instruction per participating repository covers the ordinary work needed to deliver that repository's portion, including newly discovered stories. Use the same journey ID with separate epic titles `User Journey #X - Dashboard` and `User Journey #X - Backend`. Reserve `User Journey #X` for the [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story).

**Start**

> Own and deliver repository epic `<journey name> - <Dashboard or Backend>`, from `<approved pinned scope or link>` through verified staging. Reconcile existing repository epic `<ID if known>`. `<Limits or exceptions, if any.>`

**Resume**

> Resume BWA epic `<repository epic ID or suffixed title>` in your repository. Reconcile the existing work and continue the next eligible action.

**Status only**

> Where is BWA epic `<repository epic ID or suffixed title>` for your repository? Show verified outcomes, open work, concrete cross-repository dependencies, release status and next action. Do not change anything.

For start and resume requests, describe the outcome, observable acceptance criteria and explicit constraints. Let the agent choose and adapt the implementation, including necessary work omitted from existing task descriptions. Keep product details in the linked scope.

Resolve routine questions, implement and verify directly; no second approval of plans, features or ordinary continuation. Report only meaningful exceptions using the repository epic and brief. Agents coordinating a cross-repository contract record both owners and compatible revisions on their respective epics and cross-link them. See [delivery](DELIVERY_MODEL.md#feature-commits-and-epic-releases).
