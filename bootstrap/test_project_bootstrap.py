"""Exercise the real bootstrap in a disposable home. Requires Bash and PyYAML."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
HERMES = r"""
set -eu
case "$1 $2" in
  "profile list")
    if [ -f list-failed ]; then exit 1; fi
    if [ -f extra-profile ]; then cat extra-profile; fi
    echo default
    for p in "$HERMES_HOME"/profiles/*; do
      if [ -d "$p" ]; then echo "${p##*/}"; fi
    done ;;
  "profile create")
    echo "profile $3" >> writes
    mkdir "$HERMES_HOME/profiles/$3" ;;
  "kanban boards") echo default ;;
  "kanban list")
    if [ -f tracker ]; then echo '[{"title":"BWA standing board-health tracker"}]'
    else echo '[]'; fi ;;
  "kanban create")
    echo "$*" >> writes
    cat > tracker ;;
  "cron list") if [ -f watcher ]; then echo bwa-board-health; fi ;;
  "-p default")
    [ "$3 $4" = "cron create" ] || exit 2
    echo watcher >> writes
    echo "$*" > watcher ;;
  *) echo "$*" >> unexpected; exit 2 ;;
esac
"""


class ProjectBootstrap(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.profiles = self.home / "profiles"
        self.profiles.mkdir()
        self.config = self.home / "config.yaml"
        self.config.write_text("unrelated: keep\nkanban:\n  custom: keep\n")
        team = self.home / "team"
        (team / ".git").mkdir(parents=True)
        for profile in ("datatradr-bwa", "datatradr-dashboard", "datatradr-newsletter-backend"):
            role = team / "roles" / profile
            role.mkdir(parents=True)
            (role / "AGENTS.md").write_text(f"Instructions for {profile}\n")
        (team / "roles/REPOSITORY_AGENT.md").write_text("Shared instructions\n")
        # Only the fake commands and selected local utilities are on PATH.
        for name in "awk bash cat cmp cp dirname grep mkdir mv rm".split():
            (self.home / name).symlink_to(shutil.which(name))
        (self.home / "python3").symlink_to(sys.executable)
        for name, body in {
            "hermes": HERMES,
            "git": 'if [[ "$*" == *"rev-parse HEAD"* ]]; then echo abc123; fi',
            "crontab": "echo crontab >> unexpected; exit 2",
        }.items():
            path = self.home / name
            path.write_text("#!/bin/bash\n" + body + "\n")
            path.chmod(0o700)

    def run_bootstrap(self):
        result = subprocess.run(
            ["bash", str(ROOT / "bootstrap/bootstrap.sh")], cwd=self.home,
            env={"HOME": str(self.home), "PATH": str(self.home),
                 "HERMES_HOME": str(self.home), "BWA_TEAM_DIR": str(self.home / "team")},
            capture_output=True, text=True, timeout=15,
        )
        self.assertFalse((self.home / "unexpected").exists(), result)
        return result

    def test_new_install_and_repeat(self):
        for _ in range(2):
            result = self.run_bootstrap()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([p.name for p in self.profiles.iterdir()], ["datatradr-bwa"])
        soul = (self.profiles / "datatradr-bwa/SOUL.md").read_text()
        for text in ("abc123", "Shared instructions", "Instructions for datatradr-bwa"):
            self.assertIn(text, soul)
        self.assertFalse((self.profiles / "datatradr-bwa/SOUL.md.bak").exists())
        writes = (self.home / "writes").read_text().splitlines()
        self.assertEqual(len(writes), 3, writes)
        self.assertEqual(writes[0], "profile datatradr-bwa")
        self.assertIn("--initial-status blocked", writes[1])
        self.assertEqual(writes[2], "watcher")
        tracker = (self.home / "tracker").read_text()
        template = (ROOT / "DELIVERY_MODEL.md").read_text().split(
            "### Kanban ticket standard", 1)[1].split("```markdown", 1)[1].split("```", 1)[0]
        fields = re.compile(r"^- \*\*([^:]+):\*\* \S", re.M)
        self.assertEqual(fields.findall(tracker), fields.findall(template))
        self.assertEqual(len(fields.findall(tracker)), 8)
        self.assertEqual(fields.findall(tracker)[1], "Ready when")
        cfg = yaml.safe_load(self.config.read_text())
        self.assertEqual(cfg["unrelated"], "keep")
        self.assertEqual(cfg["kanban"], {"custom": "keep", "auto_decompose": False,
                                         "max_in_progress_per_profile": 2,
                                         "dispatch_interval_seconds": 60})

    def test_restore_cached_qa_instructions_and_preserve_previous_soul(self):
        profile = self.profiles / "datatradr-bwa"
        profile.mkdir()
        soul = profile / "SOUL.md"
        soul.write_text("Previous instructions\n")
        shared = Path("roles/REPOSITORY_AGENT.md")
        role = Path("roles/datatradr-bwa/AGENTS.md")
        for source in (shared, role):
            shutil.copyfile(ROOT / source, self.home / "team" / source)
        for _ in range(2):
            result = self.run_bootstrap()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((profile / "SOUL.md.bak").read_text(), "Previous instructions\n")
        installed = soul.read_text()
        self.assertIn((ROOT / shared).read_text(), installed)
        self.assertTrue(installed.endswith((ROOT / role).read_text()))
        self.assertIn("Codex owns", installed)
        self.assertIn("independent QA", installed)
        self.assertNotIn("hands-on implementer", installed)

    def test_profile_present_only_in_inventory(self):
        (self.home / "extra-profile").write_text("datatradr-dashboard active\n")
        result = self.run_bootstrap()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("datatradr-dashboard", result.stdout + result.stderr)
        self.assertFalse((self.home / "writes").exists())

    def test_unreadable_inventory(self):
        (self.home / "list-failed").touch()
        result = self.run_bootstrap()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.home / "writes").exists())

    def check_migration_hold(self, name):
        before = self.config.read_text()
        old = self.profiles / name
        old.mkdir()
        result = self.run_bootstrap()
        self.assertNotEqual(result.returncode, 0)
        self.assertRegex(result.stdout + result.stderr, r"(?i)migrat|operator")
        self.assertFalse((self.home / "writes").exists())
        self.assertEqual(self.config.read_text(), before)
        self.assertEqual(list(self.profiles.iterdir()), [old])
        self.assertEqual(list(old.iterdir()), [])

    def test_legacy_dashboard_requires_migration(self):
        self.check_migration_hold("datatradr-dashboard")

    def test_legacy_backend_requires_migration(self):
        self.check_migration_hold("datatradr-newsletter-backend")


if __name__ == "__main__":
    unittest.main()
