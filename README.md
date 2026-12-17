# BWA_Team

**Astra is the BWA Journey Owner in the existing Tech Lead profile (`datatradr-techlead`).** [Assign one approved outcome](PROMPTS.md#deliver-or-resume-an-epic) directly to Astra. Ownership is a responsibility of this role, not a seventh role or a property of the model.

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

**Approve the outcome once.** Under the [delivery model](DELIVERY_MODEL.md#how-a-journey-moves-through-the-team), Astra clarifies requirements, makes reversible application changes, debugs, tests locally and in staging, and opens or updates the PR. Astra fixes review findings and reports evidence against the agreed criteria on the same card. No one needs to reapprove the plan, continuation or verified result.

Ask a specialist only for something Astra cannot supply. **Independent review of the exact change is mandatory.** Protected merge and deployment decisions stay with the authorized humans, including for staging. Testing a running build never authorizes deploying one.

| Profile instructions | Responsibility for a journey |
| --- | --- |
| [Tech Lead](roles/datatradr-techlead/AGENTS.md) | Astra owns delivery, technical decisions, specialist requests, PRs and verification. |
| [Reviewer](roles/datatradr-reviewer/AGENTS.md) | Independently check the exact candidate and return findings to Astra. |
| [PM](roles/datatradr-pm/AGENTS.md) | Maintain epic priorities and report verified progress from the card. Resolve priority conflicts without directing routine steps. |
| [Business Analyst](roles/datatradr-ba/AGENTS.md) | Supply missing domain knowledge or examples when existing decisions are insufficient. |
| [App Dev](roles/datatradr-appdev/AGENTS.md) | Contribute a bounded change requiring a capability Astra lacks. |
| [Infra Dev](roles/datatradr-infradev/AGENTS.md) | Handle infrastructure and separately authorized rollout or rollback work. |

The general worker has no separate role or delegation authority. The [E01 pilot](DELIVERY_MODEL.md#epic-1-pilot) measures this workflow. Its [access checks](DELIVERY_MODEL.md#enable-or-revert) and the [dispatcher fixes](ORCHESTRATION_FIXES.md) are separate from adopting these instructions.

### Using profile instructions

These are versioned templates. [Hermes discovers project context by directory](https://hermesagent.com/docs/user-guide/features/context-files). A profile name alone does not select a sibling directory. Pass the matching file contents or a readable, revision-pinned reference with the assignment. Keep the application checkout as the work target. Never load all six files as one persona or replace a target project's own instructions.

The old flat role paths now point to the matching file. A consumer that reads only the literal contents of a flat file must switch to the new path or load the destination explicitly. Before rollout, verify the actual loader in a fresh session for each profile. Confirm the profile ID, instruction revision, permitted actions and limits using a test card without board writes. If that fails, retain the prior working revision until corrected. Repository edits alone do not install profiles, enforce board permissions or change the dispatcher.

## Cost and spillover

In the routing snapshot above, the Tech Lead uses Astra on the OpenAI subscription. App Dev, Infra Dev and independent review use GLM on the Z.AI subscription first. Within plan limits, additional calls on either subscription do not add per-token charges. DeepSeek and OpenRouter are billed by usage: shifting work to GLM can reduce metered spend, but a routing change alone does not establish savings.

When GLM failures rise or capacity is tight, DeepSeek is the configured fallback **only where listed above**. OpenRouter is a manual overflow option, not a configured next hop. In particular, Infra Dev does not inherit App Dev’s fallback just because they share a primary.

The capacity report flags pressure when Z.AI-attributed limit/payment events exceed 5% of logged Z.AI calls, or reach 50 events in its 24-hour log window. This is a warning based on log events, not a measured task failure rate or a routing switch. To verify spillover, check which provider actually handled the affected request after the primary failed.
