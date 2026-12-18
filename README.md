# BWA_Team

**Start with `datatradr-pm`, the BWA Epic Owner.** [Give PM the epic once](PROMPTS.md#deliver-or-resume-an-epic). PM creates and tracks the Kanban tasks, coordinates technical delivery and owns the release through verified staging. A new PM session resumes from the tracker, not from a chat transcript.

**Features go in commits. The whole epic goes in the staging PR.** Several feature commits can ship together. If the application spans repositories, link one release PR per changed repository under the same epic.

This is the delivery policy, not proof of activation. See the [fresh-session checks](DELIVERY_MODEL.md#workflow-acceptance-criteria) before relying on a runner.

**[Kanban ticket template and example](DELIVERY_MODEL.md#kanban-ticket-standard):** Lead with the deliverable and the evidence needed to close the card. Keep the rest to five short sentences and link the details.

## Roster and routing

Snapshot of installed profile defaults, verified 2026-12-11. “None” means the profile does not list a fallback. The table describes configuration, not which provider served a particular call.

| Role | Profile | Primary provider / model | Reasoning | Configured fallback |
|---|---|---|---|---|
| PM | `datatradr-pm` | `openai-codex` / `gpt-6.3-astra` | `xhigh` | `deepseek` / `deepseek-v4-pro` |
| Business Analyst | `datatradr-ba` | `openai-codex` / `gpt-6.3-astra` | `high` | None |
| Tech Lead | `datatradr-techlead` | `openai-codex` / `gpt-6.3-astra` | `ultra` | None |
| App Dev | `datatradr-appdev` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |
| Infra Dev | `datatradr-infradev` | `zai` / `glm-5.3` | `medium` | None |
| Reviewer | `datatradr-reviewer` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |
| General worker (not a seventh role) | `datatradr-deepseek` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |

## Orchestration

PM decides the order of work, assigns it and verifies every saved task and dependency. Within the approved scope, a plan, a routine retry or a review fix needs no new permission. Preserve explicit holds. Astra in `datatradr-techlead` leads technical delivery where authorized. Specialists fill specific gaps. The user stays with PM throughout.

Follow the [delivery model](DELIVERY_MODEL.md#how-a-journey-moves-through-the-team). Test unpublished changes locally. Require independent review of the exact integrated candidate. Authorized humans control protected merges and deployments. Verify the actual build on `staging` after rollout.

| Profile instructions | Responsibility |
| --- | --- |
| [PM](roles/datatradr-pm/AGENTS.md) | Own scope, task creation, dependencies, progress, recovery, the epic release and evidence of completion. |
| [Tech Lead](roles/datatradr-techlead/AGENTS.md) | Astra clarifies and delivers journeys, integrates feature commits and prepares the epic PR with test evidence and tradeoffs. |
| [Reviewer](roles/datatradr-reviewer/AGENTS.md) | Check the complete release independently and return findings to the writer. |
| [Business Analyst](roles/datatradr-ba/AGENTS.md) | Supply missing domain knowledge or examples when existing decisions are insufficient. |
| [App Dev](roles/datatradr-appdev/AGENTS.md) | Contribute a bounded change requiring a capability Astra lacks. |
| [Infra Dev](roles/datatradr-infradev/AGENTS.md) | Handle infrastructure and separately authorized rollout or rollback work. |

The general worker has no separate role or delegation authority. The [E01 pilot](DELIVERY_MODEL.md#epic-1-pilot) measures this workflow. Its [access checks](DELIVERY_MODEL.md#enable-or-revert) and the [dispatcher fixes](ORCHESTRATION_FIXES.md) are separate from adopting these instructions.

### Using profile instructions

The operator installs the matching role from the reviewed merge and verifies its effective permissions. [Hermes discovers project context by directory](https://hermesagent.com/docs/user-guide/features/context-files). The repository root does not select the PM instructions. The old flat role files link to the matching definitions. Consumers must follow those links. Never load all six roles as one persona or replace the target repository's own instructions.

Check each role in a fresh session before rollout. Confirm identity, revision and limits without touching live work. Then prove PM writes and recovery on a separate, non-dispatching board. Repository edits alone do not install profiles, grant access or change the dispatcher.

## Cost and spillover

In the routing snapshot above, the Tech Lead uses Astra on the OpenAI subscription. App Dev, Infra Dev and independent review use GLM on the Z.AI subscription first. Within plan limits, additional calls on either subscription do not add per-token charges. DeepSeek and OpenRouter are billed by usage: shifting work to GLM can reduce metered spend, but a routing change alone does not establish savings.

When GLM failures rise or capacity is tight, DeepSeek is the configured fallback **only where listed above**. OpenRouter is a manual overflow option, not a configured next hop. In particular, Infra Dev does not inherit App Dev’s fallback just because they share a primary.

The capacity report flags pressure when Z.AI-attributed limit/payment events exceed 5% of logged Z.AI calls, or reach 50 events in its 24-hour log window. This is a warning based on log events, not a measured task failure rate or a routing switch. To verify spillover, check which provider actually handled the affected request after the primary failed.
