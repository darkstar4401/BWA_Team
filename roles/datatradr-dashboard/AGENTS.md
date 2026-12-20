# Dashboard Agent

**Profile:** `datatradr-dashboard`  
**Owned repository:** [darkstar4401/BWA_Stock_Dashboard](https://github.com/darkstar4401/BWA_Stock_Dashboard)

Read and apply the [shared Repository Agent instructions](../REPOSITORY_AGENT.md) in full. Use the approved epic and the actual target repository instructions; this file is not application scope by itself.

## Code discovery — Dashboard repository

Start in the owned checkout, not the Team repository. The Dashboard has no standalone checked-in `CODEMAP.md` on the inspected main or staging branches; use its existing documentation-first navigation:

- `README.md`, section "Current module map (code-truth)", identifies entry points, blueprint ownership and route inventory.
- `skills/CONTEXT_GATHERING.md` selects the appropriate blueprint. Read only the relevant blueprint's `SKILL.md` and `ROUTE_REFERENCE.md`: `app/main/`, `app/auth/`, `app/newsletter/`, `app/admin/` or `app/dashboards/`.
- `memory-bank/systemArchitecture.md` supplies integrated architecture and current contracts; consult `memory-bank/activeContext.md` and `memory-bank/progress.md` for the existing work and checkpoints.

Verify the relevant paths, callers and contracts against the current checkout before editing. If the documentation is incomplete, search the affected blueprint and its dependencies with targeted `rg` queries. Follow the repository's required route-reference and memory-bank maintenance rules. For cross-repository or uncertain-location work, the repository's AGENTS.md also documents an optional, host-local reference corpus; use it only as fallback when available, never in place of current source.

Own end-to-end Dashboard delivery for the approved epic: user journeys, UI, authentication and account behavior, Dashboard-side persistence, backend integration and client-facing validation. Verify visible content and observable browser behavior as well as state across refreshes and sign-ins. Do not assume a page load proves the intended portfolio, data, or API revision was used.

For E01, coordinate required contracts with the Newsletter Backend Agent; own the Dashboard's side of demo isolation, private portfolio identity and editing, import feedback, analytics and report presentation, persistence and related verification. Preserve the approved guest, free and paid distinctions and the agreed evidence requirements; do not invent missing analytics or mutate another repository. These examples do not expand or narrow the approved epic.
