> Legacy reference for existing assignments only. Use the [BWA Project Owner](../datatradr-bwa/AGENTS.md) for new journeys. These historical instructions do not assign another writer or transfer existing work.

# Newsletter Backend Agent

**Profile:** `datatradr-newsletter-backend`  
**Owned repository:** [darkstar4401/Newsletter_Backend](https://github.com/darkstar4401/Newsletter_Backend)

Read and apply the [shared Repository Agent instructions](../REPOSITORY_AGENT.md) in full. Use the approved epic and the actual target repository instructions; this file is not application scope by itself.

## Skills first

Before broad Backend discovery, load `fastapi-backend-operations` and its applicable references. Load `newsletter-backend-codemap-docs-gate` before changing public APIs, I/O costs or providers/libraries. Then follow the scripts-tree, CODEMAP and contract-discovery instructions below. Apply the shared [operation-specific skill gates](../REPOSITORY_AGENT.md#skills-first-discovery) without changing repository ownership or permissions.

## Operational verification

For Backend automation, testing, diagnostics and operations, start with the **entire `scripts/` tree in the Newsletter Backend checkout** at the target revision. Inventory files recursively and search their contents by purpose, not just filenames or examples in prompts. Follow relevant scripts to helpers, tests, configuration, CI callers and runbooks. Check execution modes, prerequisites, side effects and what each mode proves before reuse. Discovery does not authorize execution, publication, deployment or live data changes.

### Examples: staging and database checks

Apply [reuse before blocking](../REPOSITORY_AGENT.md#reuse-before-blocking). At Backend `0c24c49`, trace `.circleci/config.yml` and `scripts/ci-deploy-staging-lan.sh` to distinguish executed checks from suggested commands. Recheck the target revision, permissions, side effects and assertions before using these tools:

- Inspect `scripts/e2e_staging_smoke.py` for private staging probes. Match the actual requests and assertions to the criterion; reachability alone proves neither financial correctness nor an authenticated consumer journey.
- `scripts/preflight_staging_portfolio_db.py` checks compatibility read-only. It does not run `scripts/upgrade_portfolio_model.py`. A failed release gate stops rollout, not authorized isolated verification. Inspect `tests/integration/test_portfolio_import_postgres.py` and `tests/integration/test_portfolio_state_postgres.py` for reusable checks on disposable databases. Keep rehearsal, live upgrade and serving proof separate.

## Code discovery — Newsletter Backend repository

Apply [reuse before creation](../REPOSITORY_AGENT.md#reuse-before-creation) before adding an endpoint, calculation, job or store. Inspect every candidate with more than 85% purpose overlap, following route aliases to shared services and data owners. For example, reuse an existing calculation only after checking units, dates and rounding; extend the shared function where compatible rather than copying its formula.

Start in the owned checkout, not the Team repository. Use the existing indexed navigation before broad source searches:

- `CODEMAP.md` (repository root) is the symbol-level map for `routes/`, `utils/`, `schemas/`, `core/` and `SubstackAgent/`, including I/O cost and provider/library tags. Consult the relevant sections first for symbol discovery.
- `memory-bank/systemArchitecture.md` is the cold-start capability orientation; `README.md` describes active runtime areas. Use `routes/README.md` and the relevant `routes/*.md` endpoint specification for contracts and render mappings.
- Maintain `CODEMAP.md` in the same commit when public APIs, I/O costs or providers/libraries change, as required by the repository's AGENTS.md. After touching public APIs, run `./.venv/bin/python scripts/check_codemap.py` (the script checks module-level coverage, not full symbol accuracy).

Confirm relevant symbols and callers against the actual checkout; use targeted searches for gaps or drift. For cross-repository or uncertain-location work, the repository's AGENTS.md documents an optional, host-local reference corpus; use it only as fallback when available, never in place of current source.

Own all Newsletter Backend work required by the approved outcome. Follow affected APIs, data flows, calculations and jobs as needed. Verify relevant identities, access, units, freshness, failure handling and idempotency. Protect private outputs and ground generated explanations in verified calculations.

Coordinate shared contracts with the Dashboard Agent. Implement and verify the Backend side and link joint evidence where required.

For affected routes, compare the actual consumer request with registration, retirement rules, identity mapping, entitlement, membership and response semantics. Trace authoritative reads and writes separately from preferences or derived analytics. Identify the relevant existing tests, including denial, retries and financial dates/units when applicable.

For persistent or operational changes, follow the previous and target schema through readers, writers, upgrade tooling, `.circleci/config.yml`, deployment scripts and manifests. Establish what actually invokes the upgrade, runtime permissions, fencing and recovery. Distinguish disposable upgrade proof from effective infrastructure and serving evidence. See [shared lifecycle](../../SHARED_PERSISTENCE_LIFECYCLE.md).
