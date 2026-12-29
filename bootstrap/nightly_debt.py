#!/usr/bin/env python3
"""Provision one paused native Hermes job; never tick, resume, or edit other jobs."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from string import Template
from zoneinfo import ZoneInfo

NAME = 'bwa-nightly-tech-debt'
SOURCE = Path(__file__).resolve().parent
POLICIES = ('README.md', 'roles/REPOSITORY_AGENT.md', 'HYBRID_AGENT_KANBAN_WORKFLOW.md',
            'DELIVERY_MODEL.md', 'bootstrap/README.md', 'AUTOMATION_INVENTORY.md')


def command(argv, **kwargs):
    return subprocess.run(argv, check=True, text=True, capture_output=True,
                          timeout=60, **kwargs).stdout.strip()


def outside_git(path):
    """Reject worktrees, bare repositories and Git metadata; errors fail closed."""
    parent = path.resolve()
    if '.git' in parent.parts:
        raise ValueError('Generated state must not be in Git metadata')
    while not parent.exists():
        parent = parent.parent
    result = subprocess.run(['git', '-C', str(parent), 'rev-parse', '--absolute-git-dir'],
                            capture_output=True, text=True, timeout=10,
                            env=dict(os.environ, LC_ALL='C'))
    if result.returncode == 0:
        raise ValueError('Generated state must be outside every Git repository')
    if 'not a git repository' not in result.stderr:
        raise RuntimeError('Could not verify external state location')


def verified_repo(path, name):
    path = Path(path).expanduser().resolve(strict=True)
    top = command(['git', '-C', str(path), 'rev-parse', '--show-toplevel'])
    if Path(top).resolve() != path:
        raise ValueError('Repository path must name its root: ' + name)
    remote = command(['git', '-C', str(path), 'remote', 'get-url', 'origin'])
    if remote not in (f'https://github.com/darkstar4401/{name}.git',
                      f'https://github.com/darkstar4401/{name}',
                      f'git@github.com:darkstar4401/{name}.git'):
        raise ValueError('Unexpected origin for ' + name)
    return path


def prepare(args):
    team = verified_repo(SOURCE.parent, 'BWA_Team')
    backend = verified_repo(args.backend, 'Newsletter_Backend')
    dashboard = verified_repo(args.dashboard, 'BWA_Stock_Dashboard')
    home = Path(args.hermes_home).expanduser().resolve(strict=True)
    if (home.parent.name == 'profiles' and
            (home.parent.parent / 'config.yaml').is_file()):
        raise ValueError('Only the default Hermes home is supported')
    state = Path(args.state_dir).expanduser().resolve()
    outside_git(state)
    outside_git(home)
    if (state == home or state in home.parents
            or state.is_relative_to(home / 'scripts')):
        raise ValueError('Use a dedicated external state directory')
    ZoneInfo(args.timezone)
    python_path = Path(args.python).expanduser().absolute()
    if not python_path.is_file() or not os.access(python_path, os.X_OK):
        raise ValueError('Hermes Python must be an existing executable')
    python = str(python_path)  # preserve the venv symlink; resolving changes sys.prefix
    command([python, '-c', 'import psutil; from run_agent import AIAgent; '
             'from hermes_cli.runtime_provider import resolve_runtime_provider'])
    # Fetch/read only; no checkout, reset or pull of the primary workspace.
    command(['git', '-C', str(team), 'fetch', 'origin', 'refs/heads/main'])
    sha = command(['git', '-C', str(team), 'rev-parse', 'HEAD'])
    command(['git', '-C', str(team), 'merge-base', '--is-ancestor', sha, 'FETCH_HEAD'])
    if command(['git', '-C', str(team), 'status', '--porcelain', '--untracked-files=all',
                '--', 'bootstrap']):
        raise ValueError('Bootstrap source must be clean and merged before installation')
    return dict(team=str(team), backend=str(backend), dashboard=str(dashboard),
                home=str(home), state=str(state), timezone=args.timezone,
                python=python, source_sha=sha, board='bwa-rb01')


def job_rows(home):
    # CLI has no JSON list option. Read only; writes always use supported CLI.
    path = home / 'cron/jobs.json'
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    rows = data['jobs'] if isinstance(data, dict) else data
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('Invalid native cron store; refusing repair')
    return rows


def managed_jobs(home):
    return [j for j in job_rows(home)
            if j.get('name', '').casefold() == NAME
            or str(j.get('script') or '').startswith(NAME + '/')]


def matches(job, spec):
    expected = {'name': NAME, 'script': spec['script'], 'no_agent': True,
                'deliver': 'local', 'workdir': spec['state'],
                'interpreter': spec['python'], 'timezone': spec['timezone'],
                'catch_up': False, 'grace_minutes': 0, 'wrap_response': False}
    return (all(job.get(k) == v for k, v in expected.items())
            and job.get('schedule', {}).get('expr') == '0 2 * * *'
            and not job.get('prompt') and not job.get('model')
            and not job.get('provider') and not job.get('monitor_script')
            and not job.get('monitor_url') and not job.get('skills')
            and not job.get('context_from')
            and job.get('repeat', {}).get('times') is None)


def install(settings, run=command):
    """Identity by exact name AND content-addressed script; conflict is fail-closed."""
    home, state = Path(settings['home']), Path(settings['state'])
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    (home / 'cron').mkdir(parents=True, exist_ok=True)
    with (home / 'cron' / '.bwa-nightly-debt-install.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        policies = {'team/' + path: command(['git', '-C', settings['team'], 'show',
                    settings['source_sha'] + ':' + path]) + '\n' for path in POLICIES}
        prompt_source = command(['git', '-C', settings['team'], 'show',
                                 settings['source_sha'] + ':bootstrap/nightly-debt/prompt.md']) + '\n'
        prompt = Template(prompt_source).substitute(
            TEAM='${POLICY_ROOT}', BACKEND=settings['backend'],
            DASHBOARD=settings['dashboard'], STATE=settings['state'])
        config = json.dumps(settings, sort_keys=True, indent=2) + '\n'
        worker = command(['git', '-C', settings['team'], 'show',
                          settings['source_sha'] + ':bootstrap/nightly-debt/run.py']) + '\n'
        digest = hashlib.sha256((prompt + config + worker + json.dumps(policies, sort_keys=True)).encode()).hexdigest()
        script = f'{NAME}/{digest}/run.py'
        spec = dict(settings, script=script)
        existing = managed_jobs(home)
        if len(existing) > 1:
            raise ValueError('Duplicate nightly jobs: reconcile IDs manually; no edits made')
        if existing and not matches(existing[0], spec):
            raise ValueError('Existing nightly job differs: operator reconciliation required')
        dest = home / 'scripts' / NAME / digest
        payload = {'prompt.md': prompt, 'config.json': config, 'run.py': worker, **policies}
        # Refuse drift or symlinks instead of overwriting an installed executable.
        for parent in [home / 'scripts', home / 'scripts' / NAME, dest]:
            if parent.is_symlink():
                raise ValueError('Symlink in managed installation path')
        for name, content in payload.items():
            p = dest / name
            if any(parent.is_symlink() for parent in p.parents if parent.is_relative_to(dest)):
                raise ValueError('Symlink in nested managed installation path')
            if p.is_symlink() or (p.exists() and p.read_text() != content):
                raise ValueError('Installed bundle drift; refusing overwrite')
        if existing:
            if not all((dest / n).is_file() for n in payload):
                raise ValueError('Existing job bundle is incomplete')
            return existing[0]['id'], 'unchanged (enabled/paused state preserved)'
        dest.mkdir(parents=True, exist_ok=True, mode=0o700)
        for name, content in payload.items():
            p = dest / name
            p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            if not p.exists():
                with p.open('x') as f:
                    f.write(content)
                p.chmod(0o600)
        env = {k: v for k, v in os.environ.items()
               if not k.startswith('HERMES_KANBAN_') and k not in ('GH_TOKEN', 'GITHUB_TOKEN', 'HERMES_PROFILE')}
        env['HERMES_HOME'] = str(home)
        argv = ['hermes', 'cron', 'create', '0 2 * * *', '--name', NAME,
                '--script', script, '--no-agent', '--deliver', 'local',
                '--workdir', str(state), '--interpreter', settings['python'],
                '--timezone', settings['timezone'], '--catch-up', 'off',
                '--grace-minutes', '0', '--no-wrap-response', '--paused',
                '--paused-reason', 'Merged source installed; operator runtime acceptance and resume required']
        # On uncertain failure retain bundle/job, never retry a write in this invocation.
        run(argv, env=env)
        rows = managed_jobs(home)
        if len(rows) != 1 or not matches(rows[0], spec) or rows[0].get('enabled') is not False:
            raise ValueError('Cron readback mismatch; inspect exact job before any retry')
        return rows[0]['id'], 'created paused'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend', required=True)
    parser.add_argument('--dashboard', required=True)
    parser.add_argument('--state-dir', required=True)
    parser.add_argument('--timezone', required=True, help='Explicit local IANA zone')
    parser.add_argument('--hermes-home', default=os.environ.get('HERMES_HOME', str(Path.home() / '.hermes')))
    parser.add_argument('--python', required=True, help='Existing Hermes Python interpreter')
    args = parser.parse_args()
    try:
        job, status = install(prepare(args))
        print(f'{NAME}: {job}: {status}')
    except Exception as exc:
        # Commands/runtime exceptions can include credentials: only print the type.
        print(f'Nightly installer blocked ({type(exc).__name__}); no activation attempted', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
