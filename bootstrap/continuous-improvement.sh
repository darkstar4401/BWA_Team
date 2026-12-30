#!/usr/bin/env bash
# Read-only evidence helper for the existing BWA reporting cycle (RB01 #665).
# No Hermes calls, installation, state files, scheduling, sends or tracker writes.
set -euo pipefail
if (( $# != 0 )) && ! [[ $# == 4 && $1 == --observation ]]; then
  echo 'Usage: bash continuous-improvement.sh [--observation RUN_ID SCHEDULED_AT REPORT]' >&2
  exit 64
fi
exec python3 -I -B - "$@" <<'PY'
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# This is the independently reviewed prompt, not a hash of the whole job.
JOB = "aba7bb5e33ae"
NAME = "bwa-daily-deployment-health"
REVIEWED = "b2feaeb2448eb976ec2c64d291ea833ed51b5cf8da7984297bf3a1176f418ad4"
BASE_RUN = "32241b3430d5452f8e50cb47931c79d9"
FIRST = datetime(2026, 12, 31, 14, tzinfo=timezone.utc)
NOW = datetime.now(timezone.utc)
HOME = Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")
HEALTH = Path("reports/bwa-routine/health")
BUNDLE = Path("reports") / ("ci-loop-" + JOB)
issues = []
result = {"board": "bwa-rb01", "tracker": "t_c48e5985", "job_id": JOB,
          "reviewed_prompt_sha256": REVIEWED, "issues": issues,
          "scope": "local evidence only", "delivery": "unverified", "disposition": "unverified"}


def read(relative):
    # Only regular files under this home. Avoid leaking even error text from private files.
    path = HOME
    if relative.is_absolute() or ".." in relative.parts:
        return None
    try:
        for part in relative.parts:
            path /= part
            if path.is_symlink():
                return None
        if path.is_file():
            return path.read_bytes() or None
    except (OSError, ValueError):
        pass
    return None


def digest(data):
    return hashlib.sha256(data).hexdigest() if data else None


def daily(instant):
    local = instant.astimezone(ZoneInfo("America/Chicago"))
    if (local.hour, local.minute, local.second, local.microsecond) != (8, 0, 0, 0):
        raise ValueError
    return local


def check_job():
    try:
        jobs = json.loads(read(Path("cron/jobs.json")) or b"null")
        if isinstance(jobs, dict):
            jobs = jobs.get("jobs")
        if not isinstance(jobs, list) or not all(isinstance(j, dict) for j in jobs):
            raise ValueError
    except (ValueError, RecursionError):
        issues.append("job_store_unavailable_or_invalid")
        return
    matches = [j for j in jobs if j.get("id") == JOB or j.get("name") == NAME]
    if len(matches) != 1 or matches[0].get("id") != JOB or matches[0].get("name") != NAME:
        issues.append("missing_or_ambiguous_job")
        return
    job = matches[0]
    result["setup_files_present"]["watcher_record"] = any(j.get("name") == "bwa-board-health" for j in jobs)
    # Scheduler book-keeping advances normally. Check the stable part of the
    # recorded preimage and let the owner reconcile other fields privately.
    try:
        before = json.loads(read(BUNDLE / "before.json") or b"null")
        if not isinstance(before, dict) or before.get("id") != JOB:
            raise ValueError
        stable = ("name", "timezone", "enabled", "deliver", "failure_deliver", "schedule",
                  "model", "provider", "workdir", "tools")
        if any(before.get(key) != job.get(key) for key in stable):
            issues.append("check_changes_beyond_prompt")
    except (ValueError, RecursionError):
        issues.append("check_job_preimage")
    schedule = job.get("schedule")
    if not isinstance(schedule, dict) or schedule.get("expr") != "0 8 * * *" or job.get("timezone") != "America/Chicago":
        issues.append("check_schedule")
    if job.get("enabled") is not True or job.get("paused") or job.get("state") == "paused":
        issues.append("check_enabled_state")
    route = job.get("deliver")
    if not isinstance(route, str) or not route.strip() or route != job.get("failure_deliver"):
        issues.append("check_normal_and_failure_routes")
    # A matching pair of settings cannot establish the intended room or actual delivery.
    raw = job.get("prompt")
    if not isinstance(raw, str) or digest(raw.encode("utf-8", "surrogatepass")) != REVIEWED:
        issues.append("job_prompt_differs_from_review")
    try:
        stamp = datetime.fromisoformat(str(job.get("next_run_at")).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError
        daily(stamp)
        if stamp < FIRST or stamp <= NOW:
            issues.append("reconcile_last_and_next_run")
        result["next_run_utc"] = stamp.astimezone(timezone.utc).isoformat()
    except (ValueError, OverflowError, ZoneInfoNotFoundError):
        issues.append("check_next_run")


def inspect_report(run, instant, report):
    # Inputs come from the agent's private ledger readback. They are leads, never receipts.
    if not re.fullmatch("[0-9a-f]{32}", run) or run == BASE_RUN:
        raise ValueError
    scheduled = datetime.fromisoformat(instant.replace("Z", "+00:00"))
    if scheduled.tzinfo is None:
        raise ValueError
    scheduled = scheduled.astimezone(timezone.utc)
    if not FIRST <= scheduled <= NOW:
        raise ValueError
    local = daily(scheduled)
    path = Path(report)
    if path.is_absolute():
        path = path.relative_to(HOME)
    folder, name = path.relative_to(HEALTH).parts
    if name != "scorecard.md" or not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", folder):
        raise ValueError
    generated = datetime.strptime(folder, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    tomorrow = (local + timedelta(days=1)).astimezone(timezone.utc)
    if not scheduled <= generated < tomorrow or generated > NOW:
        raise ValueError
    data = read(path)
    if not data or data.strip() in (b"", b"SILENT") or digest(data) == result["baseline_scorecard_sha256"]:
        raise ValueError
    result["candidate_report"] = {"run_id_supplied": run, "scheduled_utc": scheduled.isoformat(),
                                  "sha256": digest(data), "execution_binding": "requires native receipt"}


try:
    if not HOME.is_absolute() or "profiles" in HOME.resolve().parts:
        raise ValueError
except (ValueError, RuntimeError, OSError):
    issues.append("verify_default_home")
else:
    # Setup observations are advisory. Profile migration is independent of the reporting job.
    result["setup_files_present"] = {
        "default_config": (HOME / "config.yaml").is_file(),
        "rb01_database": (HOME / "kanban/boards/bwa-rb01/kanban.db").is_file(),
        "project_instructions": (HOME / "profiles/datatradr-bwa/SOUL.md").is_file(),
        "project_config": (HOME / "profiles/datatradr-bwa/config.yaml").is_file(),
        "legacy_profile_directory": any((HOME / "profiles" / role).is_dir() for role in
                                        ("datatradr-dashboard", "datatradr-newsletter-backend")),
    }
    check_job()
    baseline = read(HEALTH / "20261230T140024Z/scorecard.md")
    result["baseline_scorecard_sha256"] = digest(baseline)
    if not baseline or not baseline.strip():
        issues.append("check_original_scorecard")
    for name in ("installed-prompt.txt", "installation-receipt.json",
                 "renewed-independent-installed-review-reviewerA.md"):
        data = read(BUNDLE / name)
        if not data or not data.strip():
            issues.append("missing_" + name)
        elif name == "installation-receipt.json":
            try:
                receipt = json.loads(data)
                if not isinstance(receipt, dict) or not receipt:
                    raise ValueError
                if receipt.get("job_id", receipt.get("id")) != JOB or receipt.get("prompt_sha256") != REVIEWED:
                    issues.append("check_installation_binding")
            except (ValueError, RecursionError):
                issues.append("invalid_installation_receipt")
        elif name == "installed-prompt.txt" and digest(data) != REVIEWED:
            issues.append("saved_prompt_differs_from_review")
        elif name.endswith(".md"):
            # A matching marker only locates a verdict. The owner must open the review.
            if REVIEWED.encode() not in data or not re.search(rb"\bAPPROVE\b", data) or b"REQUEST_CHANGES" in data:
                issues.append("check_review_binding")
    if sys.argv[1:]:
        try:
            inspect_report(*sys.argv[2:])
        except (ValueError, OverflowError, ZoneInfoNotFoundError):
            issues.append("check_run_time_or_report")
result["manual_checks"] = ["review verdict and receipt contents", "live owner and schedule",
                           "executed prompt and ingestion", "native and addressed V3 receipts",
                           "comparison, decision and follow-through"]
result["inspection"] = "needs_review" if issues else "matched"
print(json.dumps(result, indent=2))
sys.exit(2 if issues else 0)
PY
