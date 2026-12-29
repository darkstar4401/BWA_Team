# BWA_Team

**One autonomous agent per application repository.** Assign a separate epic to each participating repository agent using the [repository epic prompt](PROMPTS.md#deliver-or-resume-an-epic). Each owns its repository's contribution from scope discovery through verified staging, including work discovered during implementation. Repository agents replace the former PM, BA, Tech Lead, App Dev, Infra Dev and Reviewer profiles; they do not sit above or beside that role chain.

## Roster

| Agent | Profile | Repository |
|---|---|---|
| [Dashboard Agent](roles/datatradr-dashboard/AGENTS.md) | `datatradr-dashboard` | [BWA_Stock_Dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard) |
| [Newsletter Backend Agent](roles/datatradr-newsletter-backend/AGENTS.md) | `datatradr-newsletter-backend` | [Newsletter_Backend](https://github.com/darkstar4401/Newsletter_Backend) |

All profiles use [the same Repository Agent instructions](roles/REPOSITORY_AGENT.md). Add another profile only for an actually identified repository, with a distinct ownership boundary. Prefer Astra as the primary autonomous engineering model; installed provider, fallback and access settings must be checked separately rather than inferred from this policy.

## Delivery

[BOOT.md](BOOT.md) is the product entry point, not blanket approval of drafts. Use the approved pinned scope and applicable decisions. The creator selects relevant facts; each repository owner [retrieves and reconciles context](HYBRID_AGENT_KANBAN_WORKFLOW.md#start-or-resume), checks [Ready when](DELIVERY_MODEL.md#kanban-ticket-standard) and [executes autonomously](HYBRID_AGENT_KANBAN_WORKFLOW.md#autonomous-execution) on the canonical card. No automatic decomposition, routine approvals or separate status stream. Evaluate total effort and verified outcomes in the [existing pilot](DELIVERY_MODEL.md#measure-the-pilot).

Use `User Journey #X - Dashboard` and `User Journey #X - Backend` for the respective epics. Only the [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story) titled `User Journey #X` represents full delivery. A cross-repository dependency is a specific interface or result, not a transfer of ownership. The agents coordinate compatible contracts and releases directly; there is no central PM. [Features go in commits; the epic goes in integrated staging PRs](DELIVERY_MODEL.md#feature-commits-and-epic-releases), one per changed application repository. Required independent review is a verification capability, not a permanent role or a handover. Preserve explicit protected release decisions and evidence requirements.

See the [canonical Kanban workflow](HYBRID_AGENT_KANBAN_WORKFLOW.md), [delivery model](DELIVERY_MODEL.md), and [orchestration reliability findings](ORCHESTRATION_FIXES.md). The latter and legacy board-recovery/routing artifacts are retained for continuity; they do not define the active roster.

For the source-backed Dashboard/Backend data paths, database ownership and migration/recovery gates, see [Shared persistence and controlled database lifecycle](SHARED_PERSISTENCE_LIFECYCLE.md). It distinguishes current behavior from the target lifecycle; it does not install automation or authorize a release.

For the shared agent room, copy the [workshop purpose and shared facts](WORKSHOP.md). This reference links product scope, repository indexes and handoffs without introducing another approval chain or granting live-operation authority.

The [approved continuous MVP delivery, incident recovery and scope control instructions](CONTINUOUS_MVP_DELIVERY.md) define one ongoing responsibility, not a new backlog or an activated scheduler.

Use the [automation inventory](AUTOMATION_INVENTORY.md) to discover existing verification and monitoring candidates, their safety boundaries and dated runtime evidence. Recheck the target revision and execution receipts; an inventory entry is not proof that a tool is installed, safe to run or successfully scheduled.

## Using profile instructions

The checked-in definitions are the desired role policy, not proof of installed profiles. Each new profile must load the complete shared instructions and its own AGENTS.md, plus its target repository context. Do not load other repository profiles as one persona. The repository root alone selects no agent.

This PR only changes versioned BWA Team policy and profiles. The operator owns deployment, profile registration, existing board/scheduler routing and runtime migration separately. Existing work, evidence, holds and protected release decisions are not released by changing this repository. See the [activation checks](DELIVERY_MODEL.md#enable-or-revert) before treating the new roster as live.
