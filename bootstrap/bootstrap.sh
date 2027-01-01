#!/usr/bin/env bash
# BWA Team first-run initializer and scoped operator entry points.
#
# Provisions, on a blank client with Hermes installed:
#   1. one BWA QA profile for Dashboard and Backend, with shared and project guidance in SOUL.md
#   2. the Kanban board and gateway tuning (auto_decompose off, 2-lane WIP, 60s dispatch)
#   3. continuous monitoring: a standing board-health tracker card + an hourly watcher cron
#   4. the 4-hourly Kanban board snapshot into this repo (kanban/board-state branch + system cron)
#
# NOT automated (operator-owned): per-profile model/provider + credentials, and
# delivering an epic via PROMPTS.md. See bootstrap/README.md.

set -euo pipefail

# Existing installs must never fall through to the modifying first-run path.
case "${1-}" in
  --continuous-improvement)
    shift
    exec bash "$(dirname "${BASH_SOURCE[0]}")/continuous-improvement.sh" "$@"
    ;;
  --agent-prompt)
    [[ $# == 1 ]] || exit 64
    exec cat "$(dirname "${BASH_SOURCE[0]}")/continuous-improvement.md"
    ;;
  --nightly-debt-only) ;; # existing, separate opt-in below
  *)
    if [[ $# != 0 ]]; then
      echo 'Usage: bash bootstrap/bootstrap.sh [--agent-prompt | --continuous-improvement [--observation RUN_ID SCHEDULED_AT REPORT] | --nightly-debt-only ...]' >&2
      echo 'No arguments provisions a fresh client and changes settings and schedules.' >&2
      [[ $# == 1 && ( $1 == --help || $1 == -h ) ]] && exit 0
      exit 64
    fi
    ;;
esac

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
BWA_TEAM_DIR="${BWA_TEAM_DIR:-$HOME/workspace/BWA_Team}"
SNAP_DIR="$BWA_TEAM_DIR-kanban-snapshots"
SNAP_BRANCH="kanban/board-state"
BWA_ORIGIN="https://github.com/darkstar4401/BWA_Team.git"

say()  { printf '\n[bootstrap] %s\n' "$*"; }
warn() { printf '[bootstrap] WARN: %s\n' "$*" >&2; }

# Optional, scoped cron provisioning. Never run the whole bootstrap for a reload.
install_nightly_debt() {
  "${BWA_HERMES_PYTHON:?Set BWA_HERMES_PYTHON to the existing Hermes Python}" \
    "$(dirname "${BASH_SOURCE[0]}")/nightly_debt.py" "$@"
}
if [[ "${1:-}" == "--nightly-debt-only" ]]; then
  shift
  install_nightly_debt "$@"
  exit $?
fi

# ---------------------------------------------------------------- 0. preflight
for cmd in hermes git python3; do
  command -v "$cmd" >/dev/null || { echo "missing command: $cmd" >&2; exit 1; }
done

if ! existing_profiles="$(hermes profile list)"; then
  warn "cannot verify installed profiles — check Hermes before bootstrap"
  exit 1
fi
for legacy in datatradr-dashboard datatradr-newsletter-backend; do
  if [[ -d "$HERMES_HOME/profiles/$legacy" ]] ||
      awk -v name="$legacy" '$1 == name { found=1 } END { exit !found }' <<< "$existing_profiles"; then
    warn "found $legacy — operator migration required before project bootstrap (bootstrap/README.md)"
    exit 1
  fi
done

if [ ! -d "$BWA_TEAM_DIR/.git" ]; then
  say "cloning BWA_Team into $BWA_TEAM_DIR"
  mkdir -p "$(dirname "$BWA_TEAM_DIR")"
  git clone "$BWA_ORIGIN" "$BWA_TEAM_DIR"
fi
git -C "$BWA_TEAM_DIR" fetch origin main --quiet
BWA_SHA="$(git -C "$BWA_TEAM_DIR" rev-parse HEAD)"
say "BWA_Team at $BWA_SHA"

# ---------------------------------------------------- 1. single QA profile
# A first-run initializer must never take over an existing writer's assignment.
for policy in roles/REPOSITORY_AGENT.md roles/datatradr-bwa/AGENTS.md; do
  if [[ ! -s "$BWA_TEAM_DIR/$policy" ]]; then
    warn "missing $policy at $BWA_SHA — check the Team revision before installing"
    exit 1
  fi
done
install_soul() { # profile role_dir
  local profile="$1" role_dir="$2"
  local pdir="$HERMES_HOME/profiles/$profile"
  mkdir -p "$pdir"
  {
    echo "# Installed from BWA_Team $BWA_SHA: $role_dir/AGENTS.md preceded by the shared project instructions."
    echo
    cat "$BWA_TEAM_DIR/roles/REPOSITORY_AGENT.md"
    echo
    echo "---"
    echo
    cat "$BWA_TEAM_DIR/$role_dir/AGENTS.md"
  } > "$pdir/SOUL.md.new"
  if cmp -s "$pdir/SOUL.md.new" "$pdir/SOUL.md" 2>/dev/null; then
    rm -f "$pdir/SOUL.md.new"; say "$profile: SOUL.md already current"
  else
    [ -f "$pdir/SOUL.md" ] && cp "$pdir/SOUL.md" "$pdir/SOUL.md.bak"
    mv "$pdir/SOUL.md.new" "$pdir/SOUL.md"
    say "$profile: SOUL.md installed (pinned $BWA_SHA)"
  fi
}

profile_exists() { awk -v name="$1" '$1 == name { found=1 } END { exit !found }' <<< "$existing_profiles"; }

ensure_profile() { # profile role_dir description
  local profile="$1" role_dir="$2" desc="$3"
  if profile_exists "$profile"; then
    say "$profile: exists"
  else
    hermes profile create "$profile" --description "$desc"
    say "$profile: created"
  fi
  install_soul "$profile" "$role_dir"
  if ! grep -qE 'model|provider' "$HERMES_HOME/profiles/$profile/config.yaml" 2>/dev/null; then
    warn "$profile has no model config — run: hermes -p $profile model"
  fi
}

ensure_profile datatradr-bwa \
  roles/datatradr-bwa \
  "BWA independent QA and operational reviewer for BWA_Stock_Dashboard and Newsletter_Backend"

# --------------------------------------------------------------- 2. kanban board
if ! hermes kanban boards 2>/dev/null | grep -q "default"; then
  hermes kanban init || true
  say "kanban board initialized"
else
  say "kanban board present"
fi

python3 - "$HERMES_HOME/config.yaml" <<'PY'
import pathlib, shutil, sys, yaml
p = pathlib.Path(sys.argv[1])
cfg = yaml.safe_load(p.read_text()) if p.exists() else {}
kanban = cfg.setdefault("kanban", {})
changed = []
for key, want in (("auto_decompose", False),
                  ("max_in_progress_per_profile", 2),
                  ("dispatch_interval_seconds", 60)):
    if kanban.get(key) != want:
        kanban[key] = want
        changed.append(f"{key}={want}")
if changed:
    if p.exists():
        shutil.copy2(p, str(p) + ".bak")
    p.write_text(yaml.safe_dump(cfg, sort_keys=False))
    print("[bootstrap] gateway config set:", ", ".join(changed))
else:
    print("[bootstrap] gateway config already current")
PY

# ------------------------------------------------------ 3. continuous monitoring
if hermes kanban list --json 2>/dev/null | python3 -c '
import json, sys
rows = json.load(sys.stdin)
rows = rows if isinstance(rows, list) else rows.get("tasks", rows.get("rows", []))
sys.exit(0 if any("BWA standing board-health" in (r.get("title") or "") for r in rows) else 1)'; then
  say "standing board-health tracker card present"
else
  hermes kanban create "BWA standing board-health and continuous-delivery tracker" \
    --idempotency-key bwa-standing-board-health \
    --assignee default \
    --initial-status blocked \
    --body-file - <<'EOF'
- **Deliverable:** Continuous board-health and delivery metrics, maintained on this card by the watcher cron.
- **Ready when:** For each cycle, the watcher can identify this tracker and read the target board. If either is unavailable, report the missing prerequisite and retry on the next scheduled cycle. Keep this card blocked and non-dispatching.
- **Done when:** Each watcher cycle appends one dated health comment with verified board counts and anomalies; recurring — closes one cycle only, explicit retirement criteria required to close permanently.
- **Description:** The operator needs continuous visibility into board state, stalled work and delivery progress without asking.
- **Acceptance:** Verified counts and anomalies only; no unverified claims; no status changes or dispatch from this card.
- **Dev notes:** Hourly watcher cron `bwa-board-health` on the default profile; 4-hourly board snapshots on the `kanban/board-state` branch of BWA_Team; use the eight-field ticket standard in DELIVERY_MODEL.md.
- **RED:** N/A — monitoring card; baseline is the first watcher comment.
- **GREEN:** Every watcher run appends one dated comment with counts; any missed cycle is reported in the next one.
EOF
  say "standing board-health tracker card created (blocked, non-dispatching)"
fi

if hermes cron list 2>/dev/null | grep -q 'bwa-board-health'; then
  say "watcher cron present"
else
  hermes -p default cron create 'every 1h' \
    'You are the BWA board-health watcher. Read the Kanban board (hermes kanban boards; hermes kanban list --json), count tasks by status, list blocked or failed runs and any card whose heartbeat is stale, and append one dated health comment to the standing tracker card (title begins "BWA standing board-health"). Verified facts only — no status changes, no dispatch, no edits. If the board is unchanged and healthy, one line is enough.' \
    --name bwa-board-health --deliver local
  say "watcher cron created (hourly, default profile)"
fi

# --------------------------------------------------------- 4. board snapshots
git -C "$BWA_TEAM_DIR" fetch origin --quiet
if git -C "$BWA_TEAM_DIR" show-ref --verify --quiet "refs/remotes/origin/$SNAP_BRANCH"; then
  if [ ! -d "$SNAP_DIR/.git" ]; then
    git -C "$BWA_TEAM_DIR" worktree add "$SNAP_DIR" "$SNAP_BRANCH" 2>/dev/null \
      || git -C "$BWA_TEAM_DIR" worktree add "$SNAP_DIR" -b "$SNAP_BRANCH" "origin/$SNAP_BRANCH"
    say "snapshot worktree at $SNAP_DIR ($SNAP_BRANCH)"
  else
    git -C "$SNAP_DIR" pull --ff-only origin "$SNAP_BRANCH" --quiet || true
    say "snapshot worktree present"
  fi
else
  git -C "$BWA_TEAM_DIR" worktree add "$SNAP_DIR" -b "$SNAP_BRANCH" origin/main 2>/dev/null || true
  say "snapshot worktree created on new $SNAP_BRANCH from origin/main"
fi
if [ -f "$SNAP_DIR/scripts/kanban_snapshot.py" ]; then
  mkdir -p "$HERMES_HOME/logs"
  if crontab -l 2>/dev/null | grep -q kanban_snapshot.py; then
    say "snapshot cron present"
  else
    (crontab -l 2>/dev/null; echo "26 */4 * * * /usr/bin/python3 $SNAP_DIR/scripts/kanban_snapshot.py >> $HERMES_HOME/logs/kanban-snapshot.log 2>&1") | crontab -
    say "snapshot cron installed (26 */4 * * *)"
  fi
else
  warn "scripts/kanban_snapshot.py not on $SNAP_BRANCH — snapshot cron skipped"
fi

# ------------------------------------------------------- 5. nightly debt (opt-in)
if [[ "${BWA_INSTALL_NIGHTLY_SWEEPER:-0}" == "1" ]]; then
  install_nightly_debt \
    --backend "${BWA_BACKEND_DIR:?Set verified Backend root}" \
    --dashboard "${BWA_DASHBOARD_DIR:?Set verified Dashboard root}" \
    --state-dir "${BWA_DEBT_STATE_DIR:?Set external register root}" \
    --timezone "${BWA_DEBT_TIMEZONE:?Set explicit local IANA timezone}" \
    --hermes-home "$HERMES_HOME" --python "$BWA_HERMES_PYTHON"
fi

# ------------------------------------------------------------------- 6. summary
say "bootstrap complete"
hermes profile list | grep datatradr- || true
hermes kanban boards
cat <<EOF

Next (operator-owned):
  1. Configure the QA profile with hermes -p datatradr-bwa model
  2. Clone the application repositories (BWA_Stock_Dashboard, Newsletter_Backend).
  3. Verify both toolsets and independent review before assigning one BWA epic per PROMPTS.md.
Board snapshots land on $SNAP_BRANCH every 4 hours; the watcher reports hourly.
EOF
