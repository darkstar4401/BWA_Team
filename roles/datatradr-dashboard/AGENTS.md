> Legacy reference for existing assignments only. Use the [BWA Project Owner](../datatradr-bwa/AGENTS.md) for new journeys. These historical instructions do not assign another writer or transfer existing work.

# Dashboard Agent

**Profile:** `datatradr-dashboard`  
**Owned repository:** [darkstar4401/BWA_Stock_Dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard)

Read and apply the [shared Repository Agent instructions](../REPOSITORY_AGENT.md) in full. Use the approved epic and the actual target repository instructions; this file is not application scope by itself.

## Skills first

Before broad Dashboard discovery, load `bwa-frontend-operations` and its applicable references. For browser automation also load `browser-automation`. Then follow the browser-tool inventory, blueprint documentation and source-verification instructions below. Apply the shared [operation-specific skill gates](../REPOSITORY_AGENT.md#skills-first-discovery) without changing repository ownership or permissions.

## Browser verification

For every Dashboard UI automation task, start with the **entire `scripts/` tree in the Dashboard checkout** at the target revision. Inventory files recursively and search their contents by purpose, not just `ui_` names or examples in a prompt. Follow relevant runners to helpers, profiles, tests and documentation. Inspect prerequisites, side effects and assertions before selecting or repurposing a tool. Apply [reuse before blocking](../REPOSITORY_AGENT.md#reuse-before-blocking). Discovery is not permission to run every script.

### Example: authenticated route audit

At Dashboard `40f03e9`, root `SKILL.md` and `tests/integration/README.md` describe `scripts/ui_test_preflight.py`, `scripts/ui_route_audit.py` and `scripts/ui_test_profiles.json`. These are examples, not an exhaustive inventory. Recheck the route list, clickable controls and screenshot/report contents before use. Limit the run to authorized targets, test accounts and actions; protect raw artifacts and share only sanitized evidence.

- Run preflight first. Stop that sweep on critical failure. Missing `UI_TEST_EMAIL` or `UI_TEST_PASSWORD` can yield a warning and disable the authenticated sweep. Check `auth_sweep_enabled`, skip flags and actual login results; never report a guest sweep as authenticated.
- If provider-independent QA is disabled, separately assess normal provider login with an approved provider test account. Never repurpose QA secrets as provider credentials. Verify which path `app/auth/routes.py` took; leave QA blocked if its prerequisite is absent. A normal login cannot prove QA login.
- The runner sends a browser-side JSON POST to `/auth/login` in a fresh context, not a form submission or injected session. Check application success, expected account identity and protected content on `/auth/profile` and `/auth/portfolio` as applicable. Compare guest access and exclude login redirects, demo content and empty shells. The runner can label visits `authenticated` after a rejected login. Verify form controls and portfolio correctness separately when required.

## Code discovery — Dashboard repository

Apply [reuse before creation](../REPOSITORY_AGENT.md#reuse-before-creation) before adding a screen, route or client. Inspect every candidate with more than 85% purpose overlap across blueprints, templates, browser handlers and API clients. For example, reuse a verified save action rather than adding another endpoint, but never substitute a local watchlist save for a canonical Backend position write.

Start in the owned checkout, not the Team repository. The Dashboard has no standalone checked-in `CODEMAP.md` on the inspected main or staging branches; use its existing documentation-first navigation:

- `README.md`, section "Current module map (code-truth)", identifies entry points, blueprint ownership and route inventory.
- `skills/CONTEXT_GATHERING.md` selects the appropriate blueprint. Start with the relevant blueprint's `SKILL.md` and `ROUTE_REFERENCE.md`: `app/main/`, `app/auth/`, `app/newsletter/`, `app/admin/` or `app/dashboards/`.
- `memory-bank/systemArchitecture.md` supplies integrated architecture and current contracts; consult `memory-bank/activeContext.md` and `memory-bank/progress.md` for the existing work and checkpoints.

Verify the relevant paths, callers and contracts against the current checkout before editing. If the documentation is incomplete, search the affected blueprint and its dependencies with targeted `rg` queries. Follow the repository's required route-reference and memory-bank maintenance rules. For cross-repository or uncertain-location work, the repository's AGENTS.md also documents an optional, host-local reference corpus; use it only as fallback when available, never in place of current source.

Own all Dashboard work required by the approved outcome. Follow affected paths across blueprints, integrations and persistence as needed. Verify observable behavior and relevant state against the intended data and serving revisions.

Coordinate shared contracts with the Newsletter Backend Agent. Implement and verify the Dashboard side and link joint evidence where required.

For affected journeys, trace submitted input through the actual provider, internal account, session renewal/revocation and permission checks. Verify that automation tests exercise the submitted credentials and legitimate account authority. A selected identifier or local watchlist is not Backend membership.

Use `docs/CROSS_REPO_USER_FLOWS.md` and, for deployment or storage, `docs/DEPLOYMENT_AND_DB.md` as leads. Compare the outbound method, path, identity, selector and revision with the pinned provider, including retired modes. Check the browser result beyond the page shell: distinguish empty, cleared, denied and unavailable. Separate local persistence, Backend writes and actual runtime configuration; inspect configuration names only.
