# BWA_Team

The team has six roles, each with a Hermes profile. The [profile instructions](#orchestration) define responsibilities independently of the model that handles a request.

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

For the [Epic 1 pilot](DELIVERY_MODEL.md#epic-1-pilot), **Astra is the primary autonomous engineer** in the Tech Lead profile. One approved journey stays with that engineer through application work, testing, browser proof and PR. Specialists join for specific needs. The Reviewer remains independent and the PM accepts the user outcome.

This is a proposed operating model. The roster above records defaults. Enabling the pilot requires scoped live permissions. [Orchestration fixes](ORCHESTRATION_FIXES.md) cover separate dispatcher and worker failures.

Start a planned epic with the [PM handover](PROMPTS.md#deliver-or-resume-an-epic). Each assignment carries the profile name, BWA_Team revision and the matching instructions below. Use the target application's own repository guidance as well.

| Profile instructions | Owns | Hands off |
| --- | --- | --- |
| [PM](roles/datatradr-pm/AGENTS.md) | Business epic, priorities, WIP and acceptance | Approved examples to Tech Lead, ambiguity to BA, decisions to owner |
| [Business Analyst](roles/datatradr-ba/AGENTS.md) | Unclear or changed requirements and observable examples | Business readiness to Tech Lead, demonstrated results to PM |
| [Tech Lead](roles/datatradr-techlead/AGENTS.md) | Pilot implementation and all technical assignments | Independent work to specialists, candidate to Reviewer, proof to PM |
| [App Dev](roles/datatradr-appdev/AGENTS.md) | Delegated application work, contracts and browser verification | Change and regression evidence to Tech Lead |
| [Infra Dev](roles/datatradr-infradev/AGENTS.md) | Infrastructure, deployment verification and rollback | Evidence after each change to Tech Lead |
| [Reviewer](roles/datatradr-reviewer/AGENTS.md) | Independent review of the specific claim and revision | Verdict and reproducible findings to Tech Lead |

Outside an enabled pilot, the Tech Lead delegates implementation to App Dev or Infra Dev. These specialists can work in parallel on independent tasks. Their calls share Z.AI capacity. The general worker has no separate role or delegation authority.

### Using profile instructions

These are versioned templates. [Hermes discovers project context by directory](https://hermesagent.com/docs/user-guide/features/context-files). A profile name alone does not select a sibling directory. Pass the matching file contents or a readable, revision-pinned reference with the assignment. Keep the application checkout as the work target. Never load all six files as one persona or replace a target project's own instructions.

The old flat role paths now point to the matching file. A consumer that reads only the literal contents of a flat file must switch to the new path or load the destination explicitly. Before rollout, verify the actual loader in a fresh session for each profile. Confirm the profile ID, instruction revision, permitted actions and next handoff using a test card without board writes. If that fails, retain the prior working revision until corrected. Repository edits alone do not install profiles, enforce board permissions or change the dispatcher.

## Cost and spillover

Planning and enabled Tech Lead implementation use Astra on the OpenAI subscription. Delegated App Dev, Infra Dev and independent review use GLM on the Z.AI subscription first. Within plan limits, additional calls on either subscription do not add per-token charges. DeepSeek and OpenRouter are billed by usage: shifting work to GLM can reduce metered spend, but a routing change alone does not establish savings.

When GLM failures rise or capacity is tight, DeepSeek is the configured fallback **only where listed above**. OpenRouter is a manual overflow option, not a configured next hop. In particular, Infra Dev does not inherit App Dev’s fallback just because they share a primary.

The capacity report flags pressure when Z.AI-attributed limit/payment events exceed 5% of logged Z.AI calls, or reach 50 events in its 24-hour log window. This is a warning based on log events, not a measured task failure rate or a routing switch. To verify spillover, check which provider actually handled the affected request after the primary failed.
