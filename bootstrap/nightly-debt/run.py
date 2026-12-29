#!/usr/bin/env python3
"""Native Hermes no-agent entry: one locally supervised Hermes SDK worker.

Linux only. No CLI/gateway child: killing a CLI frontend does NOT stop its
admitted gateway session. This worker owns the actual AIAgent process instead.
"""
import ctypes
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import uuid
import select
import threading
import re
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

BUDGET = 2680  # twenty seconds reserved inside the 45-minute envelope for cleanup
HERE = Path(__file__).resolve().parent


def owned_service(owner_pid, owner_birth, state, unit, argv):
    """Bind service lifetime to the native cron script's kernel process identity.

    A pidfd remains readable after SIGKILL; no launcher signal handler is needed.
    Exiting the service main process makes systemd kill its whole control group.
    """
    import psutil
    owner = psutil.Process(owner_pid)
    if owner.create_time() != owner_birth:
        return 75
    fd = os.pidfd_open(owner_pid)
    if psutil.Process(owner_pid).create_time() != owner_birth:
        os.close(fd)
        return 75
    def watch_owner():
        select.select([fd], [], [])
        os._exit(75)
    watcher = threading.Thread(target=watch_owner, daemon=True)
    watcher.start()
    # Refuse to spawn if cancellation preceded startup.
    if select.select([fd], [], [], 0)[0]:
        return 75
    # Only the admitted service can issue a stop receipt. Before admission,
    # not-found/inactive is not settlement: the launcher could still submit.
    receipts = Path(state) / 'owners'
    receipts.mkdir(parents=True, exist_ok=True, mode=0o700)
    receipt = receipts / (unit + '.json')
    with receipt.open('x') as handle:
        json.dump({'unit': unit, 'launcher_pid': owner_pid, 'launcher_birth': owner_birth,
                   'admitted': True}, handle)
    receipt.chmod(0o600)
    return subprocess.run(argv, check=False).returncode


def stop_service(state, unit):
    """Independent operator stop; exact owned receipt + settled unit readback."""
    if not re.fullmatch(r'bwa-debt-run-[0-9a-f]{32}', unit):
        raise ValueError('Invalid owned service identity')
    receipt = json.loads((Path(state) / 'owners' / (unit + '.json')).read_text())
    if receipt.get('unit') != unit or receipt.get('admitted') is not True:
        raise ValueError('Service receipt does not match')
    subprocess.run(['systemctl', '--user', 'stop', unit], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    result = subprocess.run(['systemctl', '--user', 'show', unit,
                             '--property=LoadState', '--property=ActiveState'],
                            text=True, capture_output=True, timeout=5)
    properties = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    if properties.get('ActiveState') not in ('inactive', 'failed'):
        raise RuntimeError('Service settlement is not verified')
    print('- STOPPED (verified): ' + unit)


def launch_service(argv, state, *, unit=None, budget=2695):
    """Systemd owns the cgroup/deadline even if this CLI or inner supervisor dies.

    This creates a transient SERVICE, never a timer or another scheduler.
    """
    if not 0 < budget <= 2695:
        raise ValueError('Service deadline exceeds the sweep envelope')
    unit = unit or ('bwa-debt-run-' + uuid.uuid4().hex)
    if not re.fullmatch(r'bwa-debt-run-[0-9a-f]{32}', unit):
        raise ValueError('Only owned transient units may be used')
    import psutil
    owner_pid = os.getpid()
    owner_birth = psutil.Process(owner_pid).create_time()

    command = ['systemd-run', '--user', '--quiet', '--wait', '--pipe', '--collect',
               '--service-type=exec', '--unit=' + unit,
               '--property=RuntimeMaxSec=' + str(budget),
               '--property=TimeoutStopSec=3', '--property=KillMode=control-group',
               '--working-directory=' + str(state)]
    for key in ('PATH', 'HOME', 'HERMES_HOME', 'TMPDIR', 'PYTHONPATH', 'VIRTUAL_ENV',
                'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY',
                'http_proxy', 'https_proxy', 'all_proxy', 'no_proxy',
                'SSL_CERT_FILE', 'SSL_CERT_DIR', 'REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE'):
        if key in os.environ:
            # systemd-run copies the named variable from its own environment;
            # do not expose proxy credentials in command-line arguments.
            command.append('--setenv=' + key)
    command.extend([sys.executable, str(HERE / 'run.py'), '--owned-service',
                    str(owner_pid), str(owner_birth), str(state), unit, *argv])
    def cancel(signum, frame):
        raise InterruptedError('Cancelled')
    old = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
    for sig in old:
        signal.signal(sig, cancel)
    proc = None
    try:
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL)
        return proc.wait(timeout=budget + 5)
    except (InterruptedError, subprocess.TimeoutExpired):
        for sig in old:
            signal.signal(sig, signal.SIG_IGN)
        subprocess.run(['systemctl', '--user', 'stop', unit], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        if proc is not None:
            proc.wait(timeout=5)
        return 124
    finally:
        for sig, handler in old.items():
            signal.signal(sig, handler)


def cleanup_children(seconds=5):
    import psutil
    deadline = time.monotonic() + seconds
    while True:
        children = psutil.Process().children(recursive=True)
        for child in children:
            try:
                child.kill()
            except psutil.NoSuchProcess:
                pass
        # Reap adopted orphans; never signal unrelated host processes.
        while True:
            try:
                pid, _ = os.waitpid(-1, os.WNOHANG)
                if not pid:
                    break
            except ChildProcessError:
                break
        living = [p for p in psutil.Process().children(recursive=True)
                  if p.is_running() and p.status() != psutil.STATUS_ZOMBIE]
        if not living:
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(.02)


def supervise(argv, state, budget=BUDGET):
    """Full-run lock; persistent interruption marker fences ambiguous/crashed runs."""
    if sys.platform != 'linux' or not 0 < budget <= BUDGET:
        raise ValueError('Linux and a bounded budget are required')
    import psutil  # existing Hermes dependency; fail before spawning if unavailable
    if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) != 0:
        raise RuntimeError('Cannot enable Linux child-subreaper supervision')
    state = Path(state)
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (state / 'run.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('- BLOCKED: another sweep holds the full-run lock.')
            return 75
        marker = state / 'interrupted.json'
        if marker.exists():
            print('- BLOCKED: previous run needs operator reconciliation (interrupted.json).')
            return 75
        with marker.open('x') as f:
            json.dump({'pid': os.getpid(), 'started_at': time.time(),
                       'status': 'in_progress; retained on any failure'}, f)
        marker.chmod(0o600)
        old_handlers = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
        def cancelled(signum, frame):
            raise InterruptedError('Supervisor cancelled')
        for sig in old_handlers:
            signal.signal(sig, cancelled)
        rc, clean = 1, False
        try:
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith('HERMES_KANBAN_') and k not in
                   ('GH_TOKEN', 'GITHUB_TOKEN', 'HERMES_PROFILE', 'HERMES_YOLO_MODE')}
            # All output remains external. No raw tracebacks/provider headers to delivery.
            with tempfile.TemporaryFile(mode='w+b', dir=state) as output:
                proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output,
                                        stderr=subprocess.DEVNULL, env=env, cwd=state,
                                        start_new_session=True, pass_fds=(lock.fileno(),))
                try:
                    rc = proc.wait(timeout=budget)
                except subprocess.TimeoutExpired:
                    rc = 124
                finally:
                    # Includes detached/setsid descendants adopted by the subreaper.
                    clean = cleanup_children()
                    proc.wait(timeout=1)
                if rc == 0 and clean:
                    output.seek(0)
                    report = output.read(128000).decode('utf-8', errors='replace').strip()
                    if report:
                        print(report)
                        marker.unlink()
                        return 0
                    rc = 1
        except (InterruptedError, OSError):
            rc = 1
        finally:
            # Ignore repeated cancellation while settling descendants.
            for sig in old_handlers:
                signal.signal(sig, signal.SIG_IGN)
            clean = cleanup_children() and clean
            for sig, handler in old_handlers.items():
                signal.signal(sig, handler)
        print(f'- BLOCKED: sweep did not complete (exit {rc}); interruption marker retained.')
        return rc or 1


