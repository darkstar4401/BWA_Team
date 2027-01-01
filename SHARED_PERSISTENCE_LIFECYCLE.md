# Shared persistence and controlled database lifecycle

Shared engineering baseline, 2026-12-28. **This is documentation, not an installed
migration pipeline, defect fix, live database operation or release approval.**
The direction is to replace ad hoc database management with reviewed, versioned,
repeatable changes using existing facilities first.

Follow the [shared review instructions](roles/REPOSITORY_AGENT.md),
[delivery model](DELIVERY_MODEL.md) and [Kanban workflow](HYBRID_AGENT_KANBAN_WORKFLOW.md).
Application repositories retain their own writers and release gates. This Team
artifact targets `main`; application staging policy does not retarget Team work.

## Source baseline and actual data paths

The links below pin **Backend `0c24c499aa6708cd972348ff9941cc0cb30844ce`** and
**Dashboard `65d0b7c176704d183dc53e91185472f04caed6c5`**. They describe source,
not proof that those revisions are serving. Reverify changed contracts before use.

| Path | Current persistence and boundary |
| --- | --- |
| Dashboard local `/auth/watchlists` and `/auth/portfolio` aliases, including weight updates | [Auth handlers][dashboard-auth] write `UserWatchlist` through SQLAlchemy; [model][dashboard-model] stores symbols and weights. The Kubernetes default is SQLite at `/BWA/data/app.db`, unless the configured URI overrides it ([config][dashboard-config], [PVC mount][dashboard-kube]). These writes are real local persistence, not canonical Backend position writes. |
| Dashboard context sync → `POST /newsletter/preferences/sync` | [Context sync][dashboard-sync] sends identity/preferences and allocation context; [Backend handler][backend-newsletter] delegates to [preference sync][backend-sync]. This persists a Backend preference/identity snapshot, not authoritative portfolio membership or position replacement. |
| Retained legacy renderer/proxy wiring (not a working browser persistence journey) | [Dashboard HTML caller][dashboard-html] requests `/portfolio/html?override=true`, without `view=observed`; [Backend retirement][retirement] rejects that entry point with 410. The retained [renderer][renderer] calls the same-origin [Dashboard proxy][dashboard-proxy], but sends only `{portfolio_assets: assets}`, omitting required `expected_revision`, `source_token` and `request_key` from the [model-write schema][model-schema]. Retained code does not establish a compatible integrated journey. |
| Gated model-write API: `PUT /portfolio/positions` | The [Backend handler][backend-portfolio] accepts the conditional model-write envelope, separately from the retired HTML entry point. Backend owns canonical PostgreSQL positions, membership, revision/intent and import receipts ([model runbook][model-runbook], [position service][positions]). A UI label or selected ID does not establish membership; this retained API is not proof that the pinned Dashboard browser flow reaches it successfully. |
| Backend `PUT /watchlists` | [Handler][backend-portfolio] aliases the same position replacement implementation. No Dashboard caller was found in the pinned caller inspection; other clients remain unknown. This is not the Dashboard SQLite watchlist route and is not a recommendation to delete the alias. |

