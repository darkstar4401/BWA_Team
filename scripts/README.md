# Kanban board snapshots

`kanban_snapshot.py` exports the Kanban board's task source (tasks, links,
comments — not the live SQLite DB, event history or attachment blobs) to this
`kanban/board-state` branch of BWA_Team and pushes it. It runs every 4 hours
via system crontab (`26 */4 * * *`), commits only when board content changed,
and aborts without committing if a credential-like pattern appears in the
export.

The source is explicitly pinned to the `bwa-rb01` board at
`/home/bwa/.hermes/kanban/boards/bwa-rb01/kanban.db`, opened read-only.
The manifest records that same path. The legacy root `kanban.db` is not
this board; changing boards requires updating `DB_PATH` deliberately.

## Operator convention

When the operator says **"refresh the shared Kanban"**, the intended action
is: run `scripts/kanban_snapshot.py` immediately (export → commit → push),
which updates this branch to the current board state. Do not treat the phrase
as a request for a new design, branch or review — it means update this
snapshot branch now.

Snapshots never touch `main` or any feature/PR branch, so they are never
folded into in-progress PRs or releases. Bringing snapshots into `main` would
be a deliberate review-and-merge decision, not an automatic side effect.