def night_identity(timezone, now=None):
    return (now or datetime.now().astimezone()).astimezone(ZoneInfo(timezone)).date().isoformat()


def board_ready(settings):
    """Read existing canonical board only; never synthesize, initialize or repair."""
    if settings.get('board') != 'bwa-rb01':
        return False
    try:
        from hermes_cli.kanban_db import board_dir
        directory = Path(board_dir('bwa-rb01'))
        metadata = json.loads((directory / 'board.json').read_text())
        if not isinstance(metadata, dict) or metadata.get('archived'):
            return False
        db = (directory / 'kanban.db').resolve(strict=True)
        connection = sqlite3.connect(db.as_uri() + '?mode=ro', uri=True, timeout=2)
        try:
            connection.execute('SELECT 1 FROM tasks LIMIT 1').fetchone()
        finally:
            connection.close()
        return True
    except (OSError, ValueError, sqlite3.Error):
        return False


def worker():
    settings = json.loads((HERE / 'config.json').read_text())
    os.environ['HERMES_HOME'] = settings['home']
    # Bind cron's real approval context, not merely AIAgent's platform label.
    # Remove caller/session routing before importing approval modules (some flags freeze).
    for key in list(os.environ):
        if (key.startswith(('HERMES_SESSION_', 'HERMES_KANBAN_')) or key in
                ('HERMES_INTERACTIVE', 'HERMES_GATEWAY_SESSION', 'HERMES_SINGLE_QUERY',
                 'HERMES_YOLO_MODE', 'HERMES_PROFILE')):
            os.environ.pop(key, None)
    os.environ['HERMES_CRON_SESSION'] = '1'
    if not board_ready(settings):
        print('- BLOCKED: bwa-rb01 unavailable or unverified; read-only preflight report only. '
              'No agent, application edits or board mutations performed; operator reconciliation required.')
        return 0
    os.environ['HERMES_KANBAN_BOARD'] = 'bwa-rb01'
    from gateway.session_context import set_session_vars, clear_session_vars
    tokens = set_session_vars(platform='cron', source='cron', cron_session='1',
                              cwd=settings['state'], async_delivery=False)
    try:
        return _worker()
    finally:
        clear_session_vars(tokens)


