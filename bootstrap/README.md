# BWA Team bootstrap

`bootstrap.sh` is the first-run initializer for a **blank client that already
has Hermes installed**. It is idempotent — safe to re-run at any time; every
step checks before it creates. What it instantiates:

| # | Component | Source |
|---|---|---|
| 1 | Repository-agent profiles `datatradr-dashboard` and `datatradr-newsletter-backend`, each with SOUL.md = shared `roles/REPOSITORY_AGENT.md` + its own `roles/<agent>/AGENTS.md`, pinned to the checked-out revision | `README.md` roster |
| 2 | The Kanban board plus gateway tuning: `auto_decompose=false`, `max_in_progress_per_profile=2`, `dispatch_interval_seconds=60` | operating standard |
| 3 | Continuous monitoring: the standing `BWA standing board-health and continuous-delivery tracker` card (blocked, non-dispatching, seven-field standard) and the hourly `bwa-board-health` watcher cron on the default profile | routine metrics monitoring |
| 4 | The 4-hourly Kanban board snapshot into this repo on `kanban/board-state` (worktree + system cron `26 */4 * * *`), commit-only-on-change, secret-scan-before-commit, never touching `main` or PR branches | shared-context tracking |

## What is deliberately not automated

- **Model/provider and credentials per profile** — run
  `hermes -p <profile> model` for each agent profile after bootstrap.
  Installed provider, fallback and access settings must be checked, not
  inferred from this repo (see README.md).
- **Epic intake** — continuous MVP delivery starts when the operator sends the
  [repository epic prompt](../PROMPTS.md#deliver-or-resume-an-epic) for a
  journey; approved product outcomes live in [BOOT.md](../BOOT.md).
- **Application repositories** — clone `BWA_Stock_Dashboard` and
  `Newsletter_Backend` (each agent's ownership boundary).
- **Protected release decisions** — merges, deployment and rollout stay with
  the operator (see [DELIVERY_MODEL.md](../DELIVERY_MODEL.md)).

## Skill availability and preload

The bootstrap installs shared and repository-specific identity prose; it **does not distribute custom skills or configure their preload**. The definitions require the existing skills below to be available in the executing profile. Availability, actual loading and following the guidance are separate checks. This documentation does not change installed profiles.

| Profile | Repository-specific skills |
| --- | --- |
| `datatradr-dashboard` | `bwa-frontend-operations`; `browser-automation` for browser work |
| `datatradr-newsletter-backend` | `fastapi-backend-operations`; `newsletter-backend-codemap-docs-gate` for public API, I/O-cost or provider/library changes |

Both profiles use the [shared operation-specific skill mapping](../roles/REPOSITORY_AGENT.md#skills-first-discovery). Keep `ctx-retrieval` optional as described in [WORKSHOP.md](../WORKSHOP.md#reference-status-and-portability). The active roster remains the two [repository agents](../README.md#roster), not the retired functional profiles.

Before a separately authorized installation, inventory the executing profile with `hermes --profile <profile> skills list`. Reuse the approved existing skill library, including each selected skill's references and scripts; do not author another workflow skill or broadly synchronize unrelated skills. Review name collisions and platform disablement rather than overwriting them. Preserve models, providers, credentials, tools, ownership and existing holds. A skill present in the coordinator's library is not proof it is available to a worker.

After availability is verified, `skill_view` loads relevant guidance on demand. For an explicit fresh-session preload, use the supported `-s` option, for example:

```bash
hermes --profile datatradr-dashboard -s bwa-frontend-operations chat
hermes --profile datatradr-newsletter-backend -s fastapi-backend-operations chat
```

An operator can separately configure persistent preload with [`skills.auto_load`](https://hermes-agent.nousresearch.com/docs/user-guide/configuration/#auto-loading-skills-every-session). This is a profile-scoped list of existing skill names, not an installer. A minimal Dashboard example is:

```yaml
skills:
  auto_load:
    - bwa-frontend-operations
```

For Backend, use `fastapi-backend-operations` as the operations entry point. Load the remaining mapped skills when their operation applies; merge any approved configuration change without replacing unrelated settings or existing preload entries.

Auto-load resolves once per session; edits require a fresh session. Missing or disabled skills warn and are skipped, and `--ignore-rules` suppresses auto-load. Delegated children may skip automatic context loading: pass required names explicitly. Inspect actual loaded/missing startup evidence or `skill_view` calls before broad discovery; a successful startup or an `OK` response is not loading or behavioral proof. See the [Hermes skills documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/) for discovery and precedence.

Do not run the complete bootstrap to test skill loading: its other stages change board, gateway and cron state. Verify later runtime application separately through an authorized fresh session with no live board or application action; source publication alone does not establish installation or compliance.

## Usage

```bash
./bootstrap/bootstrap.sh            # defaults: ~/workspace/BWA_Team, ~/.hermes
BWA_TEAM_DIR=/path/to/repo ./bootstrap/bootstrap.sh
```

The board snapshot mechanism documents the operator convention
`"refresh the shared Kanban"` (see `scripts/README.md` on the
`kanban/board-state` branch): it means run the snapshot script now.
