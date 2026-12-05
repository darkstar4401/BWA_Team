# Active context

## BWA_RAG role templates

Canonical task: **t_efb3d3d9 — Develop BWA_Team role prompts for BWA_RAG**.
The existing PR is **#1**, targeting `staging`, on branch `docs/app-dev-rag-prototype`. The deliverable remains all six initial Cline RAG role templates and the twelve-question per-role decision quiz in the PR description. Other project prompts, `orchestrator.md`, runtime changes, RSS work, ingestion, and deployment remain outside scope.

Read `../AGENTS.md`, `../HYBRID_AGENT_KANBAN_WORKFLOW.md`, and the canonical task before edits. The coordinating parent reports that it read and updated the existing canonical card with the owner's authorized comment scope and acceptance criteria. Reuse that card; do not create another task. The parent owns tracking, independent-review coordination, and publication. Human final review, applicable integration verification, and staging merge remain reserved.

## Current owner-comment revision

Owner request: https://github.com/darkstar4401/BWA_Team/pull/1#issuecomment-7424433099. The starting revision for this correction is `237bc79c49144bdec61bf8f2171d5f3faa75e711`. The authorized correction changes `App_Dev/RAG.md`, `Tech_lead/RAG.md`, `Infra_Dev/RAG.md`, reciprocal readiness guidance in `BA/RAG.md`, minimal workflow consistency, and this handoff; it also revises the external PR-description draft. PM, Reviewer, root orchestrator, and non-RAG prompts remain untouched.

- App Dev must discover relevant current topology, deployment/configuration, storage, network, provider, and trust boundaries and explain portfolio/caller effects. Understanding infrastructure does not permit infrastructure changes.
- Tech Lead facilitates separate BA requirements-readiness and technical-readiness decisions using existing authorized collaboration. Both decisions bind to the exact task/specification/design revision and evidence. Missing, rejected, stale, or changed-revision decisions stop handoff and trigger correction/review; unresolved product/policy choices go to the human. Unavailable collaboration is a blocker, not a fabricated approval. The orchestrator retains canonical ownership and dispatch; PM remains alignment-only. This is a bounded pre-handoff gate, not a new approval service, final acceptance, or runtime authority.
- Infra Dev records a baseline and runs relevant regressions after every discrete change, preserving sanitized per-change artifacts with candidate/change identity, environment, commands, exit/results, logs reference, and baseline comparison. Failed/unrun required checks block the next planned change; scoped correction or authorized rollback must be followed by rerun and another artifact. No end-only or aggregate pass substitutes for these receipts.

All six prompts retain the original five headings and current-checkout discovery. Public artifacts must exclude private data and machine-specific operational paths.

## Evidence and remaining gates

Historical only: the original App Dev prototype was `8acf06ac627dd9ee37e9922c2c89fae509012d40`, with review baseline `ada152e`. The previous six-role expansion was published at `237bc79c49144bdec61bf8f2171d5f3faa75e711`; its reported independent review covered expansion patch SHA-256 `d6afca619b0c697fb302eda83e140c96a1a80ff6412010b1408ce2f630cc6869`. Those checks and reviews do not certify this owner-comment correction.

Current correction: worker structural/scope/whitespace checks and role-specific reading scenarios are reported with the exact dirty-patch identity in the implementation handoff. They are documentation checks, not Cline trials, model-compliance proof, or application regression results. Parent-led exact-candidate independent review of the revised prompts and quiz remains pending; corrections require re-review. Human Cline trials remain unrun. Owner quiz/design review, human final review, applicable integration verification, and staging merge remain pending. Publication, task acceptance, deployment, and loaded-index state remain separate; no other-project or profile rollout is authorized.