def saved_job(settings):
    """Read this bundle's unique native job without repairing scheduler state."""
    home = Path(settings['home'])
    script = (HERE / 'run.py').relative_to(home / 'scripts').as_posix()
    data = json.loads((home / 'cron/jobs.json').read_text())
    rows = data.get('jobs') if isinstance(data, dict) else data
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('Invalid native job store')
    matches = [row for row in rows if row.get('script') == script]
    if len(matches) != 1:
        raise ValueError('Expected exactly one native job for this bundle')
    allowed = matches[0].get('enabled_toolsets')
    if allowed is not None and (not isinstance(allowed, list)
                               or any(not isinstance(item, str) for item in allowed)):
        raise ValueError('Invalid per-job tool policy')
    return matches[0]


def _worker():
    """Supported AIAgent Python API, local process ownership, normal approvals."""
    import contextlib
    settings = json.loads((HERE / 'config.json').read_text())
    os.environ['HERMES_HOME'] = settings['home']
    # Keep status/log noise out of the delivered report.
    with open(os.devnull, 'w') as sink, contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        from hermes_cli.config import load_config_readonly
        from hermes_cli.runtime_provider import resolve_runtime_provider
        from run_agent import AIAgent
        from agent.redact import redact_sensitive_text
        config = load_config_readonly()
        from cron.scheduler import _resolve_cron_enabled_toolsets, _resolve_cron_disabled_toolsets
        # Native cron policy is authoritative. This wrapper may narrow, never widen it.
        disabled = sorted(set(_resolve_cron_disabled_toolsets(config)) |
                          {'delegation', 'cronjob', 'code_execution', 'browser'})
        enabled = sorted(set(_resolve_cron_enabled_toolsets(saved_job(settings), config)) &
                         {'terminal', 'file', 'skills'} - set(disabled))
        if config.get('terminal', {}).get('backend', 'local') != 'local':
            raise ValueError('Only local terminal execution can be supervised')
        if os.environ.get('TERMINAL_ENV', 'local') != 'local':
            raise ValueError('Remote terminal environment is not supported')
        if config.get('approvals', {}).get('mode', 'manual') == 'off':
            raise ValueError('Unattended sweep must not disable approval controls')
        model_cfg = config.get('model', {})
        if not isinstance(model_cfg, dict) or not model_cfg.get('default'):
            raise ValueError('Configure the default Hermes model before activation')
        runtime = resolve_runtime_provider(requested=model_cfg.get('provider'),
                                           target_model=model_cfg['default'])
        if runtime.get('command'):
            raise ValueError('External ACP agents are not supported by local supervision')
        agent = AIAgent(
            model=model_cfg['default'], provider=runtime.get('provider'),
            requested_provider=runtime.get('requested_provider'),
            api_key=runtime.get('api_key'), base_url=runtime.get('base_url'),
            api_mode=runtime.get('api_mode'), request_overrides=runtime.get('request_overrides'),
            enabled_toolsets=enabled,
            disabled_toolsets=disabled,
            max_iterations=90, run_budget_seconds=2400,
            quiet_mode=True, skip_memory=True, skip_background_review=True,
            load_soul_identity=False, cwd=settings['state'], platform='cron')
        night = os.environ.get('BWA_DEBT_NIGHT') or night_identity(settings['timezone'])
        prompt = (HERE / 'prompt.md').read_text().replace('${POLICY_ROOT}', str(HERE / 'team'))
        prompt = (f'Frozen local night identifier: {night}; IANA timezone: {settings["timezone"]}.\n'
                  'Use this exact night identifier for publication deduplication, branch names, '
                  'register/run keys and reporting, even across midnight or retries.\n' + prompt)
        result = agent.run_conversation(prompt)
        if not result.get('completed') or not result.get('final_response'):
            raise RuntimeError('Agent did not return a completed report')
        response = redact_sensitive_text(result['final_response'])
    print(response)
    return 0


if __name__ == '__main__':
    try:
        if len(sys.argv) >= 7 and sys.argv[1] == '--owned-service':
            sys.exit(owned_service(int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6:]))
        if sys.argv[1:] == ['--worker']:
            sys.exit(worker())
        settings = json.loads((HERE / 'config.json').read_text())
        if len(sys.argv) == 3 and sys.argv[1] == '--stop':
            stop_service(settings['state'], sys.argv[2])
            sys.exit(0)
        if len(sys.argv) == 3 and sys.argv[1] == '--supervised':
            os.environ['BWA_DEBT_NIGHT'] = sys.argv[2]
            sys.exit(supervise([settings['python'], str(HERE / 'run.py'), '--worker'], settings['state']))
        night = night_identity(settings['timezone'])
        sys.exit(launch_service([settings['python'], str(HERE / 'run.py'), '--supervised', night], settings['state']))
    except Exception as exc:
        print(f'- BLOCKED: sweeper runtime prerequisite failed ({type(exc).__name__}).')
        sys.exit(1)
