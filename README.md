# BWA_Team

The team has six roles, each with a Hermes profile. The [role prompts](roles/) define responsibilities independently of the model that handles a request.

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

1. **PM** tracks priorities, work in progress and decisions. PM does not manage technical tickets or implement changes.
2. **Business Analyst (BA)** uses high-level project knowledge to identify business needs and give observable acceptance examples, even if the desired outcome is infeasible.
3. **Tech Lead** assesses feasibility, explains options to the human and BA, writes the technical specification and sequences the work. Only the Tech Lead creates and assigns technical tasks, each with scope, dependencies and a verification plan. The Tech Lead owns the technical handoff, not implementation.
4. **App Dev and Infra Dev** accept technical assignments only from the Tech Lead and plan implementation details within scope. They can work on separate tasks in parallel, but their model calls share Z.AI capacity. Parallel assignments do not guarantee simultaneous calls or independent quotas.
5. **Reviewer** independently checks correctness, security, standards and proof of the fix before merge. No agent may approve on a human’s behalf.

Route technical, mixed or re-triaged tickets to the Tech Lead. If one reaches BA or PM, flag the misroute and return the ticket without acting on it or self-assigning.

Read the ticket history and comments first. If a human decision or approval is pending, surface the unanswered question and keep the ticket blocked, even after re-triage. Do not split it, create follow-up work or assign anyone. Never use an automatic or manual decomposer to bypass the Tech Lead or human approval.

For example, “When I replay a conversation, I see the messages in their original order” is a BA acceptance example. “Can the current API provide the full history in order?” goes to the Tech Lead for a capability check and options. If a human still needs to decide who may replay conversations, ask that question instead of creating tasks.

## Cost and spillover

Planning uses Astra on the OpenAI subscription. Implementation and review use GLM on the Z.AI subscription first. Within plan limits, additional calls on either subscription do not add per-token charges. DeepSeek and OpenRouter are billed by usage: shifting work to GLM can reduce metered spend, but a routing change alone does not establish savings.

When GLM failures rise or capacity is tight, DeepSeek is the configured fallback **only where listed above**. OpenRouter is a manual overflow option, not a configured next hop. In particular, Infra Dev does not inherit App Dev’s fallback just because they share a primary.

The capacity report flags pressure when Z.AI-attributed limit/payment events exceed 5% of logged Z.AI calls, or reach 50 events in its 24-hour log window. This is a warning based on log events, not a measured task failure rate or a routing switch. To verify spillover, check which provider actually handled the affected request after the primary failed.
