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

## Usage

```bash
./bootstrap/bootstrap.sh            # defaults: ~/workspace/BWA_Team, ~/.hermes
BWA_TEAM_DIR=/path/to/repo ./bootstrap/bootstrap.sh
```

The board snapshot mechanism documents the operator convention
`"refresh the shared Kanban"` (see `scripts/README.md` on the
`kanban/board-state` branch): it means run the snapshot script now.
