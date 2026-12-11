# BWA_Team

Generic role definitions for the Hermes agent team. One Hermes profile per role; each `roles/*.md` is the canonical role prompt for that profile.

## Roster

| Role | Profile | Model | Provider | Tier |
|---|---|---|---|---|
| PM | `datatradr-pm` (existing) | GLM 5.3 | Z.AI | alignment |
| Business Analyst | `datatradr-ba` | GPT 6.2 Astra (high reasoning) | OpenAI Codex (subscription) | planning |
| Tech Lead | `datatradr-techlead` | GPT 6.2 Astra (ultra reasoning) | OpenAI Codex (subscription) | planning |
| App Dev | `datatradr-appdev` | DeepSeek V4 Pro | DeepSeek | implementing |
| Infra Dev | `datatradr-infradev` | GLM 5.3 Flash | Z.AI | implementing |
| Reviewer | `datatradr-reviewer` (existing) | DeepSeek V4 Pro | DeepSeek | gate |

## Model assignment rationale

- **Planning roles need model power and context size** (BA, Tech Lead): both run GPT 6.2 Astra on the OpenAI Codex subscription — BA at high reasoning, Tech Lead at ultra reasoning.
- **Implementing roles need less** (App Dev, Infra Dev): they are given specifics, so lighter proven models suffice (DeepSeek V4 Pro, GLM 5.3 Flash).
- **App Dev and Infra Dev can run simultaneously**, so they use different models and providers to avoid contention.

## Orchestration

1. **PM** aligns scope, holds WIP discipline and definition-of-done. No implementation.
2. **BA** produces specifications with testable acceptance criteria.
3. **Tech Lead** reviews plans and architecture; gates the technical approach.
4. **App Dev** and **Infra Dev** implement in parallel (plan mode → act mode), each on a different model.
5. **Reviewer** gates merges: bugs, security, standards, proof of fix.
