"""Exercise the bootstrap inspection through disposable files and a restricted PATH."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parent
CHECK = '--continuous-improvement'
PIN = 'b2feaeb2448eb976ec2c64d291ea833ed51b5cf8da7984297bf3a1176f418ad4'
PROMPT = 'private-fixture-prompt — keep the final newline\n'
TARGET = 'room:private-fixture-recipient'
REVIEW = 'renewed-independent-installed-review-reviewerA.md'
RECEIPT = 'installation-receipt.json'
COPY = 'installed-prompt.txt'


class ContinuousImprovementInspection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / '.hermes'
        self.store = self.home / 'cron/jobs.json'
        self.store.parent.mkdir(parents=True)
        self.job = dict(id='aba7bb5e33ae', name='bwa-daily-deployment-health',
                        schedule={'expr': '0 8 * * *'}, timezone='America/Chicago',
                        enabled=True, next_run_at='2026-12-31T08:00:00-06:00',
                        prompt=PROMPT, deliver=TARGET, failure_deliver=TARGET)
        self.write_jobs({'jobs': [self.job]})
        self.reports = self.home / 'reports/ci-loop-aba7bb5e33ae'
        self.reports.mkdir(parents=True)
        digest = hashlib.sha256(PROMPT.encode()).hexdigest()
        self.baseline = self.home / 'reports/bwa-routine/health/20261230T140024Z/scorecard.md'
        self.baseline.parent.mkdir(parents=True)
        self.baseline.write_text('private-fixture-baseline')
        self.before = self.reports / 'before.json'
        self.before.write_text(json.dumps(dict(self.job, prompt='private-fixture-prior')))
        (self.reports / COPY).write_bytes(PROMPT.encode())
        (self.reports / RECEIPT).write_text(json.dumps(dict(id=self.job['id'], prompt_sha256=digest,
                                                          note='private-fixture-receipt')))
        (self.reports / REVIEW).write_text('APPROVE ' + digest + ' private-fixture-review')
        # Only the disposable script uses our digest. No runtime pin override.
        self.scripts = self.root / 'bootstrap'
        self.scripts.mkdir()
        shutil.copyfile(SOURCE / 'bootstrap.sh', self.scripts / 'bootstrap.sh')
        helper = SOURCE / 'continuous-improvement.sh'
        script = helper.read_text()
        self.assertIn(PIN, script)
        script = script.replace('datetime.now(timezone.utc)', 'datetime(2026, 12, 30, 20, tzinfo=timezone.utc)')
        (self.scripts / helper.name).write_text(script.replace(PIN, digest))
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        shutil.copyfile(SOURCE / 'continuous-improvement.md', self.scripts / 'continuous-improvement.md')
        for name in ('bash', 'dirname', 'env', 'cat'):
            (self.bin / name).symlink_to(shutil.which(name))
        (self.bin / 'python3').symlink_to(sys.executable)
        for name in ('hermes', 'git', 'crontab'):
            trap = self.bin / name
            trap.write_text('#!/bin/bash\necho called >> "$HOME/unexpected"\nexit 99\n')
            trap.chmod(0o700)

    def write_jobs(self, payload):
        self.store.write_text(json.dumps(payload))

    def snapshot(self):
        return {str(f.relative_to(self.root)): f.read_bytes() if f.is_file() else None
                for f in self.root.rglob('*') if self.bin not in f.parents}

    def invoke(self, *args, **env):
        before = self.snapshot()
        result = subprocess.run(['bash', 'bootstrap/bootstrap.sh', *args], cwd=self.root,
                                env=dict(HOME=str(self.root), PATH=str(self.bin),
                                         PYTHONDONTWRITEBYTECODE='1', **env),
                                timeout=10, text=True, capture_output=True)
        self.assertNotIn('private-fixture', result.stdout + result.stderr)
        self.assertFalse((self.root / 'unexpected').exists(), 'unexpected external command')
        self.assertEqual(self.snapshot(), before)
        return result

    def inspect(self, matched=False, **env):
        result = self.invoke(CHECK, **env)
        self.assertEqual(result.returncode, 0 if matched else 2, result)
        report = json.loads(result.stdout)
        self.assertEqual(report['inspection'], 'matched' if matched else 'needs_review')
        self.assertEqual(report['delivery'], 'unverified')
        self.assertEqual(report['disposition'], 'unverified')
        self.assertNotEqual(report.get('cycle_complete'), True)
        return report

    def test_read_only_existing_install_and_repeat(self):
        (self.home / 'profiles/datatradr-dashboard').mkdir(parents=True)
        self.inspect(matched=True)
        self.write_jobs([dict(id='other', name='private-fixture-other', prompt='private-fixture'),
                         self.job])
        self.inspect(matched=True, HERMES_HOME=str(self.home))

    def test_reject_named_profile_even_with_matching_data(self):
        target = self.root / 'profiles/test'
        target.parent.mkdir()
        shutil.copytree(self.home, target)
        self.inspect(HERMES_HOME=str(target))

    def test_missing_store_and_invalid_shapes(self):
        self.store.unlink()
        self.inspect()
        self.store.write_text('private-fixture malformed JSON')
        self.inspect()
        for data in ([], {}, {'jobs': {}}, [self.job, None]):
            with self.subTest(data=data):
                self.write_jobs(data)
                self.inspect()

    def test_ambiguous_or_wrong_job(self):
        for override in ({'name': 'other'}, {'id': 'other'}):
            with self.subTest(override=override):
                changed = dict(self.job, **override)
                self.write_jobs([self.job, changed])
                self.inspect()
                self.write_jobs([changed])
                self.inspect()

    def test_digest_covers_exact_bytes_even_when_both_copies_change(self):
        for changed in (PROMPT.rstrip(), PROMPT.replace('\n', '\r\n')):
            self.write_jobs([dict(self.job, prompt=changed)])
            (self.reports / COPY).write_bytes(changed.encode())
            self.inspect()

    def test_invalid_settings(self):
        for override in ({'state': 'paused'}, {'enabled': False}, {'paused': True},
                         {'next_run_at': '2026-12-31T08:00:00'}, {'next_run_at': '2026-12-31T07:00:00-06:00'},
                         {'deliver': ' ', 'failure_deliver': ' '}, {'timezone': 'UTC'},
                         {'schedule': {'expr': '0 9 * * *'}}, {'deliver': ''},
                         {'failure_deliver': ''}, {'failure_deliver': 'private-fixture-wrong'}):
            with self.subTest(fields=list(override)):
                self.write_jobs([dict(self.job, **override)])
                self.inspect()

    def test_wrong_installed_prompt(self):
        (self.reports / COPY).write_bytes(PROMPT.rstrip().encode())
        self.inspect()

    def test_missing_or_empty_evidence(self):
        for name in (COPY, RECEIPT, REVIEW):
            with self.subTest(name=name):
                path = self.reports / name
                payload = path.read_bytes()
                path.unlink()
                self.inspect()
                path.touch()
                self.inspect()
                path.write_bytes(payload)

    def test_symlinked_prompt(self):
        path = self.reports / COPY
        path.rename(self.root / 'elsewhere')
        path.symlink_to(self.root / 'elsewhere')
        self.inspect()

    def test_prompt_only_and_opt_in_isolation(self):
        self.store.unlink()
        r = self.invoke('--agent-prompt', BWA_INSTALL_NIGHTLY_SWEEPER='1')
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, (SOURCE / 'continuous-improvement.md').read_text())
        self.inspect(BWA_INSTALL_NIGHTLY_SWEEPER='1')

    def test_check_baseline_preimage_and_review(self):
        for path, value in [(self.baseline, ' '), (self.before, '{}'),
                            (self.before, json.dumps(dict(self.job, model='private-fixture-drift'))),
                            (self.reports / REVIEW, 'REQUEST_CHANGES ' + hashlib.sha256(PROMPT.encode()).hexdigest()),
                            (self.reports / REVIEW, 'APPROVE ' + '0' * 64),
                            (self.reports / RECEIPT, '{"note":"no binding fields"}'),
                            (self.reports / RECEIPT, '{"job_id":"aba7bb5e33ae","prompt_sha256":"wrong"}')]:
            with self.subTest(path=path.name):
                previous = path.read_bytes()
                path.write_text(value)
                self.inspect()
                path.write_bytes(previous)

    def test_stale_next_run(self):
        self.write_jobs([dict(self.job, next_run_at='2026-12-30T14:00:00Z')])
        self.inspect()

    def test_invalid_installation_receipt(self):
        (self.reports / RECEIPT).write_text('private-fixture')
        self.inspect()

    def observation(self, *, when='2026-12-31T08:00:00-06:00', run='a' * 32,
                    folder='20261231T140024Z', payload='private-fixture-report',
                    expected=2):
        # Set the clock only inside our disposable copy. Never override a live result.
        helper = self.scripts / 'continuous-improvement.sh'
        helper.write_text(helper.read_text().replace(
            'datetime(2026, 12, 30, 20, tzinfo=timezone.utc)', 'datetime(2027, 1, 1, 12, tzinfo=timezone.utc)'))
        self.write_jobs([dict(self.job, next_run_at='2027-01-01T08:00:00-06:00')])
        health = self.home / 'reports/bwa-routine/health'
        path = health / folder / 'scorecard.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        if payload is not None:
            path.write_text(payload)
        r = self.invoke(CHECK, '--observation', run, when, str(path))
        self.assertEqual(r.returncode, expected, r)
        data = json.loads(r.stdout)
        self.assertEqual(data['delivery'], 'unverified')
        self.assertEqual(data['disposition'], 'unverified')
        if expected:
            self.assertNotIn('candidate_report', data)
        else:
            report = data['candidate_report']
            self.assertEqual(report['sha256'], hashlib.sha256(payload.encode()).hexdigest())
            self.assertEqual(report['execution_binding'], 'requires native receipt')

    def test_later_scorecard_is_only_a_candidate(self):
        self.observation(expected=0)
        self.observation(when='2026-12-31T14:00:00Z', expected=0)

    def test_observation_requires_a_later_ordinary_run(self):
        for changes in ({'run': '32241b3430d5452f8e50cb47931c79d9'},
                        {'run': 'private-fixture'}, {'when': '2026-12-31T14:00:00'},
                        {'when': '2026-12-30T14:00:00Z', 'folder': '20261230T140024Z'},
                        {'when': '2026-12-31T13:00:00Z'},
                        {'when': '2027-01-01T14:00:00Z', 'folder': '20270101T140002Z'}):
            with self.subTest(changes=changes):
                self.observation(**changes)

    def test_report_link_is_never_followed(self):
        report = self.baseline.parent.parent / '20261231T140024Z/scorecard.md'
        report.parent.mkdir()
        report.symlink_to(self.reports / REVIEW)
        self.observation(payload=None)

    def test_standalone_inspection_and_wrapper_agree(self):
        result = self.invoke(CHECK)
        direct = subprocess.run(['bash', 'bootstrap/continuous-improvement.sh'], cwd=self.root,
                                env={'HOME': str(self.root), 'PATH': str(self.bin)},
                                text=True, capture_output=True, timeout=10)
        self.assertEqual((direct.returncode, direct.stdout), (0, result.stdout))
        self.assertFalse((self.root / 'unexpected').exists())

    def test_wrong_or_missing_report(self):
        for changes in ({'payload': None}, {'payload': ' '}, {'payload': 'SILENT\n'},
                        {'payload': 'private-fixture-baseline'},
                        {'folder': '20261231T135959Z'}, {'folder': '20270101T140000Z'},
                        {'folder': '../20261231T140024Z'}):
            with self.subTest(changes=changes):
                self.observation(**changes)

    def test_unknown_flags_do_not_fall_through_to_bootstrap(self):
        for args in (('--continuous-improvemnt',), (CHECK, '--run-now')):
            with self.subTest(args=args):
                self.assertNotEqual(self.invoke(*args).returncode, 0)


if __name__ == '__main__':
    unittest.main()
