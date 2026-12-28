# Delivery workshop

Copy the purpose and shared-facts paragraph into the room containing Hermes
Default, Datatradr Newsletter Backend and Datatradr Stock Dashboard. These are
shared orientation, not new product scope, runtime configuration or release
permission. Each repository agent remains accountable for its own contribution.

## Purpose

Coordinate Hermes Default, Datatradr Newsletter Backend and Datatradr Stock Dashboard to implement and verify the agreed features and end-to-end Dashboard–Backend integration, resolve genuine blockers, and clear the Kanban backlog through evidence-backed completion or justified retirement of obsolete work—not status changes alone.

## Shared facts

This room uses the existing `bwa-rb01` Kanban board: Hermes Default helps reconcile shared records, dependencies and release evidence without becoming a required PM or approval handoff; `datatradr-newsletter-backend` owns application changes in `Newsletter_Backend`, and `datatradr-dashboard` owns application changes in `BWA_Stock_Dashboard`, with one writer per scope and isolated worktrees. Start from BWA_Team's [BOOT.md](BOOT.md) product epics, the approved pinned requirements revision and canonical task acceptance criteria—not an assumption that every draft requirement is approved—then follow the [shared repository-agent instructions](roles/REPOSITORY_AGENT.md), [Kanban workflow](HYBRID_AGENT_KANBAN_WORKFLOW.md) and [delivery model](DELIVERY_MODEL.md). Use repository-relative references regardless of hosting: in each application repo read `AGENTS.md`, `README.md` and `memory-bank/systemArchitecture.md` first, `memory-bank/activeContext.md` for current handoffs/blockers and `memory-bank/progress.md` for historical evidence; in Backend use `CODEMAP.md` for public symbols, I/O costs and provider/library references, `routes/README.md` and `routes/*.md` for API contracts, and `memory-bank/productContext.md` for product intent; in Dashboard use the README module/route maps and `app/*/ROUTE_REFERENCE.md` for route/template contracts, `docs/CROSS_REPO_USER_FLOWS.md` as cross-repository navigation subject to source verification, and `docs/DEPLOYMENT_AND_DB.md` when operational details matter. Where installed, use the `ctx-retrieval` skill and existing symbol/relationship indexes, including Graphify artifacts, after checking revision freshness; otherwise use targeted source reads, not a new indexing project. Treat implementation snapshots as navigation, not target-state specifications or deployed proof; flag contradictions and resolve against approved requirements and actual source, asking only about unresolved product decisions. Reuse canonical cards and existing configuration, verify current branches and serving revisions, and retain the recovery sequence Backend rollout → real Dashboard/API contract → portfolio persistence, imports and restore, while continuing independent authorized work. Use [shared persistence and lifecycle guidance](SHARED_PERSISTENCE_LIFECYCLE.md) for ownership and migration/recovery boundaries, not as permission to perform live operations. Record reproducible evidence and the next owner/action, retire only demonstrably obsolete work, preserve required independent review and human final review/merge and explicit approvals for exceptional live maintenance outside decision #381, and distinguish feature commits, deployment and full journey acceptance.

## Continuous delivery and recovery

Use the [approved Mission and §§1–14](CONTINUOUS_MVP_DELIVERY.md) from [PR #16](https://github.com/darkstar4401/BWA_Team/pull/16#issuecomment-8158319224) for the continuous responsibility. Publication does not activate it. Reconcile incidents on existing cards; do not turn sections into tasks. Retrieve decisions and supporting evidence before dependent work, state **Ready when** for the next activity, and preserve one implementation owner per repository. Decision #381 covers routine reviewed migrations through normal merge and deployment, not exceptional live maintenance.

## Reference status and portability

- [BOOT.md](BOOT.md) is the Team README's product-outcome entry point. Its E01
  heading says **In refinement**; neither this workshop nor a moving branch tip
  approves every item. Record the approved revision and scope on the existing epic.
- The application navigation paths above were checked at Backend
  [`0c24c499aa6708cd972348ff9941cc0cb30844ce`](https://github.com/darkstar4401/Newsletter_Backend/tree/0c24c499aa6708cd972348ff9941cc0cb30844ce)
  and Dashboard
  [`65d0b7c176704d183dc53e91185472f04caed6c5`](https://github.com/darkstar4401/BWA_Stock_Dashboard/tree/65d0b7c176704d183dc53e91185472f04caed6c5).
  Those are source-navigation checkpoints, not serving-version claims. Backend
  has a tracked root `CODEMAP.md`; Dashboard's checked tree uses the listed route
  references and has no tracked root `CODEMAP.md`.
- Dashboard's `docs/PORTFOLIO_CDN_INTERACTIVE_UPDATES_SPEC.md` explicitly calls
  itself an implementation snapshot, **not a target-state spec**. Its descriptions
  and `docs/CROSS_REPO_USER_FLOWS.md` are not substitutes for current source and
  approved acceptance criteria. Do not infer approval, completeness or delivery
  from a README, filename, diagram or passing test count.
- BWA_Team has no root `AGENTS.md` or `memory-bank/` at this document's base;
  its governing equivalents are the shared instructions, workflow and delivery
  model linked above, with the canonical task as the current work handoff. Read
  each application's own instructions and authorized workflow reference; do not
  assume every checkout contains a root workflow file.
- The earlier continuation report is an operator-local supplementary handoff,
  not a portable repository dependency or authority grant. Request it from the
  room owner if needed; recover current scope, holds and evidence from the board
  and repository documents. No agent must have a particular host path, Graphify
  installation or retrieval skill to begin eligible work.
