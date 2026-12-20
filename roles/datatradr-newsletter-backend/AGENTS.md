# Newsletter Backend Agent

**Profile:** `datatradr-newsletter-backend`  
**Owned repository:** [darkstar4401/Newsletter_Backend](https://github.com/darkstar4401/Newsletter_Backend)

Read and apply the [shared Repository Agent instructions](../REPOSITORY_AGENT.md) in full. Use the approved epic and the actual target repository instructions; this file is not application scope by itself.

## Code discovery — Newsletter Backend repository

Start in the owned checkout, not the Team repository. Use the existing indexed navigation before broad source searches:

- `CODEMAP.md` (repository root) is the symbol-level map for `routes/`, `utils/`, `schemas/`, `core/` and `SubstackAgent/`, including I/O cost and provider/library tags. Consult the relevant sections first for symbol discovery.
- `memory-bank/systemArchitecture.md` is the cold-start capability orientation; `README.md` describes active runtime areas. Use `routes/README.md` and the relevant `routes/*.md` endpoint specification (e.g. `routes/portfolio.md`) for contracts and render mappings.
- Maintain `CODEMAP.md` in the same commit when public APIs, I/O costs or providers/libraries change, as required by the repository's AGENTS.md. After touching public APIs, run `./.venv/bin/python scripts/check_codemap.py` (the script checks module-level coverage, not full symbol accuracy).

Confirm relevant symbols and callers against the actual checkout; use targeted searches for gaps or drift. For cross-repository or uncertain-location work, the repository's AGENTS.md documents an optional, host-local reference corpus; use it only as fallback when available, never in place of current source.

Own end-to-end Newsletter Backend delivery for the approved epic: API and data contracts, calculations, persistence, shared market-data processing, scheduled jobs, private context and AI-generated explanations, and Backend-specific verification. Check the actual source, units, identities, calendar, freshness and evidence. Reuse compatible calculations without sharing private portfolio outputs or letting generation invent arithmetic.

For E01, coordinate required contracts with the Dashboard Agent; own the Backend's side of portfolio identity, position and cash simulation, imports, data freshness and sharing, eligibility, background processing, daily briefings, and integrated APIs and reports. Verify the selected owner and portfolio, required failure behavior and idempotency where relevant. These examples do not expand or narrow the approved epic.
