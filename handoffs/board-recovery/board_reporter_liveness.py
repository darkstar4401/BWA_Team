#!/usr/bin/env python3
"""Existing receipt-liveness watcher, adapted for bwa-rb01 exceptions.

Versioned from the installed datatradr-pm script (002d7666b611dc6d3b53c710e80bb1e927dfb3b3023da24793269b17f1e13d22).
Only local receipt reads and an atomic suppression checkpoint; no board access,
network, task recovery or delivery. Scheduler owns delivery. Healthy runs are
silent. Missing, inaccessible, failed, invalid or stale observations are normal
addressed exceptions, not scheduler failure notices (which cannot wake a room).
"""
import json
import os
import re
import sys
import time
from pathlib import Path

DEFAULT_DIR = "/home/bwa/workspace/BWA_Team/handoffs/board-recovery/bwa-rb01"
PREFIX = "@datatradr-pm — board-reporter liveness (bwa-rb01):"
MAX_AGE_MIN = 330
RECEIPT_NAME = re.compile(r"\d{8}T\d{6}\.\d{6}Z\.txt")
SUCCESS_MARKER = "Observer: completed; board: bwa-rb01."


def observe(directory):
    """Return verdict and safe detail; a fresh failure is never healthy."""
    try:
        with os.scandir(directory) as entries:
            names = [e.name for e in entries if RECEIPT_NAME.fullmatch(e.name)]
        if not names:
            return "MISSING", "no timestamped observation receipt"
        # UTC receipt names preserve publication order, unlike touched mtimes.
        newest = directory / max(names)
        age_seconds = time.time() - newest.stat().st_mtime
        text = newest.read_text(encoding="utf-8")
        if text.startswith("Board read incomplete"):
            return "FAILED", "latest observer read failed; take no action"
        if SUCCESS_MARKER not in text.splitlines()[:2] or age_seconds < 0:
            return "INVALID", "wrong-scope, malformed or future-dated receipt"
        if age_seconds > MAX_AGE_MIN * 60:
            return "STALE", f"latest observation {newest.name}; age {int(age_seconds / 60)}m"
        return "OK", newest.name
    except FileNotFoundError:
        return "MISSING", "observation receipt directory or file missing"
    except (OSError, UnicodeError):
        return "UNREADABLE", "observation receipt unavailable; health unknown"


def main():
    directory = Path(os.getenv("RECEIPTS_DIR", DEFAULT_DIR)).expanduser().resolve()
    # Outside the receipt directory so a missing directory can still be reported.
    state_path = Path(os.getenv("WATCHER_STATE", str(directory.parent / "bwa-rb01-watcher.json")))
    verdict, detail = observe(directory)
    previous = None
    try:
        previous = json.loads(state_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        pass
    except (ValueError, UnicodeError):
        pass  # unknown suppression baseline, never infer a prior acknowledgment
    except OSError:
        # Suppression state cannot be read: do not overwrite inaccessible evidence.
        raise
    state = {"source": str(directory), "verdict": verdict}
    state_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = state_path.with_name(state_path.name + ".tmp")
    temporary.write_text(json.dumps(state, sort_keys=True) + "\n", encoding="utf-8")
    if verdict != "OK" and state != previous:
        print(f"{PREFIX} {verdict} — {detail}. "
              "Observation only; delivery, response, action and outcome unverified. "
              "Verify the reporter within existing authority; no automatic recovery.",
              flush=True)
    # Do not suppress a signal that could not reach stdout. This checkpoint
    # records emission, never room delivery; native cron owns delivery retries.
    temporary.replace(state_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
