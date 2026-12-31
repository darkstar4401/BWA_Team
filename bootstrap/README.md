# BWA Team bootstrap

`bootstrap.sh` is the first-run initializer for a **blank client that already
has Hermes installed**. Repeat runs check for existing resources. For legacy installations,
read [migration guidance](#existing-installations-and-rollback) first.

| # | Component | Source |
|---|---|---|
| 1 | One BWA project owner and implementer, `datatradr-bwa`. Its SOUL.md combines `roles/REPOSITORY_AGENT.md` and `roles/datatradr-bwa/AGENTS.md` at the checked-out revision. | [Roster](../README.md#roster) |
| 2 | The Kanban board plus gateway tuning: `auto_decompose=false`, `max_in_progress_per_profile=2`, `dispatch_interval_seconds=60` | operating standard |
| 3 | Continuous monitoring: the standing `BWA standing board-health and continuous-delivery tracker` card (blocked, non-dispatching, [eight-field standard](../DELIVERY_MODEL.md#kanban-ticket-standard)) and the hourly `bwa-board-health` watcher cron on the default profile | routine metrics monitoring |
| 4 | The 4-hourly Kanban board snapshot into this repo on `kanban/board-state` (worktree + system cron `26 */4 * * *`), commit-only-on-change, secret-scan-before-commit, never touching `main` or PR branches | shared-context tracking |

## Existing BWA reporting cycle

**Check the revision first.** Older copies of `bootstrap.sh` can ignore an unfamiliar flag and start provisioning. Use the direct helper below. Do not pass new flags to an older installer.

Give the [agent prompt](continuous-improvement.md) to the current cycle owner in Hermes. It resumes the reporting correction on `bwa-rb01 / t_c48e5985`, checks the existing installation, follows the ordinary Default job through real delivery to BWA Team V3 and requires a measured decision and verified action. Use the same assignment after a wait. The agent owns follow-through.

```bash
# Print the assignment for the agent. This does not submit a job.
cat bootstrap/continuous-improvement.md

# Inspect local evidence on the authorized Default host.
bash bootstrap/continuous-improvement.sh
```

In this revision, `bash bootstrap/bootstrap.sh --agent-prompt` and `bash bootstrap/bootstrap.sh --continuous-improvement` are the equivalent shortcuts. Both exit before provisioning, including the opt-in nightly installer. The separate [shell helper](continuous-improvement.sh) also runs directly with Bash and Python 3.9+ with Chicago timezone data. It reads the current Default Hermes home, reports selected presence flags and checks job identity, schedule, enabled state, equal delivery settings, stable preimage fields and the exact reviewed prompt pin. It looks for a receipt with `job_id` or `id` plus `prompt_sha256`. Reconcile other receipt formats privately. It never prints prompts, recipients, raw receipts or board contents. Ownership, actual skill loading, destination identity, review and receipt contents require the agent's independent readback. A legacy install can continue this cycle without a profile transfer.

For a later ordinary report, use the prompt's optional `--observation RUN_ID SCHEDULED_AT REPORT` check. This bounds the report to the supplied Chicago schedule slot, rejects the baseline execution, duplicate baseline content and a bare `SILENT` marker, and hashes the private scorecard. It recognizes the recorded 32-hex execution format and `reports/bwa-routine/health/YYYYMMDDTHHMMSSZ/scorecard.md`. Other layouts require direct verification. The CLI cannot prove a supplied ID produced a file. Confirm that binding from the execution and delivery ledgers.

- Exit 0 means the local checks matched. The helper never declares cycle completion.
- Exit 2 means evidence needs reconciliation. A newer approved pin, missing Default access or a new layout calls for inspection, never an automatic reinstall.
- Exit 64 means invalid arguments. Unknown flags cannot fall back to provisioning.

The helper has no Hermes API client, scheduler, state store or delivery action. An ordinary quiet run may legitimately suppress a daily report. The owner follows later receipts through the existing notification path. Never fire a live job to test setup. Keep old evidence, access restrictions and protected holds intact.

Run the two isolated suites from the Team root with Python and PyYAML.

```bash
python3 -B -m unittest discover -s bootstrap -p test_project_bootstrap.py
python3 -B -m unittest discover -s bootstrap -p test_continuous_improvement.py
```

## Existing installations and rollback

Full bootstrap targets a blank Hermes client or a repeat of the project setup.
If either legacy application profile is present, it exits before changing profiles,
Kanban, configuration or schedules. The scoped nightly-only entry point stays separate.
A Team merge neither migrates the running instance nor rewrites an existing tracker.

1. For a separately authorized migration, record the actual loaded policy, roster,
   routing, active claims, reservations, both worktrees, pending review, holds and
   rollback settings. Preserve unrelated jobs, approved recipients and credentials.
2. Validate the project profile from reviewed source in isolation. Verify both sets
   of skills and application checks, an independent reviewer, and resume after
   interruption. Keep existing assignments with their writer until a handoff is authorized.
3. Apply [writer continuity](../HYBRID_AGENT_KANBAN_WORKFLOW.md#writer-continuity)
   once per authorized project transition. Pause affected launches, verify stopped
   writers and saved work, then reconcile claims, obsolete reservations, existing
   cards and routes together. Verify one executor before resuming. Do not wait for
   a retired profile to reply. Never run full bootstrap as a migration or delete a
   legacy profile to bypass this check.
   bypass this check.
4. If the new route fails, pause affected launches, save and release the new writer
   safely, restore the verified prior configuration and routing, and recheck ownership.

Run `python3 -m unittest discover -s bootstrap -p 'test_project_bootstrap.py'`
from the Team root with PyYAML available for isolated regression checks.

## Nightly technical-debt sweeper (source first, opt-in)

The complete [master policy](nightly-debt/prompt.md) covers both application
repositories, SAFE_PR (at most one PR per repository per local night), mandatory
memory-bank assessment, evidence, immutable measured baseline, stable finding IDs,
30-day detailed-run retention and compact permanent history. Historical audit
numbers are not seeded: missing history is N/A. All generated state stays outside
**all** Git repositories, including Team. The policy drives the agent; metrics,
retention, PR limits and Kanban reconciliation are not deterministic enforcement
by the installer. No application cleanup is performed by bootstrap.

`nightly_debt.py` installs one **paused** native Hermes cron job named
`bwa-nightly-tech-debt`, schedule `0 2 * * *`, explicit IANA timezone, no catch-up,
local delivery. The native gateway/ticker owns recurrence; no OS cron or second
scheduler is added. Local timezone is an explicit operator choice, e.g.
`America/Chicago` (DST-aware, not fixed CST). Native cron determines DST skipped
or repeated wall-clock occurrences; missed runs are not backfilled. At launch the
runner freezes the calendar-date night identifier in the configured zone and
passes it to publication deduplication, branch names and register/report keys.

After the governing PR is merged, verify its merge revision in fetched
`origin/main`, use a clean merged Team checkout and run **only** this stage:

```bash
BWA_HERMES_PYTHON=/absolute/path/to/existing/hermes/python \
  bash bootstrap/bootstrap.sh --nightly-debt-only \
  --python /absolute/path/to/existing/hermes/python \
  --backend /absolute/path/to/Newsletter_Backend \
  --dashboard /absolute/path/to/BWA_Stock_Dashboard \
  --state-dir "$HOME/.hermes/tech-debt-sweeper" \
  --timezone America/Chicago
```

Use the installed Hermes interpreter with its existing dependencies, not an
application venv; preserve its symlink path (resolving it loses the venv). An
existing Linux systemd user manager and `systemd-run`/`systemctl` are required for
crash-independent local supervision. No dependencies are installed. Both application paths must
resolve to repository roots with the expected GitHub origins; the prompt fetches
and verifies staging before edits, never silently uses a stale primary checkout.
Installer verifies clean merged bootstrap source itself and refuses profile homes.
For a separately authorized blank-client **whole** bootstrap, the optional fifth
stage is selected by `BWA_INSTALL_NIGHTLY_SWEEPER=1` with `BWA_HERMES_PYTHON`,
`BWA_BACKEND_DIR`, `BWA_DASHBOARD_DIR`, `BWA_DEBT_STATE_DIR`, and
`BWA_DEBT_TIMEZONE`. Default bootstrap does not install this job.

Installation copies a content-addressed prompt/config/runner bundle and the six
required governing Team documents under the
default home's `scripts/bwa-nightly-tech-debt/`. Policy bytes participate in its
digest. Both executable/prompt payloads and governing policies are read using
`git show SOURCE_SHA:path`, never from mutable working-tree files (including
changes hidden by index flags). Runtime reads bundled policies. It uses supported `hermes cron
create` options and reads `cron/jobs.json` for structured verification because
this installed CLI has no JSON list flag. It never writes that store directly.
Exact repeats preserve job ID and enabled/paused state. Duplicate names, changed
configuration, missing bundles or drift fail closed: reconcile the exact job ID
manually, never create a second job or overwrite an existing one silently. An
uncertain create failure retains the bundle and any paused job; rerun only after
readback. Upgrades require an operator-scoped pause/reconciliation, not automatic
editing of a running schedule. Unrelated jobs and profiles remain untouched.

The installed config pins canonical board `bwa-rb01`. Before starting an agent,
the runner reads existing board metadata and opens its database read-only; it
never initializes or repairs a board. Missing, archived or unverified access
produces only a BLOCKED read-only preflight report, with no agent/application
work. A verified worker also pins the board environment; the prompt requires
`hermes kanban --board bwa-rb01` on every operation and renewed reconciliation
before application writes. Mutable current-board selection is never authority.

### Runtime supervision and limits

Hermes native cron's agent watchdog is **inactivity**, not a 45-minute wall-clock
limit. Its script timeout is a separate global setting (normally 3600 seconds),
not a supported per-job budget. A pre-run script's lock would end before the agent.
Therefore the native **no-agent** job runs a thin local supervisor, which invokes
the supported `run_agent.AIAgent` Python API in its own child process. It does not
launch `hermes chat`: a CLI frontend may hand work to the gateway, where killing
that frontend would not stop the agent. Model/provider are resolved from the
existing default profile at runtime; no settings or credentials are changed.

Linux `flock` covers the complete run; a persistent `interrupted.json` marker
fences retries after timeout, failure or supervisor crash. An existing systemd
user manager owns each run as a unique **transient service** (not a timer):
`RuntimeMaxSec=2695`, `TimeoutStopSec=3`, `KillMode=control-group`. It terminates
the whole cgroup if the inner supervisor dies, and independently enforces the
wall-clock cap independently. A Linux pidfd watcher binds the service main
process to the exact launcher's process identity: native SIGKILL cancellation
or launcher death exits the service, which stops its entire cgroup. This does not
depend on the killed launcher's signal handler. Linux `os.pidfd_open` support is
required; failure prevents worker startup. No persistent units or timers are installed;
`--collect` releases the transient unit after exit. A Linux subreaper also tracks
and kills owned descendants, including setsid grandchildren, before lock release.
Worker execution is capped at 2680 seconds, with twenty seconds reserved inside the
45-minute envelope; the agent's 2400-second cooperative budget is only a wrap-up
aid. A shorter native script timeout/cancellation can stop it earlier. Installer
and runs use separate locks. Never delete an interruption marker just to retry:
first verify no worker/descendant remains, reconcile partial state, unpublished
worktrees and uncertain GitHub writes, preserve the receipt, then explicitly
clear the marker under the run lock.

This is local process supervision, **not** a sandbox, transactional rollback or
remote cancellation guarantee. It cannot undo an already accepted GitHub request,
stop a remote service, or bound an uninterruptible kernel task. Remote terminal
backends/ACP agents and approvals-off settings are rejected; delegation, browser,
code execution and cron tools are excluded.
The worker uses native cron tool-policy resolution, intersects the result with
terminal/file/skills, and retains all operator `agent.disabled_toolsets`. It reads
the unique saved native job matching its content-addressed script at each startup,
including during a direct paused acceptance run. Explicit per-job empty or narrowed
`enabled_toolsets` stay restricted; absent/duplicate jobs, malformed policy and
policy-resolution errors fail closed before model startup. These internal native resolver APIs are version-sensitive: re-run the
fixture suite and paused acceptance after a Hermes upgrade. The prompt prohibits detached tools,
remote execution and supervision edits. Existing approved shell commands and file
permissions still determine authority; no `--yolo` or approval bypass is added.
A missing approval/check blocks the affected remediation. Default memory is not
loaded; application memory-bank review is explicitly mandatory in the prompt.

### Activation, verification and rollback

Source tests do **not** establish unattended model access, skill availability,
application validation, report accuracy or maintenance acceptance. After merge,
installation/readback still leaves the job paused. The operator must inspect the
actual runtime configuration, native script timeout, tool/approval access and
required skills, and authorize an initial real sweep separately. Keep recurrence
paused for that acceptance run: read back `hermes cron list --all`, then invoke
**the installed content-addressed `run.py`**, with its saved interpreter, in the
foreground (no `--worker` argument), redirecting stdout to an external owned run
receipt. For example, after resolving the exact saved paths:

```bash
"$INSTALLED_HERMES_PYTHON" "$INSTALLED_SWEEPER_RUN_PY" > "$EXTERNAL_ACCEPTANCE_REPORT"
```

This direct supervisor invocation does not call cron create/run/resume and cannot
change the saved job's enabled state. Recheck `hermes cron list --all` immediately
afterward: the exact ID must still be paused. Inspect the receipt, process exit,
external register and any `interrupted.json`; missing/blocked output is not a
pass. Do not use `hermes cron run` for a paused acceptance run: installed run-now
semantics can enable recurrence. Read the full report and register, not only
scheduler `ok`. Resume only the verified ID through
`hermes cron resume JOB_ID`, then read back `hermes cron list --all` and inspect
`hermes cron runs JOB_ID` after the first scheduled occurrence. Local output is
intentional; no Discord destination has been authorized. If delivery is later
approved, use bullet reports and reconcile the changed job configuration.

To stop recurrence use `hermes cron pause JOB_ID`; cancel an active native script
with `hermes cron cancel JOB_ID`. Cancellation is a request, not settlement proof.
The service pidfd watcher handles even native SIGKILL independently. Each admitted
service persists its exact unit/launcher identity under external `STATE/owners/`
before spawning work. No receipt is issued by a not-yet-submitted launcher:
missing admission evidence refuses settlement rather than declaring an inactive,
not-yet-created unit stopped. Cancel the native script and reconcile first.
Read the relevant receipt(s), then independently stop and verify each exact unit:

```bash
"$INSTALLED_HERMES_PYTHON" "$INSTALLED_SWEEPER_RUN_PY" --stop "$EXACT_OWNED_UNIT"
```

This command requires a matching owned receipt, requests `systemctl --user stop`,
and verifies inactive/failed state. Unknown identity or unreadable/active state
fails closed; never use a wildcard or native cancellation acknowledgment as proof.
Also reconcile the native run receipt and preserve interruption markers/evidence.
Rollback leaves the job paused and
retains registers and prior immutable bundles. Never run the entire bootstrap as
a rollback or profile reload, and never infer merge/deployment from an opened PR.

Offline tests (scratch `TMPDIR`, no scheduler tick, model or application calls):

Use the existing Hermes Python and an explicit external scratch directory:

```bash
export TMPDIR="$HOME/.hermes/cache/scratch"
mkdir -p "$TMPDIR"
PYTHONDONTWRITEBYTECODE=1 "$HERMES_PYTHON" -m unittest discover -s bootstrap/tests -v
bash -n bootstrap/bootstrap.sh
# Opt-in synthetic process fixtures through the existing local user manager;
# no agent/model, scheduler tick, recurring job, application or provider calls:
BWA_TEST_SYSTEMD=1 PYTHONDONTWRITEBYTECODE=1 "$HERMES_PYTHON" \
  -m unittest discover -s bootstrap/tests -v
```

The fixture suite exercises the real installed native cron create/store in an
isolated Hermes home as well as create/repeat/conflict/duplicate/failure readback,
full-run lock, timeout and descendant termination. It does not execute an agent.

## What is deliberately not automated

- **Model/provider and credentials per profile** — run
  `hermes -p datatradr-bwa model` for the project owner after bootstrap.
  Installed provider, fallback and access settings must be checked, not
  inferred from this repo (see README.md).
- **Epic intake** — continuous MVP delivery starts when the operator sends the
  [project epic prompt](../PROMPTS.md#deliver-or-resume-an-epic) for a
  journey; approved product outcomes live in [BOOT.md](../BOOT.md).
- **Application repositories** — clone `BWA_Stock_Dashboard` and
  `Newsletter_Backend` (both under the project owner within approved scope).
- **Protected release decisions** — merges, deployment and rollout stay with
  the operator (see [DELIVERY_MODEL.md](../DELIVERY_MODEL.md)).

## Skill availability and preload

The bootstrap installs shared and project-specific instructions; it **does not distribute custom skills or configure their preload**. The definitions require the existing skills below to be available in the executing profile. Availability, actual loading and following the guidance are separate checks. This documentation does not change installed profiles.

| Application in `datatradr-bwa` | Required skills |
| --- | --- |
| Dashboard | `bwa-frontend-operations`; `browser-automation` for browser work |
| Backend | `fastapi-backend-operations`; `newsletter-backend-codemap-docs-gate` for public API, I/O-cost or provider/library changes |

The project owner uses the [shared operation-specific skill mapping](../roles/REPOSITORY_AGENT.md#skills-first-discovery). Keep `ctx-retrieval` optional as described in [WORKSHOP.md](../WORKSHOP.md#reference-status-and-portability). See the [current roster](../README.md#roster).

Before a separately authorized installation, inventory the executing profile with `hermes --profile <profile> skills list`. Reuse the approved existing skill library, including each selected skill's references and scripts; do not author another workflow skill or broadly synchronize unrelated skills. Review name collisions and platform disablement rather than overwriting them. Preserve models, providers, credentials, tools, ownership and existing holds. A skill present in the coordinator's library is not proof it is available to a worker.

After availability is verified, `skill_view` loads relevant guidance on demand. For an explicit fresh-session preload, use the supported `-s` option, for example:

```bash
hermes --profile datatradr-bwa -s bwa-frontend-operations chat
hermes --profile datatradr-bwa -s fastapi-backend-operations chat
```

An operator can separately configure persistent preload with [`skills.auto_load`](https://hermes-agent.nousresearch.com/docs/user-guide/configuration/#auto-loading-skills-every-session). This is a profile-scoped list of existing skill names, not an installer. The following example loads guidance for both applications.

```yaml
skills:
  auto_load:
    - bwa-frontend-operations
    - fastapi-backend-operations
```

Load the remaining mapped skills when their operation applies; merge any approved configuration change without replacing unrelated settings or existing preload entries.

Auto-load resolves once per session; edits require a fresh session. Missing or disabled skills warn and are skipped, and `--ignore-rules` suppresses auto-load. Delegated children may skip automatic context loading: pass required names explicitly. Inspect actual loaded/missing startup evidence or `skill_view` calls before broad discovery; a successful startup or an `OK` response is not loading or behavioral proof. See the [Hermes skills documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/) for discovery and precedence.

Do not run the complete bootstrap to test skill loading: its other stages change board, gateway and cron state. Verify later runtime application separately through an authorized fresh session with no live board or application action; source publication alone does not establish installation or compliance.

## Fresh client usage

```bash
bash bootstrap/bootstrap.sh            # defaults: ~/workspace/BWA_Team, ~/.hermes
BWA_TEAM_DIR=/path/to/repo bash bootstrap/bootstrap.sh
```

The board snapshot mechanism documents the operator convention
`"refresh the shared Kanban"` (see `scripts/README.md` on the
`kanban/board-state` branch): it means run the snapshot script now.
