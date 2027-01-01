"""Offline acceptance: synthetic jobs in scratch homes; no tick or model calls."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


installer = load(ROOT / 'nightly_debt.py', 'installer')
runner = load(ROOT / 'nightly-debt/run.py', 'runner')


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='debt-test-', dir=os.environ['TMPDIR'])
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.home = root / 'home'
        self.home.mkdir()
        self.fixture = root / 'source'
        self.fixture.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.fixture)], check=True)
        for path in installer.POLICIES:
            target = self.fixture / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(installer.command(['git', '-C', str(ROOT.parent), 'show', 'HEAD:' + path]) + '\n')
        for path in ('nightly-debt/run.py', 'nightly-debt/prompt.md'):
            target = self.fixture / 'bootstrap' / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text((ROOT / path).read_text())
        subprocess.run(['git', '-C', str(self.fixture), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(self.fixture), '-c', 'user.name=Fixture',
                        '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false',
                        'commit', '-qm', 'Synthetic installer fixture'], check=True)
        self.settings = dict(team=str(self.fixture), backend=str(root / 'Backend'),
                             dashboard=str(root / 'Dashboard'), state=str(root / 'state'),
                             home=str(self.home), timezone='America/Chicago', board='bwa-rb01',
                             python=sys.executable, source_sha=installer.command(['git', '-C', str(self.fixture), 'rev-parse', 'HEAD']))
        self.calls = []

    def save(self, rows):
        path = self.home / 'cron/jobs.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'jobs': rows}))

    def fake_cli(self, argv, **kwargs):
        self.calls.append(argv)
        def value(flag):
            return argv[argv.index(flag) + 1]
        job = dict(id='fixture-job', name=value('--name'), script=value('--script'),
                   no_agent=True, deliver=value('--deliver'), workdir=value('--workdir'),
                   interpreter=value('--interpreter'), timezone=value('--timezone'),
                   catch_up=False, grace_minutes=0, wrap_response=False,
                   schedule={'kind': 'cron', 'expr': argv[3]}, prompt='',
                   repeat={'times': None}, enabled=False)
        self.save(installer.job_rows(self.home) + [job])
        return ''

    def test_external_state_rejects_bare_git_and_git_errors(self):
        from unittest.mock import patch
        bare = Path(self.tmp.name) / 'bare.git'
        subprocess.run(['git', 'init', '--bare', str(bare)], check=True, capture_output=True)
        with self.assertRaises(ValueError):
            installer.outside_git(bare / 'sweeper')
        with patch.object(installer.subprocess, 'run', return_value=subprocess.CompletedProcess(
                [], 128, stdout='', stderr='fatal: detected dubious ownership')):
            with self.assertRaises(RuntimeError):
                installer.outside_git(self.home)

    def test_payload_comes_from_verified_commit_not_hidden_worktree_edits(self):
        from unittest.mock import patch
        source = self.fixture / 'bootstrap'
        expected = (source / 'nightly-debt/run.py').read_text()
        subprocess.run(['git', '-C', str(self.fixture), 'update-index', '--assume-unchanged',
                        'bootstrap/nightly-debt/run.py'], check=True)
        (source / 'nightly-debt/run.py').write_text('# uncommitted fixture\n')
        with patch.object(installer, 'SOURCE', source):
            installer.install(self.settings, self.fake_cli)
        installed = self.home / 'scripts' / installer.job_rows(self.home)[0]['script']
        self.assertEqual(installed.read_text(), expected)

    def test_create_repeat_preserves_unrelated_and_pause(self):
        unrelated = {'id': 'other', 'name': 'other-job', 'enabled': True}
        self.save([unrelated])
        job, status = installer.install(self.settings, self.fake_cli)
        self.assertEqual((job, status), ('fixture-job', 'created paused'))
        installer.install(self.settings, self.fake_cli)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(installer.job_rows(self.home)[0], unrelated)
        rows = installer.job_rows(self.home)
        rows[1]['enabled'] = True
        self.save(rows)
        installer.install(self.settings, self.fake_cli)
        self.assertTrue(installer.job_rows(self.home)[1]['enabled'])
        self.assertEqual(len(self.calls), 1)

    def test_conflicting_and_duplicate_jobs_no_write(self):
        for rows in ([{'id': 'x', 'name': installer.NAME}],
                     [{'id': 'x', 'name': installer.NAME}, {'id': 'y', 'name': installer.NAME}]):
            self.save(rows)
            with self.assertRaises(ValueError):
                installer.install(self.settings, self.fake_cli)
            self.assertEqual(installer.job_rows(self.home), rows)
        self.assertFalse(self.calls)

    def test_cli_failure_never_retries_and_partial_success_reconciles(self):
        def fails(argv, **kwargs):
            raise subprocess.CalledProcessError(1, argv)
        with self.assertRaises(subprocess.CalledProcessError):
            installer.install(self.settings, fails)
        self.assertEqual(installer.job_rows(self.home), [])
        def lost_response(argv, **kwargs):
            self.fake_cli(argv, **kwargs)
            raise subprocess.TimeoutExpired(argv, 60)
        with self.assertRaises(subprocess.TimeoutExpired):
            installer.install(self.settings, lost_response)
        installer.install(self.settings, self.fake_cli)
        self.assertEqual(len(self.calls), 1)

    def test_readback_failure_is_not_success(self):
        with self.assertRaisesRegex(ValueError, 'readback'):
            installer.install(self.settings, lambda *a, **k: '')

    def test_drift_and_symlink_rejected(self):
        installer.install(self.settings, self.fake_cli)
        script = self.home / 'scripts' / installer.job_rows(self.home)[0]['script']
        script.write_text('drift')
        with self.assertRaisesRegex(ValueError, 'drift'):
            installer.install(self.settings, self.fake_cli)

    def test_nested_policy_symlink_rejected(self):
        import shutil
        installer.install(self.settings, self.fake_cli)
        dest = (self.home / 'scripts' / installer.job_rows(self.home)[0]['script']).parent
        external = Path(self.tmp.name) / 'redirected-policy'
        shutil.move(str(dest / 'team'), str(external))
        (dest / 'team').symlink_to(external, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            installer.install(self.settings, self.fake_cli)

    def test_prepare_checks_explicitly_fetched_main(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(backend='backend', dashboard='dashboard',
                               hermes_home=str(self.home), state_dir=self.settings['state'],
                               timezone='UTC', python=sys.executable)
        calls = []
        def probe(argv, **kwargs):
            calls.append(argv)
            return 'fixture-sha' if 'rev-parse' in argv else ''
        with patch.object(installer, 'verified_repo', return_value=ROOT.parent), \
             patch.object(installer, 'command', side_effect=probe):
            installer.prepare(args)
        self.assertIn(['git', '-C', str(ROOT.parent), 'fetch', 'origin',
                       'refs/heads/main'], calls)
        self.assertIn(['git', '-C', str(ROOT.parent), 'merge-base', '--is-ancestor',
                       'fixture-sha', 'FETCH_HEAD'], calls)

    def test_external_state_check(self):
        with self.assertRaises(ValueError):
            installer.outside_git(ROOT / 'not-created-state')
        installer.outside_git(Path(self.tmp.name) / 'external')

    def test_renamed_managed_job_is_not_duplicated(self):
        installer.install(self.settings, self.fake_cli)
        rows = installer.job_rows(self.home)
        rows[0]['name'] = 'operator-renamed'
        self.save(rows)
        with self.assertRaises(ValueError):
            installer.install(self.settings, self.fake_cli)
        self.assertEqual(len(installer.job_rows(self.home)), 1)

    def test_prepare_preserves_virtualenv_interpreter_path(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(backend='backend', dashboard='dashboard',
                               hermes_home=str(self.home), state_dir=self.settings['state'],
                               timezone='America/Chicago', python=sys.executable)
        def git_or_probe(argv, **kwargs):
            if 'rev-parse' in argv:
                return 'fixture-sha'
            return ''
        with patch.object(installer, 'verified_repo', return_value=ROOT.parent), \
             patch.object(installer, 'command', side_effect=git_or_probe):
            prepared = installer.prepare(args)
        self.assertEqual(prepared['python'], str(Path(sys.executable).absolute()))
        self.assertEqual(prepared.get('board'), 'bwa-rb01')

    def test_prepare_rejects_unmerged_and_dirty_source_without_installing(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        args = SimpleNamespace(backend='backend', dashboard='dashboard',
                               hermes_home=str(self.home), state_dir=self.settings['state'],
                               timezone='UTC', python=sys.executable)
        real_command = installer.command
        def offline_command(argv, **kwargs):
            if 'fetch' in argv:
                return real_command(['git', '-C', str(self.fixture), 'fetch', '.',
                                     'refs/remotes/origin/main'])
            if argv[0] == sys.executable:
                return ''  # no network or heavyweight import; Git gates remain real
            return real_command(argv, **kwargs)
        subprocess.run(['git', '-C', str(self.fixture), 'update-ref',
                        'refs/remotes/origin/main', self.settings['source_sha']], check=True)
        with patch.object(installer, 'verified_repo', return_value=self.fixture), \
             patch.object(installer, 'command', side_effect=offline_command):
            self.assertEqual(installer.prepare(args)['source_sha'], self.settings['source_sha'])
            target = self.fixture / 'bootstrap/nightly-debt/run.py'
            target.write_text(target.read_text() + '\n# fixture dirty edit\n')
            with self.assertRaisesRegex(ValueError, 'clean and merged'):
                installer.prepare(args)
            subprocess.run(['git', '-C', str(self.fixture), 'add', '.'], check=True)
            subprocess.run(['git', '-C', str(self.fixture), '-c', 'user.name=Fixture',
                            '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false',
                            'commit', '-qm', 'Synthetic unmerged candidate'], check=True)
            with self.assertRaises(subprocess.CalledProcessError):
                installer.prepare(args)
        self.assertFalse((self.home / 'cron').exists())

    def test_policy_bundle_uses_committed_blobs(self):
        installer.install(self.settings, self.fake_cli)
        bundle = (self.home / 'scripts' / installer.job_rows(self.home)[0]['script']).parent
        for path in installer.POLICIES:
            expected = installer.command(['git', '-C', self.settings['team'], 'show',
                                          self.settings['source_sha'] + ':' + path]) + '\n'
            self.assertEqual((bundle / 'team' / path).read_text(), expected)
        prompt = (bundle / 'prompt.md').read_text()
        for value in ('${POLICY_ROOT}', 'read-only audit', 'Codex owns remediation',
                      'hermes kanban --board bwa-rb01', *(self.settings[key] for key in
                      ('backend', 'dashboard', 'state'))):
            self.assertIn(value, prompt)
        self.assertNotIn('SAFE_PR', prompt)
        self.assertNotIn('Create small maintenance pull requests', prompt)

    def test_profile_home_detection_allows_nested_scratch(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        root = Path(self.tmp.name)
        named = root / 'hermes/profiles/example'
        named.mkdir(parents=True)
        (root / 'hermes/config.yaml').write_text('{}')
        scratch = named / 'scratch/home'
        scratch.mkdir(parents=True)
        args = SimpleNamespace(backend='backend', dashboard='dashboard',
                               hermes_home=str(scratch), state_dir=self.settings['state'],
                               timezone='America/Chicago', python=sys.executable)
        with patch.object(installer, 'verified_repo', return_value=ROOT.parent), \
             patch.object(installer, 'command', return_value=''):
            installer.prepare(args)
            args.hermes_home = str(named)
            with self.assertRaisesRegex(ValueError, 'default Hermes home'):
                installer.prepare(args)

    def test_scoped_bash_entry_only_runs_installer_help(self):
        bindir = Path(self.tmp.name) / 'bin'
        bindir.mkdir()
        (bindir / 'dirname').symlink_to('/usr/bin/dirname')
        env = dict(os.environ, PATH=str(bindir), BWA_HERMES_PYTHON=sys.executable)
        result = subprocess.run(['/bin/bash', str(ROOT / 'bootstrap.sh'),
                                 '--nightly-debt-only', '--help'], env=env,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--state-dir', result.stdout)
        self.assertFalse((self.home / 'cron').exists())

    def test_native_cli_create_and_repeat_in_isolated_home(self):
        # Actual installed cron create parser/storage, no daemon/tick/LLM.
        installer.install(self.settings)
        rows = installer.job_rows(self.home)
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]['enabled'])
        self.assertEqual(rows[0]['timezone'], 'America/Chicago')
        self.assertEqual(rows[0]['schedule']['expr'], '0 2 * * *')
        installer.install(self.settings)
        self.assertEqual(len(installer.job_rows(self.home)), 1)


class RunnerTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('BWA_TEST_SYSTEMD') == '1', 'requires user systemd')
    def test_service_preserves_proxy_and_trust_without_values_in_argv(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {'HTTPS_PROXY': 'http://fixture.invalid:9999',
                                     'SSL_CERT_FILE': '/fixture-ca.pem'}):
            code = ('import os; assert os.environ["HTTPS_PROXY"] == "http://fixture.invalid:9999"; '
                    'assert os.environ["SSL_CERT_FILE"] == "/fixture-ca.pem"')
            self.assertEqual(runner.launch_service([sys.executable, '-c', code], self.state, budget=4), 0)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='debt-run-', dir=os.environ['TMPDIR'])
        self.addCleanup(self.tmp.cleanup)
        self.state = Path(self.tmp.name)
        self.bundle = self.state / 'scripts/bundle'
        self.bundle.mkdir(parents=True)
        (self.state / 'cron').mkdir()
        self.job = {'id': 'fixture-job', 'script': 'bundle/run.py', 'enabled_toolsets': None}
        (self.state / 'cron/jobs.json').write_text(json.dumps({'jobs': [self.job]}))
        import sqlite3
        from unittest.mock import patch
        self.board = self.state / 'board'
        self.board.mkdir()
        (self.board / 'board.json').write_text(json.dumps({'archived': False}))
        connection = sqlite3.connect(self.board / 'kanban.db')
        connection.execute('CREATE TABLE tasks (id TEXT)')
        connection.close()
        fixture = patch('hermes_cli.kanban_db.board_dir', return_value=self.board)
        self.board_path = fixture.start()
        self.addCleanup(fixture.stop)

    def test_success_releases_marker_and_lock(self):
        for _ in range(2):
            self.assertEqual(runner.supervise([sys.executable, '-c', 'print("- CLEAN: fixture")'], self.state, 2), 0)
            self.assertFalse((self.state / 'interrupted.json').exists())

    def test_lock_contender_cannot_spawn(self):
        import fcntl
        with (self.state / 'run.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(runner.supervise(['must-not-run'], self.state, 1), 75)

    def test_timeout_kills_setsid_descendant_and_fences_retry(self):
        import psutil
        pidfile = self.state / 'child.pid'
        code = ('import subprocess,sys,time; from pathlib import Path; '
                'p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(60)"],start_new_session=True); '
                f'Path({str(pidfile)!r}).write_text(str(p.pid)); time.sleep(60)')
        self.assertEqual(runner.supervise([sys.executable, '-c', code], self.state, .5), 124)
        self.assertTrue(pidfile.exists())
        self.assertFalse(psutil.pid_exists(int(pidfile.read_text())))
        self.assertTrue((self.state / 'interrupted.json').exists())
        self.assertEqual(runner.supervise(['must-not-run'], self.state, 1), 75)

    def test_worker_binds_native_cron_approval_context(self):
        from unittest.mock import patch
        from tools import approval_context, approval
        settings = dict(home=str(self.state), state=str(self.state), timezone='America/Chicago', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        (self.bundle / 'prompt.md').write_text('Synthetic no-action review')
        config = {'model': {'default': 'fixture', 'provider': 'fixture'},
                  'terminal': {'backend': 'local'},
                  'approvals': {'mode': 'manual', 'cron_mode': 'deny'}}
        observed = []
        def fake_agent(**kwargs):
            observed.append(kwargs)
            self.assertTrue(approval_context._is_cron_approval_context())
            decision = approval.check_dangerous_command('rm -rf /synthetic-not-executed', 'local')
            self.assertFalse(decision['approved'])
            class Agent:
                def run_conversation(self, prompt):
                    return {'completed': True, 'final_response': '- CLEAN: fixture'}
            return Agent()
        with patch.object(runner, 'HERE', self.bundle), \
             patch.dict(os.environ, {'HERMES_HOME': str(self.state), 'HERMES_INTERACTIVE': '1', 'HERMES_GATEWAY_SESSION': '1'}), \
             patch('hermes_cli.config.load_config_readonly', return_value=config), \
             patch('hermes_cli.runtime_provider.resolve_runtime_provider', return_value={}), \
             patch.dict(sys.modules, {'run_agent': type('SDKFixture', (), {'AIAgent': staticmethod(fake_agent)})}), \
             patch.object(approval_context, '_get_approval_config', return_value=config['approvals']):
            self.assertEqual(runner.worker(), 0)
        self.assertEqual(len(observed), 1)

    def test_worker_retains_operator_cron_tool_restrictions(self):
        from unittest.mock import patch
        from tools import approval_context
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        (self.bundle / 'prompt.md').write_text('No action fixture')
        for allowed, denied in (([], []), (['terminal', 'file', 'skills'], ['terminal'])):
            observed = []
            config = {'model': {'default': 'fixture'},
                      'platform_toolsets': {'cron': allowed},
                      'agent': {'disabled_toolsets': denied}}
            def fake_agent(**kwargs):
                observed.append(kwargs)
                self.assertEqual(kwargs['enabled_toolsets'], sorted(set(allowed) - set(denied)))
                self.assertTrue(set(denied).issubset(kwargs['disabled_toolsets']))
                class Agent:
                    def run_conversation(self, prompt):
                        return {'completed': True, 'final_response': '- BLOCKED: fixture'}
                return Agent()
            with self.subTest(allowed=allowed, denied=denied), \
                 patch.object(runner, 'HERE', self.bundle), \
                 patch.dict(os.environ, {'HERMES_HOME': str(self.state)}), \
                 patch('hermes_cli.config.load_config_readonly', return_value=config), \
                 patch('hermes_cli.runtime_provider.resolve_runtime_provider', return_value={}), \
                 patch.dict(sys.modules, {'run_agent': type('SDKFixture', (), {'AIAgent': staticmethod(fake_agent)})}):
                runner.worker()
            self.assertEqual(len(observed), 1)

    def test_worker_honors_saved_per_job_allowlist(self):
        from unittest.mock import patch
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        (self.bundle / 'prompt.md').write_text('No action fixture')
        config = {'model': {'default': 'fixture'},
                  'platform_toolsets': {'cron': ['terminal', 'file', 'skills']}}
        for allowed in ([], ['file']):
            self.job['enabled_toolsets'] = allowed
            (self.state / 'cron/jobs.json').write_text(json.dumps({'jobs': [self.job]}))
            observed = []
            def fake_agent(**kwargs):
                observed.append(kwargs)
                self.assertEqual(kwargs['enabled_toolsets'], allowed)
                class Agent:
                    def run_conversation(self, prompt):
                        return {'completed': True, 'final_response': '- CLEAN: fixture'}
                return Agent()
            with self.subTest(allowed=allowed), patch.object(runner, 'HERE', self.bundle), \
                 patch.dict(os.environ, {'HERMES_HOME': str(self.state)}), \
                 patch('hermes_cli.config.load_config_readonly', return_value=config), \
                 patch('hermes_cli.runtime_provider.resolve_runtime_provider', return_value={}), \
                 patch.dict(sys.modules, {'run_agent': type('SDKFixture', (), {'AIAgent': staticmethod(fake_agent)})}):
                runner.worker()
            self.assertEqual(len(observed), 1)

    @unittest.skipUnless(os.environ.get('BWA_TEST_SYSTEMD') == '1', 'opt-in native cancellation fixture')
    def test_native_cron_cancel_stops_service_before_more_work(self):
        import time
        import uuid
        from cron.scheduler_script import _terminate_cron_script_tree
        unit = 'bwa-debt-run-' + uuid.uuid4().hex
        child = ('import pathlib,time; pathlib.Path("ready").touch(); '
                 'time.sleep(1); pathlib.Path("after-cancel").touch(); time.sleep(5)')
        code = (f'import runpy,sys; runpy.run_path({str(ROOT / "nightly-debt/run.py")!r})'
                f'["launch_service"]([sys.executable,"-c",{child!r}], {str(self.state)!r}, unit={unit!r}, budget=4)')
        launcher = subprocess.Popen([sys.executable, '-c', code], stdin=subprocess.DEVNULL,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            deadline = time.monotonic() + 3
            while not (self.state / 'ready').exists() and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertTrue((self.state / 'ready').exists())
            _terminate_cron_script_tree(launcher)
            launcher.wait(timeout=2)
            time.sleep(1.15)
            self.assertFalse((self.state / 'after-cancel').exists(), 'service continued after native cancellation')
            runner.stop_service(self.state, unit)
        finally:
            subprocess.run(['systemctl', '--user', 'stop', unit], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=6)
            if launcher.poll() is None:
                launcher.kill()
                launcher.wait(timeout=2)

    def test_missing_board_returns_read_only_report_without_agent(self):
        from unittest.mock import patch
        import contextlib
        import io
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        output = io.StringIO()
        with patch.object(runner, 'HERE', self.bundle), \
             patch('hermes_cli.kanban_db.board_dir', return_value=self.state / 'missing'), \
             patch.object(runner, '_worker', return_value=0) as agent, \
             patch.dict(os.environ, {'HERMES_KANBAN_BOARD': 'different-board'}), \
             contextlib.redirect_stdout(output):
            runner.worker()
        agent.assert_not_called()
        self.assertIn('read-only', output.getvalue())
        self.assertFalse((self.state / 'missing').exists())

    def test_board_pin_ignores_current_board_and_rejects_archived(self):
        from unittest.mock import patch
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        def observe():
            self.assertEqual(os.environ['HERMES_KANBAN_BOARD'], 'bwa-rb01')
            return 0
        with patch.object(runner, 'HERE', self.bundle), \
             patch('hermes_cli.kanban_db.get_current_board', return_value='other-board') as current, \
             patch.dict(os.environ, {'HERMES_KANBAN_BOARD': 'other-board'}), \
             patch.object(runner, '_worker', side_effect=observe) as agent:
            self.assertEqual(runner.worker(), 0)
            agent.assert_called_once()
            current.assert_not_called()
            self.board_path.assert_called_with('bwa-rb01')
        (self.board / 'board.json').write_text('{"archived": true}')
        self.assertFalse(runner.board_ready(settings))
        self.assertFalse(runner.board_ready(dict(settings, board='other-board')))

    def test_missing_duplicate_or_malformed_job_never_starts_model(self):
        from unittest.mock import patch, Mock
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        invalid = [[], [self.job, self.job], [dict(self.job, enabled_toolsets='file')], [None]]
        for rows in invalid:
            (self.state / 'cron/jobs.json').write_text(json.dumps({'jobs': rows}))
            agent = Mock()
            with self.subTest(rows=rows), patch.object(runner, 'HERE', self.bundle), \
                 patch.dict(os.environ, {'HERMES_HOME': str(self.state)}), \
                 patch('hermes_cli.config.load_config_readonly', return_value={}), \
                 patch('hermes_cli.runtime_provider.resolve_runtime_provider') as provider, \
                 patch.dict(sys.modules, {'run_agent': type('SDKFixture', (), {'AIAgent': staticmethod(agent)})}):
                with self.assertRaises(ValueError):
                    runner.worker()
            provider.assert_not_called()
            agent.assert_not_called()

    def test_tool_policy_resolution_error_never_starts_model(self):
        from unittest.mock import patch, Mock
        settings = dict(home=str(self.state), state=str(self.state), timezone='UTC', board='bwa-rb01')
        (self.bundle / 'config.json').write_text(json.dumps(settings))
        agent = Mock()
        with patch.object(runner, 'HERE', self.bundle), \
             patch.dict(os.environ, {'HERMES_HOME': str(self.state)}), \
             patch('hermes_cli.config.load_config_readonly', return_value={}), \
             patch('cron.scheduler._resolve_cron_enabled_toolsets', side_effect=RuntimeError('policy unavailable')), \
             patch('hermes_cli.runtime_provider.resolve_runtime_provider') as provider, \
             patch.dict(sys.modules, {'run_agent': type('SDKFixture', (), {'AIAgent': staticmethod(agent)})}):
            with self.assertRaises(RuntimeError):
                runner.worker()
        provider.assert_not_called()
        agent.assert_not_called()

    @unittest.skipUnless(os.environ.get('BWA_TEST_SYSTEMD') == '1', 'opt-in submission race fixture')
    def test_stop_before_submission_cannot_claim_settlement(self):
        import time
        import uuid
        unit = 'bwa-debt-run-' + uuid.uuid4().hex
        code = f'''import runpy,sys,time
from pathlib import Path
r=runpy.run_path({str(ROOT / 'nightly-debt/run.py')!r})
original=r['subprocess'].Popen
def delayed(*args, **kwargs):
    Path({str(self.state / 'before-submit')!r}).touch()
    time.sleep(60)
    return original(*args, **kwargs)
r['subprocess'].Popen=delayed
r['launch_service']([sys.executable,'-c','print("fixture")'], {str(self.state)!r}, unit={unit!r}, budget=4)
'''
        launcher = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            deadline = time.monotonic() + 3
            while not (self.state / 'before-submit').exists() and time.monotonic() < deadline:
                time.sleep(.02)
            self.assertTrue((self.state / 'before-submit').exists())
            with self.assertRaises(FileNotFoundError):
                runner.stop_service(self.state, unit)
        finally:
            launcher.kill()
            launcher.wait(timeout=2)
            subprocess.run(['systemctl', '--user', 'stop', unit], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=6)

    def test_stop_requires_owned_receipt_and_inactive_readback(self):
        from unittest.mock import patch
        unit = 'bwa-debt-run-' + 'a' * 32
        (self.state / 'owners').mkdir()
        (self.state / 'owners' / (unit + '.json')).write_text(json.dumps({'unit': unit, 'admitted': True}))
        for active in ('active', 'inactive'):
            replies = [subprocess.CompletedProcess([], 0),
                       subprocess.CompletedProcess([], 0, stdout='ActiveState=' + active + '\n')]
            with patch.object(runner.subprocess, 'run', side_effect=replies) as call:
                if active == 'active':
                    with self.assertRaises(RuntimeError):
                        runner.stop_service(self.state, unit)
                else:
                    runner.stop_service(self.state, unit)
                self.assertEqual(call.call_args_list[0].args[0], ['systemctl', '--user', 'stop', unit])
        with patch.object(runner.subprocess, 'run') as call:
            with self.assertRaises(ValueError):
                runner.stop_service(self.state, '*')
            with self.assertRaises(FileNotFoundError):
                runner.stop_service(self.state, 'bwa-debt-run-' + 'b' * 32)
            call.assert_not_called()

    def test_local_night_uses_configured_zone(self):
        from datetime import datetime, timezone
        instant = datetime(2026, 12, 30, 2, tzinfo=timezone.utc)
        self.assertEqual(runner.night_identity('America/Chicago', instant), '2026-12-29')
        self.assertEqual(runner.night_identity('UTC', instant), '2026-12-30')

    @unittest.skipUnless(os.environ.get('BWA_TEST_SYSTEMD') == '1', 'opt-in local transient service fixture')
    def test_service_deadline_kills_worker_and_setsid_child(self):
        import psutil
        pidfile = self.state / 'service-child.pid'
        code = ('import subprocess,sys,time; from pathlib import Path; '
                'p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(60)"],start_new_session=True); '
                f'Path({str(pidfile)!r}).write_text(str(p.pid)); time.sleep(60)')
        self.assertNotEqual(runner.launch_service([sys.executable, '-c', code], self.state, budget=.5), 0)
        self.assertTrue(pidfile.exists())
        pid = int(pidfile.read_text())
        self.assertTrue(not psutil.pid_exists(pid) or psutil.Process(pid).status() == psutil.STATUS_ZOMBIE)

    @unittest.skipUnless(os.environ.get('BWA_TEST_SYSTEMD') == '1', 'opt-in local transient service fixture')
    def test_service_owner_kills_tree_after_supervisor_sigkill(self):
        import time
        marker = self.state / 'must-not-appear'
        child = f'import time; from pathlib import Path; time.sleep(1); Path({str(marker)!r}).touch()'
        code = ('import subprocess,sys,os,signal; '
                f'subprocess.Popen([sys.executable,"-c",{child!r}],start_new_session=True); '
                'os.kill(os.getpid(), signal.SIGKILL)')
        self.assertNotEqual(runner.launch_service([sys.executable, '-c', code], self.state, budget=3), 0)
        time.sleep(1.2)
        self.assertFalse(marker.exists())

    def test_failure_retains_marker(self):
        self.assertEqual(runner.supervise([sys.executable, '-c', 'raise SystemExit(3)'], self.state, 2), 3)
        self.assertTrue((self.state / 'interrupted.json').exists())


if __name__ == '__main__':
    unittest.main()
