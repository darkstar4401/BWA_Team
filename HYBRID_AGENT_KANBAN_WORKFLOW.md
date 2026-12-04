# Hybrid Agent-Human Kanban Workflow

The owner adopted the BWA_RAG hybrid workflow for BWA_Team. This repository-local protocol preserves its ownership and gates while applying them to public role documentation.

## Ownership and phases

1. **Human triage and scope:** The human supplies the objective, observed problem, and authorization boundaries. The human owns final review, applicable local integration verification, and merge into staging unless explicitly delegated.
2. **Orchestrator research and tracking:** Inspect repository instructions, handoff, source evidence, and existing canonical cards before creating tasks. Record developer notes, acceptance criteria, constraints, target branch, and tests. Distinguish reusable existing coverage from missing coverage; existence is not a passing result.
3. **Readiness before worker handoff:** Within human-approved scope, BA and Tech Lead use existing authorized collaboration mechanisms to record separate requirements/technical readiness decisions for the exact canonical task/specification/design revision, including uncommitted content identity. Check acceptance-to-proof mapping, architecture/caller contracts, ownership/dependencies, privacy, test/baseline/rollback plans, and resolved policy decisions. Missing, rejected, stale, or changed-revision approval blocks App Dev/Infra Dev handoff; correct and repeat both reviews, escalating unresolved product/policy decisions to the human. Unavailable collaboration is a blocker, not permission to invent approvals. The orchestrator retains canonical task ownership and dispatch; PM stays alignment-only. This gate grants no final acceptance, merge, or runtime authority.
4. **Isolated implementation:** Workers implement only the assigned scope in dedicated Git worktrees. Serialize overlapping files. Preserve unrelated work. Run relevant checks and record actual outcomes. App Dev learns the relevant current infrastructure and caller effects but makes no infrastructure changes. Infra Dev records a pre-change baseline and regression result artifact after every discrete change before proceeding; failed/unrun required checks block the next planned change, allowing only scoped correction or authorized rollback followed by rerun and a new artifact.
5. **Agent quality gate:** Review the exact candidate for scope, minimality, readability, security, compatibility, and every acceptance criterion. Return specific failures for correction. Obtain independent review and prepare a PR targeting staging with actual agent-verification evidence and explicit remaining human gates.
6. **Human final gate:** The human trials the prompt where applicable, performs final review and applicable integration verification, and approves and merges into staging. Source publication and agent checks do not establish acceptance, deployment, or ingestion.

## Required task information

- Canonical task identity, owner, objective, worktree branch, and target branch.
- Developer notes: observed problem, supporting evidence, confirmed cause or labeled hypothesis, and scope constraints.
- Explicit acceptance criteria and compatibility/security requirements.
- Existing reusable coverage and missing checks, separately labeled.
- Exact verification commands, outcomes, revision, unresolved limits, and next owner.

## Documentation-specific checks

For role prompts, preserve the agreed five-section structure, check referenced repository-local documents, audit public-safe content, and review representative scenarios against the wording. Project references describe files to locate in an authorized target checkout; report absent files rather than inventing them.

A scenario review is a reading exercise unless an actual agent trial is run. No application or k3s execution is claimed for documentation-only changes. Application work initiated with a role prompt must follow that application's own workflow and applicable integration gates.

Keep requirements on the canonical card and concise context in the existing handoff. Do not create duplicate tracking systems, enforce unrelated application-specific examples, or roll out changes to other projects without scope approval.