**Intended authority is not complete separation today.** Owner-wide synced
preferences still feed analytics when the selected book has no positions or
initialized intent ([resolution][analytics]). For an empty, uninitialized
**nonlegacy** book this is the confirmed [PR #168 fallback defect][fallback-defect],
not an intended source-of-truth rule. The same PR also records unresolved
[source-token validation][token-defect] and [whole-request 422 on invalid import
weight][import-defect] findings. A schema upgrade or this document does not fix
these application behaviors; keep their acceptance separate from migration proof.

## What already executes, and what does not

- **Dashboard:** [Dockerfile][dashboard-docker] invokes `boot.sh`; [boot][dashboard-boot]
  uses `set -e`, runs `flask db upgrade`, then starts Gunicorn. A failed upgrade
  prevents Gunicorn startup. This automates **execution of committed migration
  revisions**, not developer generation/review of those revisions.
- **Backend PostgreSQL lifecycle is mixed:** the portfolio model upgrade is an
  explicit operator operation, not startup migration. However,
  [preference storage][preferences] performs runtime `CREATE TABLE`, `ALTER TABLE`
  and index DDL, called from persistence/read paths. Do not describe all Backend
  schema changes as versioned or deployment-only today. The target evolution must
  replace reliance on request-path DDL with controlled versioned migrations.
- [Staging deploy][deploy] runs the [runtime compatibility preflight][preflight]
  **before render/apply** and stops on incompatibility. It does not automatically
  apply the portfolio upgrade. A successful build is not schema readiness.
- [Database manifest][database-kube] gives PostgreSQL its own Deployment/pod and
  `apps-staging/portfolio-staging-db` Service on port `5432`, backed by the
  `portfolio-staging-db` PVC. The recorded staging target is database
  `portfolio_staging`, schema `portfolio_app`; the recorded PVC used `local-path`
  (the manifest leaves storage class selection implicit). These are recorded
  deployment facts, not a fresh cluster inspection. A pod restart is not a schema
  migration; a PVC is not a backup.

Do not copy SQLite startup migration into every PostgreSQL replica. PostgreSQL
needs a coordinated dedicated execution path and the fencing/verification gates
below. This document installs neither that path nor unattended migration.

## Ownership and necessity review

- **Codex** implements Backend schema, compatibility and recovery
  work along with Dashboard persistence and caller changes within scope.
  Backend remains responsible for canonical portfolio data.
- **Hermes** verifies migration and recovery evidence and the deployed staging
  journey independently. Report defects to Codex without changing live data.
- **Independent reviewer** challenges necessity, duplication, reuse, migration
  safety and consumer compatibility across the pair. The implementer cannot
  approve their own work or protected operations.
- **Default:** helps reconcile shared evidence without a mandatory handoff.
- **Release authority (bwa-rb01 decision #381):** human-reviewed merge to
  `staging` or `main` and deployment through the normal branch pipeline authorize
  that release's reviewed versioned migrations. No separate routine migration
  signoff or operator hold. This does not authorize feature-branch deployment,
  ad hoc live writes, provisioning, broader grants or bypassing recovery checks.

Before adding a table, column, index, function or persistence mechanism, establish
the requirement and inventory existing capabilities. Prefer reuse/extension;
record authority, identity, compatibility, authorization, integrity, performance,
migration and recovery impact. Preserve existing schema when no demonstrated
need warrants change. Do not introduce credentials, environment variables,
persistence stores or a new migration framework merely to implement this flow.

## Target lifecycle and evidence gates

This is the agreed development direction, **not a claim of installed automation**.
Reuse the [canonical executable migration and runbook][model-runbook] and
[upgrade script][upgrade], rather than maintaining a second full command manual.

1. **Review necessity and version the change.** Pin candidate, parent schema,
   consuming application revisions and expected data semantics. Review migration
   and recovery alongside the source change; keep fresh installation distinct
   from upgrading a populated database.
2. **Rehearse early on disposable databases.** Exercise both empty and populated
   cases, repeatability, refusal/rollback, actual isolated restore, existing
   roles/grants and runtime compatibility. Establish readiness before the release
   window, then repeat the target preflight at execution. Staging PostgreSQL 15
   and reported synthetic PostgreSQL 16 proof are not identical-runtime evidence.
3. **Validate and fence the exact target.** Check release revision, branch,
   destination, effective access and supported source schema before mutation.
   A recognized pending upgrade is not a target-schema failure. Stop on mixed
   or unsupported state. Skip already applied changes, not validation.
   For legacy upgrades confirm trusted destination/schema
   and verified principal-to-legacy-book bindings, including marker-only owners.
   Never infer bindings from UI names, normalized names, preferences or symbols.
   Drain/fence old readers and writers; keep incompatible writers excluded after
   schema change through release or recovery, including jobs and old replicas.
   Deployment `Recreate` alone is not a maintenance-window fence.
4. **Capture baseline after fencing, then back up.** Reconcile counts, values,
   markers, bindings and catalog against that stable baseline. Keep the backup in
   approved protected storage outside the original PVC; retain ownership/grants
   and binding evidence. Prove restore into an approved clean isolated destination
   using existing roles/grants before live migration. Backup creation is not
   restore proof. Publish only sanitized receipts, never data or credentials.
5. **Run pending release migrations, then verify.** For legacy binding preparation
   and upgrade, use the same explicit approved target for
   both operations. Restore only verified mappings through the authorized channel.
   The upgrade's transaction/advisory and table locks do not replace operational
   fencing. Reconcile the categories below, unchanged row IDs/weights/timestamps,
   isolation, schema and restricted-role grants; run the exact compatibility
   preflight. Missing evidence or incompatible catalogs stops the operation.
6. **Continue the same CircleCI deployment.** Stop on any migration or validation
   failure. Only after strict target preflight passes may the application roll out.
   Verify intended serving revision, image/source identity, endpoints and safe
   runtime checks. Keep old incompatible writers fenced until the new release or
   approved recovery is verified. Do not bypass preflight or deploy unchanged
   against a known incompatible schema.
7. **Accept the contract, then the journey.** Test the real Dashboard caller and
   Backend handler on the intended pair, including persistence, errors and
   isolation. Journey QA follows contract acceptance. Migration, deployment,
   contract and user-journey acceptance remain distinct receipts.

### Rehearsal targeting and legacy categories

The following illustrates argument shape only. `REHEARSAL_SERVICE` and
`REHEARSAL_SCHEMA` are **not configured destinations or new required application
settings**: the operator must resolve an existing trusted, isolated rehearsal
service and schema first. Never default either invocation to staging/production.
Run from the reviewed Backend revision, with verified bindings restored between
these operations as required by the canonical runbook:

```sh
python scripts/upgrade_portfolio_model.py prepare-bindings --service "$REHEARSAL_SERVICE" --schema "$REHEARSAL_SCHEMA"
python scripts/upgrade_portfolio_model.py upgrade --service "$REHEARSAL_SERVICE" --schema "$REHEARSAL_SCHEMA"
```

| Legacy owner category | Required upgrade result |
| --- | --- |
| Positions plus existing marker | Positions bound to the verified legacy book; marker becomes `custom`, revision 1. |
| Positions, no marker | Positions scoped; no marker invented (uninitialized marker semantics/revision 0). |
| Marker only, no positions | Verified legacy binding still required; marker becomes `cleared`, revision 1. |

These mappings follow the [upgrade implementation][upgrade]. A separately
attempted additional three-category test timed out; it is **not** passing proof.
No tests or live migration are claimed by this documentation. Repeat the required
rehearsal on the actual approved revision/runtime before operational acceptance.

### Recovery boundary

- A failing `upgrade` rolls back its own transaction. It does **not** undo a
  separately committed `prepare-bindings` operation or separately restored mappings.
- After committed migration but **before new application writes**, recover from
  the rehearsed backup into an approved clean isolated replacement. Verify data,
  catalog, roles/grants and compatibility, then perform separately authorized
  cutover, preserving the original PVC and evidence. Do not restore destructively
  over the only original copy or let incompatible writers resume early.
- **After new writes**, do not blindly restore the old backup and lose those
  writes. Preserve books, revisions, receipts and both states; use reviewed forward
  recovery/reconciliation and a separately approved cutover.

## Current handoff, not release completion

At the 2026-12-28 discussion checkpoint:

- **`t_ea333004` — Staging · Resolve Backend #168 rollout failure (recover intended
  backend before contract/QA).** Recover the intended Backend through authorized
  migration/readiness and rollout verification. Blocked pending operator receipt;
  the earlier serving `b9794ec` observation is historical, not a current check.
- **`t_9754a7c9` — Staging · Verify Dashboard-to-Backend API contract (real
  caller/handler compatibility).** Verify the real caller/handler pair after
  recovery; downstream contract acceptance is not supplied by this artifact.
- **`t_5cccbf36` — BWA Team · Document shared persistence and controlled database
  lifecycle.** Deliver this shared, source-backed artifact through independent
  review and a new Team PR. Its interactive ownership hold prevents duplicate
  writers; it is not a database permission blocker or evidence of automation.

Keep live status and protected execution receipts on the canonical cards. Continue
ordinary authorized development under the assigned owner; do not interpret this
shared direction as permission to migrate, deploy, merge or close release gates.

[dashboard-auth]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/app/auth/routes.py
[dashboard-model]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/app/models.py
[dashboard-config]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/config.py
[dashboard-kube]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/kube/bwa-web-deployment.yml
[dashboard-sync]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/app/newsletter/context_sync.py
[dashboard-proxy]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/app/newsletter/routes.py#L1220-L1266
[dashboard-docker]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/Dockerfile#L20
[dashboard-boot]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/boot.sh
[backend-newsletter]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/routes/newsletter.py#L188-L217
[backend-sync]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/newsletter_preferences_sync_service.py
[dashboard-html]: https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/65d0b7c176704d183dc53e91185472f04caed6c5/app/newsletter/routes.py#L1156-L1195
[retirement]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/legacy_portfolio_retirement.py
[model-schema]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/schemas/portfolio.py#L111-L132
[renderer]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/portfolio_pane_renderer.py#L752-L760
[backend-portfolio]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/routes/portfolio.py#L581-L598
[positions]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/portfolio_positions_service.py
[model-runbook]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/data/portfolio_model_state_upgrade.md
[analytics]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/portfolio_seed_analytics.py#L92-L112
[preferences]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/utils/newsletter_preferences_service.py#L89-L125
[database-kube]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/kube/portfolio-staging-db.yml
[deploy]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/scripts/ci-deploy-staging-lan.sh
[preflight]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/scripts/preflight_staging_portfolio_db.py
[upgrade]: https://github.com/darkstar4401/Newsletter_Backend/blob/0c24c499aa6708cd972348ff9941cc0cb30844ce/scripts/upgrade_portfolio_model.py
[fallback-defect]: https://github.com/darkstar4401/Newsletter_Backend/pull/168#discussion_r4940685705
[token-defect]: https://github.com/darkstar4401/Newsletter_Backend/pull/168#discussion_r4940685719
[import-defect]: https://github.com/darkstar4401/Newsletter_Backend/pull/168#discussion_r4940685731
