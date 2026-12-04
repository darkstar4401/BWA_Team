# Hybrid Agent-Human Kanban Workflow

The owner adopted the BWA_RAG hybrid workflow for BWA_Team. This repository-local protocol preserves its ownership and gates while applying them to public role documentation.

## Ownership and phases

1. **Human triage and scope:** The human supplies the objective, observed problem, and authorization boundaries. The human owns final review, applicable local integration verification, and merge into staging unless explicitly delegated.
2. **Orchestrator research and tracking:** Inspect repository instructions, handoff, source evidence, and existing canonical cards before creating tasks. Record developer notes, acceptance criteria, constraints, target branch, and tests. Distinguish reusable existing coverage from missing coverage; existence is not a passing result.
3. **Isolated implementation:** Workers implement only the assigned scope in dedicated Git worktrees. Serialize overlapping files. Preserve unrelated work. Run relevant checks and record actual outcomes.
4. **Agent quality gate:** Review the exact candidate for scope, minimality, readability, security, compatibility, and every acceptance criterion. Return specific failures for correction. Obtain independent review and prepare a PR targeting staging with actual agent-verification evidence and explicit remaining human gates.
5. **Human final gate:** The human trials the prompt where applicable, performs final review and applicable integration verification, and approves and merges into staging. Source publication and agent checks do not establish acceptance, deployment, or ingestion.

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
