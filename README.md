# BWA_Team

**One BWA Project Owner implements each approved journey end to end.** Give the [project epic prompt](PROMPTS.md#deliver-or-resume-an-epic) to `datatradr-bwa` once. That same agent follows the user action across both applications, writes the code, tests the result, fixes review findings and verifies the released behavior on staging.

## Roster

| Agent | Profile | Applications in scope |
|---|---|---|
| [BWA Project Owner](roles/datatradr-bwa/AGENTS.md) | `datatradr-bwa` | [BWA_Stock_Dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard) and [Newsletter_Backend](https://github.com/darkstar4401/Newsletter_Backend) |

The [shared operating instructions](roles/REPOSITORY_AGENT.md) and project profile apply together. Load each application's own instructions and required skills for affected work. Keep the two repositories and their release controls distinct. Prefer Astra for autonomous engineering. Check the installed model, provider, fallback, permissions and independent reviewer capabilities separately.

## Delivery

Before drafting a prompt, check the [existing prompts](PROMPTS.md) for the same purpose. For workflow changes, reuse [Verify workflow readiness](PROMPTS.md#verify-workflow-readiness) and supply the change, intended outcome and evidence in the assignment. Extend the shared prompt if a recurring need is missing.

Use [BOOT.md](BOOT.md) to locate the product intent. Only approved scope and decisions govern work. The owner [reconciles context](HYBRID_AGENT_KANBAN_WORKFLOW.md#start-or-resume), checks [Ready when](DELIVERY_MODEL.md#kanban-ticket-standard) and [executes autonomously](HYBRID_AGENT_KANBAN_WORKFLOW.md#autonomous-execution). Continue from the current evidence on one card. Keep discovery, fixes, verification and review corrections together without routine reapproval.

Use one `User Journey #X - BWA` epic for a new journey. Keep existing epics and holds. Use [project-wide succession](HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity) when the executing profile changes. Reserve `User Journey #X` for the [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story). Keep one writer per change, [one integrated staging PR per changed application](DELIVERY_MODEL.md#feature-commits-and-epic-releases), independent review of affected revisions and protected human release decisions. Measure [verified outcomes and delays](DELIVERY_MODEL.md#measure-the-pilot) using existing records.

See the [canonical Kanban workflow](HYBRID_AGENT_KANBAN_WORKFLOW.md), [delivery model](DELIVERY_MODEL.md), and [orchestration reliability findings](ORCHESTRATION_FIXES.md). The latter and legacy board-recovery/routing artifacts are retained for continuity; they do not define the active roster.

For the source-backed Dashboard/Backend data paths, database ownership and migration/recovery gates, see [Shared persistence and controlled database lifecycle](SHARED_PERSISTENCE_LIFECYCLE.md). It distinguishes current behavior from the target lifecycle; it does not install automation or authorize a release.

For the shared agent room, copy the [workshop purpose and shared facts](WORKSHOP.md). This reference links product scope, repository indexes and handoffs without introducing another approval chain or granting live-operation authority.

The [approved continuous MVP delivery, incident recovery and scope control instructions](CONTINUOUS_MVP_DELIVERY.md) define one ongoing responsibility, not a new backlog or an activated scheduler.

Use the [automation inventory](AUTOMATION_INVENTORY.md) to discover existing verification and monitoring candidates, their safety boundaries and dated runtime evidence. Recheck the target revision and execution receipts; an inventory entry is not proof that a tool is installed, safe to run or successfully scheduled.

## Resume continuous improvement

Give the [reporting cycle assignment](bootstrap/continuous-improvement.md) to the existing owner. Use [the read-only check](bootstrap/README.md#existing-bwa-reporting-cycle) on the Default host. The first-run installer does not implement or verify this cycle.

## Using profile instructions

[Bootstrap](bootstrap/README.md) provisions the project owner for new installations. Existing installations need a separately authorized transition. Check [activation and rollback](DELIVERY_MODEL.md#enable-or-revert) and [migration guidance](bootstrap/README.md#existing-installations-and-rollback) before changing live routes. Never dispatch a second writer for an existing assignment. A source merge alone does not install a profile, change access or reroute work.
