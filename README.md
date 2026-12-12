# BWA_Team

The team has six roles, each with a Hermes profile. The [role prompts](roles/) define responsibilities independently of the model that handles a request.

## Roster and routing

Snapshot of installed profile defaults, verified 2026-12-11. “None” means the profile does not list a fallback. The table describes configuration, not which provider served a particular call.

| Role | Profile | Primary provider / model | Reasoning | Configured fallback |
|---|---|---|---|---|
| PM | `datatradr-pm` | `openai-codex` / `gpt-6.2-astra` | `xhigh` | `deepseek` / `deepseek-v4-pro` |
| Business Analyst | `datatradr-ba` | `openai-codex` / `gpt-6.2-astra` | `high` | None |
| Tech Lead | `datatradr-techlead` | `openai-codex` / `gpt-6.2-astra` | `ultra` | None |
| App Dev | `datatradr-appdev` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |
| Infra Dev | `datatradr-infradev` | `zai` / `glm-5.3` | `medium` | None |
| Reviewer | `datatradr-reviewer` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |
| General worker (not a seventh role) | `datatradr-deepseek` | `zai` / `glm-5.3` | `medium` | `deepseek` / `deepseek-v4-pro` |

## Orchestration

1. **PM** sets scope, owners, work-in-progress limits and the definition of done. PM does not implement.
2. **Business Analyst** writes the specification and testable acceptance criteria.
3. **Tech Lead** reviews the architecture and implementation plan.
4. **App Dev and Infra Dev** can work on separate tasks in parallel, but their model calls share Z.AI capacity. Parallel assignments do not guarantee simultaneous calls or independent quotas.
5. **Reviewer** checks correctness, security, standards and proof of the fix before merge.

## Cost and spillover

Planning uses Astra on the OpenAI subscription. Implementation and review use GLM on the Z.AI subscription first. Within plan limits, additional calls on either subscription do not add per-token charges. DeepSeek and OpenRouter are billed by usage: shifting work to GLM can reduce metered spend, but a routing change alone does not establish savings.

When GLM failures rise or capacity is tight, DeepSeek is the configured fallback **only where listed above**. OpenRouter is a manual overflow option, not a configured next hop. In particular, Infra Dev does not inherit App Dev’s fallback just because they share a primary.

The capacity report flags pressure when Z.AI-attributed limit/payment events exceed 5% of logged Z.AI calls, or reach 50 events in its 24-hour log window. This is a warning based on log events, not a measured task failure rate or a routing switch. To verify spillover, check which provider actually handled the affected request after the primary failed.
