# Automation discovery and utilization inventory

Use existing scripts for repeatable work, skills for specialized guidance, and agents for exceptions and uncovered outcomes. This is a discovery index, not a new framework, exhaustive allowlist, executable schedule or proof of adoption. Follow [skills-first discovery](roles/REPOSITORY_AGENT.md#skills-first-discovery), inspect the current full scripts tree by purpose, then extend only uncovered acceptance criteria on the existing card.

## Evidence boundary and revisions

Reconciled on **2026-12-29** from fetched source, GitHub PR metadata, live task records, local profile configuration/identities and existing execution receipts. No application tests, live HTTP/DB probes, deployment, profile reload or scheduler changes were performed for this reconciliation. Existing test results below are historical receipts, not reruns. No measured utilization rate can be inferred from missing task references or empty skill-assignment fields.

Pinned source navigation:
- [Team baseline](https://github.com/darkstar4401/BWA_Team/tree/18a1f05a9275ce0910cc483506634c2572498df9): `18a1f05a9275ce0910cc483506634c2572498df9`.
- [Dashboard staging](https://github.com/darkstar4401/BWA_Stock_Dashboard/tree/7ebd8936ee5bbd942e057a7fcdc9a420efc11067): `7ebd8936ee5bbd942e057a7fcdc9a420efc11067`.
- [Backend staging](https://github.com/darkstar4401/Newsletter_Backend/tree/7e525f28131adff17969ccc32d72c443fa8f8f51): `7e525f28131adff17969ccc32d72c443fa8f8f51`.
- [Dashboard PR #92](https://github.com/darkstar4401/BWA_Stock_Dashboard/pull/92): OPEN to staging, candidate `17584f48a37984c7f6e8f3c778f0cfa7233630c7`; not included in the inspected staging revision.
- [Backend PR #168](https://github.com/darkstar4401/Newsletter_Backend/pull/168): MERGED as `0c24c499aa6708cd972348ff9941cc0cb30844ce`, ancestor of inspected staging. Source merge is not rollout acceptance.

Repository-relative paths in the entries below resolve within the named pinned application tree, not the Team repository. Re-pin before execution. Installed means local artifacts exist; discoverable means the executing runtime resolves them; loaded requires session evidence; used requires an actual invocation/result. None implies the next.

## Dashboard candidates

### UI preflight and route audit

- **Implementation:** root `SKILL.md`, `scripts/ui_test_preflight.py`, `scripts/ui_route_audit.py`, `scripts/ui_test_profiles.json`, `tests/integration/README.md`.
- **Trigger/environment/access:** UI changes and authorized staging acceptance; existing manual preflight followed by selected route audit. Requires reachable target, Playwright/Chromium and OS dependencies; legitimate isolated credentials for authenticated cases. CircleCI browser provisioning is not an invocation of these runners.
- **Mutation classification:** not a verified read-only health check. Staging audit clicks non-submit controls, includes sensitive/admin and generation/summary routes, and can visit authenticated routes after failed login. GET and `read_only` labels do not prove absence of server-side writes; loopback does not prove upstream isolation. Preflight writes local JSON and launches a browser.
- **Expected evidence:** runner and serving revisions separately, profile/viewport, per-criterion status, authenticated destination and actual report/iframe result; sanitized diagnostics. Do not publish login payloads, account identifiers, screenshots or body samples from real accounts.
- **Limitations/status:** source-existing/manual. Staging preflight tolerates some unhealthy HTTP responses; audit can return zero despite recorded failures. PR #92 adds blocking/auth/report and safer replay behavior but remains unmerged and does not independently certify upstream side effects. Reconcile its exact head with the existing QA checkpoint, not another runner. Dependency skips, synthetic route fulfillment and page-shell success are not a real authenticated journey.

### Local user-flow runner

- **Implementation:** `skills/local-user-flow-tests/SKILL.md`, `scripts/run_local_user_flow_tests.py`.
- **Trigger/environment/access:** authentication, session/profile/watchlist regression in an authorized isolated environment with a dedicated synthetic account. Reuse HTTP coverage before adding a competing framework.
- **Mutation classification:** login/logout, profile risk/sector writes, watchlist add/delete and optional registration. Original profile settings are not fully restored; cleanup is not guaranteed on all failures. Never schedule this against real accounts as a health tick or expose credentials through shared command lines.
- **Expected evidence:** PASS/FAIL/WARN output, exit, exact revision, independent persisted-state assertions and cleanup receipt.
- **Limitations/status:** source-existing/manual requests-based runner, not browser OAuth or full portfolio/import/restore acceptance. Existing login code is not proof of provider-independent QA authentication.

### Production monitoring and Python quality guidance

- **Implementation:** `skills/production-monitoring/SKILL.md`, `skills/production-monitoring/production_test_runner.py`; `skills/bwa-backend-pep8/SKILL.md` and its `scripts/backend_quality_gate.sh` are quality-gate discovery candidates.
- **Trigger/environment/access:** incident investigation or applicable Python changes. Inspect dependencies, current quality configuration and runbook imports first. Monitoring runbooks require separately scoped target/account/Kubernetes access.
- **Mutation classification:** monitoring helpers include account/session/profile/watchlist mutations; not an approved unattended read-only runner. Quality commands can format/write depending on selected mode; that candidate was not exercised in this audit.
- **Expected evidence:** actual selected helper/check, target, sanitized result and exit; fixture restoration when mutating. A class or runbook is not a scheduler receipt.
- **Limitations/status:** monitoring helper exists; no installed invocation verified in inspected schedules. Documented underscored import path differs from tracked hyphenated directory. Some methods accept redirects or a newsletter 404 without proving the intended outcome. Do not schedule deprecated newsletter helpers. Quality-gate compatibility and blueprint-skill runtime registration remain unverified, not asserted missing.

## Backend candidates

### Private staging smoke and deployment preflight

- **Implementation:** `scripts/e2e_staging_smoke.py`, `scripts/ci-deploy-staging-lan.sh`, `scripts/preflight_staging_portfolio_db.py`, `tests/test_private_staging_mvp.py`, `tests/test_staging_db_preflight.py`.
- **Trigger/environment/access:** smoke after the intended staging revision serves through an authorized private route; existing deployment pipeline uses `deploy-staging-to-lan`. Do not execute deployment merely to collect audit evidence.
- **Confirmed gap:** deployment ends by **echoing** port-forward and smoke commands. It does not execute that smoke. The smoke's seven GET checks cover health, freshness, market dashboard, strategies, portfolio, watchlists and stored social content; private checks expect 200 without supplying the required service/delegated identity.
- **Mutation classification:** smoke is GET-only, not demonstrated no-write/no-cost: upstream computation, provider I/O and incident handling may occur. JSONL logs include response previews. Deploy mode is explicitly mutating: the release-image Job invokes preflight `--deploy`, which can upgrade schema before application rollout. It is not merely a read-only database prerequisite.
- **Expected evidence:** unique sanitized JSONL file (the chosen log path is truncated at start), per-check status/elapsed/ok, aggregate exit, independently verified target revision. Preserve authorization failures rather than weakening route checks.
- **Limitations/status:** source-existing/manual smoke; preflight already wired into deployment. Reconcile authentication, side effects and output redaction before wiring smoke. Most smoke assertions are status-only, not financial correctness, ownership or persistence. Missing release prerequisites hold the dependent release, not independent authorized source or disposable integration work. Human merge/release rules remain as documented in [shared persistence lifecycle](SHARED_PERSISTENCE_LIFECYCLE.md); no additional routine migration approval mechanism is introduced.

### Portfolio PostgreSQL suites

- **Implementation:** `tests/integration/test_portfolio_import_postgres.py`, `tests/integration/test_portfolio_state_postgres.py`; distinct model-book coverage in `tests/test_portfolio_identity.py`, `tests/test_portfolio_model_import.py`. Reuse applicable upgrade source such as `scripts/upgrade_portfolio_model.py` and `scripts/upgrade_portfolio_state_v2.py` only within its authorized database lifecycle.
- **Trigger/environment/access:** relevant persistence/import/restore changes; authorized disposable database, never shared staging/production by default. Observed-state suites use Docker PostgreSQL 16 and loopback HTTP; model-book fixtures use local PostgreSQL binaries/Unix sockets. Match actual schema, principal and contract, not similar filenames.
- **Mutation classification:** isolated mutating integration. Schema/roles/grants, rows, concurrency and rollback are exercised. Upgrade scripts are not recurring read-only probes.
- **Expected evidence:** exact source, collected/pass/fail/skip counts, independent SQL assertions, replay/conflict/isolation results and verified owned-container/server cleanup. Missing dependencies/setup errors are not passing tests or intended RED.
- **Limitations/status:** substantial existing source coverage, not executed by this audit. Observed CSV state and model-book imports are different contracts. These suites do not replace browser → Flask → FastAPI → persistence or verified staging acceptance. Do not add a second database harness before inspecting them.

### CODEMAP and capability guards

- **Implementation:** `scripts/check_codemap.py`, `scripts/check_capabilities.py`; repository AGENTS and existing `newsletter-backend-codemap-docs-gate` guidance.
- **Trigger/environment/access:** applicable public API/router/documentation changes and PR checks; local Python/source reads, no live credentials needed.
- **Mutation classification:** static read-only AST/regex checks; no application import or provider/database execution in inspected implementations.
- **Expected evidence:** command, exit, diagnostics and detected coverage against the exact revision, plus semantic docs review.
- **Limitations/status:** source-existing and required by repository instructions; no CircleCI invocation found. CODEMAP checks module presence, not every signature/cost claim; parse errors can exclude a module. Capability parsing can warn on no detected routers. A zero exit or zero detected items is not comprehensive documentation or functional acceptance. The latest existing refresh receipt was blocked, not a clean refresh.

## Team automation and installed runtime

### Source inventory

- `handoffs/board-recovery/board_recovery_check.py`, `board_monitor.py`, `board_decision_formatter.py` and existing tests are reuse candidates for deterministic reporting. At the pinned Team baseline the recovery entry point defaults to the old board and addresses PM; it writes receipt/checkpoint files even though its board access is read-only. Adapt only after verifying current board/roster/ownership, not by activating legacy routing.
- `scripts/kanban_snapshot.py` exports tasks/links/comments, scans a limited set of secret patterns, writes files and commits/pushes a snapshot branch. It is **externally state-changing publication**, not a harmless read-only monitor; the scan is not a privacy guarantee. Its hardcoded database and installed script revision must match the intended board before trusting coverage. Do not execute it as an audit probe.
- The [scheduled completion story](HYBRID_AGENT_KANBAN_WORKFLOW.md#scheduled-completion-story) remains a future capability in policy. No equivalent writer was identified among inspected Team Python/shell paths, default/new-profile jobs or accessible OS cron. A readiness alert, snapshot or legacy recovery report is not equivalent. Other users' crontabs, Kubernetes schedules, systemd timers and other profile schedules were not exhaustively inspected: global absence is unproven. No reconciliation writer or new schedule is implemented here.

### Nightly technical-debt sweeper (source only)

- **Implementation:** [bootstrap runbook](bootstrap/README.md#nightly-technical-debt-sweeper-source-first-opt-in), `bootstrap/nightly_debt.py`, complete `bootstrap/nightly-debt/prompt.md`, and local `run.py` supervisor.
- **Trigger/environment:** native Hermes cron `0 2 * * *`, explicit operator-selected IANA zone, default profile, Linux and existing Hermes Python. Opt-in init-bash stage; installer requires merged clean bootstrap source and creates paused. No live schedule activated by source publication.
- **Side effects:** authorized future sweeps can fetch, create isolated worktrees and canonical maintenance records, edit safe application debt and open at most one PR/application/night after normal gates. Never merge/deploy or run live provider/DB/Kubernetes tests. All generated inventories/registers stay external to Git.
- **Evidence/limits:** offline fixtures exercise isolated native cron creation, repeat/conflict/failure readback and local process lock/deadline/descendant termination. Policy-driven audit quality, stable register updates, PR limits, skill access and unattended maintenance still need an authorized post-merge real run. Native inactivity timeout is not the wall-clock cap; the local supervisor owns the worker and fences interrupted runs. See the runbook for supervision and remote-side-effect limits.

### Dated runtime findings

Both active repository profiles still name policy `c98ccdd4e681b47a26ae66f34869d7d2530f00a5`, behind merged Team baseline `18a1f05…`. SOUL embeds the pinned shared/role prose. Loose profile-home AGENTS copies retain relative links that do not resolve from that loose location; profile-home AGENTS presence also does not prove application-worktree loading. Preserve local identity prefixes, repository mappings and protected holds when reconciling.

Local catalogs lack Dashboard's `bwa-frontend-operations`/`browser-automation` and Backend's `fastapi-backend-operations`/`newsletter-backend-codemap-docs-gate`. Both also lack local `pre-commit-fresh-context-review`, `github-pr-workflow`, `pr-owner-review-questions`, `k3s-container-testing` and `datatradr-kanban-operations`. TDD, systematic debugging and requesting-code-review are present. No configured skill external roots or preload supply the missing entries; inspected resolver has no automatic inheritance from default. The coordinator subsequently ran the supported `hermes --profile <name> skills list` for both profiles: both exited zero and confirmed these omissions in their listed catalogs (Dashboard: 40 enabled; Backend: 39 enabled). The audit child had withheld launcher execution because of possible startup maintenance; the later direct calls completed without a maintenance warning. This verifies the listed profile catalogs, not platform-specific session discovery, actual loading or compliance. Fresh-session checks remain unrun. Optional `ctx-retrieval` absence is not a delivery blocker.

The existing policy-sync job is policy-only; it cannot provision missing skills under its present scope. Definitions do not install skills. Follow the [availability/preload contract](bootstrap/README.md#skill-availability-and-preload); do not broadly copy the default library, change providers/tools, or claim a reload alone closes this gap.

Latest inspected default-job receipts (local evidence, not public links):

| Existing job | Schedule | Substantive latest result |
| --- | --- | --- |
| `a8f0e4a9e16d` repository sync | Every six hours | Dirty checkouts skipped; one fetch failed; no HEAD changes. |
| `fa501b4c0b94` Git change review | Every six hours | Partial review; no repository-wide cursor advancement. |
| `aba7bb5e33ae` deployment health | Daily | Pod health report with warnings, not integrated acceptance. |
| `f53bfa720d7e` newsletter freshness | Weekdays | Stale output reported; deprecated-product assumptions need retirement disposition, not generation repair. |
| `3e610ed4b72d` code-map refresh | Every six hours | Blocked refresh; no edits/cursor advancement. |
| `066efff4b1f9` RB01 readiness alert | Every fifteen minutes | Silent notification check, not story completion. |
| `c5797e8309e7` Team policy sync | Every six hours | Explicitly blocked; no installation or loader/fresh-session checks, despite scheduler `ok`. |

Both new repository-profile cron stores have no jobs/execution history in the inspected local state. User OS cron schedules snapshot publication every four hours; its inspected log has undated no-change messages, insufficient to prove latest execution time. A recent legacy recovery receipt still addresses retired PM/appdev roles and the default board; its producing legacy-profile schedule was not inspected. Do not assume it stopped because the new profiles have no jobs.

## Existing-card reconciliation and next boundaries

Use the live board, not this dated list, for authority and claims. No task status, assignment or dependency was changed by the reconciliation.

- **t_935e0313 — BWA Team · Close skills-first gap in repository-agent definitions.** Scope: reuse the unpublished skills-first commit, add this inventory and publish one reviewed Team PR to main; no live installation from an open PR.
- **t_4160a6aa — BWA Team · Sync repository profiles to merged policy.** Scope: merged-only scoped identity update, rollback, actual loader and fresh-session proof. Canonical brief now requires the source reconciliation PR to merge first. Missing skill distribution remains explicit; no new skill/config installation is implied.
- **t_aa3178e3 — QA · Harden UI audit runner and add auth + portfolio-report journey tests.** Scope: safe outcomes/auth/report journeys on the existing runner. Its stale absent-remote instruction was corrected: preserve operator #92 and local `f92b7ec32d5a4fba7491d46351a0db5789214634`, reconcile with one writer and rerun exact combined-head evidence. Neither candidate equals merged/staging acceptance.
- **t_ea333004 — Staging · Resolve Backend #168 rollout failure.** Scope: existing rollout recovery, serving identity and protected downstream acceptance. Latest card receipts already describe #172 migration/rollout failure and remaining privileges/recovery evidence; do not restart diagnosis from the older export. Printed-only smoke is an additional verification limitation, not a new deployment authorization.
- **t_b51dc9fa — QA · Decouple existing automation login from Google and Firebase.** Scope: existing provider-independent QA session with unchanged identity/permissions; distinguish helper password POST, synthetic browser tests and real provider authentication. No automatic registration or membership grants.
- **t_9754a7c9 — Staging · Verify Dashboard-to-Backend API contract.** Scope: real supported portfolio report/analytics and denial semantics on verified compatible revisions, not a successful page shell.
- **t_0a308cc1 — QA · Add portfolio lifecycle, import and restore journey tests.** Scope: local controlled lifecycle/import/restore coverage on the existing journey harness; inspect distinct existing Backend suites first.
- **t_3f4119ba — Staging · Verify portfolio persistence, imports and restore after prerequisites.** Scope: authorized full-stack staging execution and actual persistence/restore; disposable suite receipts do not close it.

### Source-first application gate

1. Record confirmed policy/tooling changes in Team commits and an open PR, or reconcile matching live task briefs without releasing their holds. Application fixes remain with their existing repository owners; this Team PR does not implement them.
2. Human review and merge remain required. Verify the actual PR merge revision and its inclusion in fetched `origin/main`; never install the unmerged candidate or assume an old baseline is the requested update.
3. After merge, apply only reviewed scoped policy through normal protected-write approval, with drift-checked originals and rollback copies. Preserve active work, models/providers/tools/credentials/schedules and existing application holds. Never run the entire bootstrap as a profile reload.
4. Verify installed bytes, complete resolvable shared/role references, actual application-cwd loader behavior and non-mutating fresh-session loading separately. Report missing skill availability and behavioral evidence honestly. A protected-write denial stops that write, not independent read-only verification; no alternate writer bypass.

Newsletter editorial review, Substack/article publication, generation comparisons and newsletter-freshness recovery are obsolete **for new scheduling** under the operator's `/portfolio` replacement direction. Existing deprecated monitors require explicit retirement/disposition through the same source-first process; this audit does not disable them. Shared market/API/documentation utilities remain valid candidates. Neither this inventory nor a merged role policy activates schedules, authorizes live account/DB writes, or proves completed user journeys.
