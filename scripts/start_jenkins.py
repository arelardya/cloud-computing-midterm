"""Start the project's authenticated local Jenkins; keep secrets outside Git."""
import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[1]


def prepare(state, pat_file=None):
    state = state.resolve()
    if state == ROOT or ROOT in state.parents:
        raise ValueError('Jenkins state/secrets must be outside the repository')
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    secret_dir = state / 'secrets'
    secret_dir.mkdir(exist_ok=True, mode=0o700)
    (state / 'home').mkdir(exist_ok=True)
    for name in ('admin-password', 'webhook-secret'):
        file = secret_dir / name
        if not file.exists():
            file.write_text(secrets.token_urlsafe(32))
        file.chmod(0o600)
    token_file = secret_dir / 'github-token'
    if not token_file.exists():
        if pat_file is None:
            raise ValueError('First setup requires --pat-file pointing to a classic PAT outside Git')
        token = pat_file.read_text().strip()
        if not token.startswith('ghp_'):
            raise ValueError('A GitHub classic PAT is required')
        token_file.write_text(token)
    token_file.chmod(0o600)
    login = subprocess.check_output(['gh', 'api', 'user', '--jq', '.login'], text=True).strip()
    config = {'JENKINS_HOME_DIR': str(state / 'home'), 'JENKINS_SECRETS_DIR': str(secret_dir),
              'GITHUB_LOGIN': login}
    (state / 'runtime.json').write_text(json.dumps(config, indent=2) + '\n')
    return config


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--pat-file', type=Path, help='Classic PAT file, required only for first setup')
    args = parser.parse_args()
    env = {**os.environ, **prepare(args.state_dir, args.pat_file)}
    network = subprocess.run(['docker', 'network', 'inspect', 'app-net'],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if network.returncode != 0:
        subprocess.run(['docker', 'network', 'create', '--driver', 'bridge', 'app-net'], check=True)
    subprocess.run(['docker', 'compose', '-f', 'compose.jenkins.yml', 'up', '-d', '--build'],
                   cwd=ROOT, env=env, check=True)
    # A quick tunnel may be invalid after laptop sleep. Refresh it on startup.
    subprocess.run(['docker', 'compose', '-f', 'compose.jenkins.yml', 'restart', 'tunnel'],
                   cwd=ROOT, env=env, check=True)
    from jenkins_control import Jenkins, publish_hook
    ready = False
    for _ in range(90):
        try:
            Jenkins(args.state_dir.resolve()).status()
            ready = True
            break
        except (URLError, OSError):
            time.sleep(2)
    if not ready:
        raise SystemExit('Jenkins did not become ready; inspect controller logs')
    for attempt in range(30):
        try:
            publish_hook(args.state_dir.resolve())
            break
        except (RuntimeError, URLError, OSError):
            if attempt == 29:
                raise
            time.sleep(2)
    print('Jenkins: http://localhost:18082 — username admin')
    print('Password is stored locally in the state directory secrets/admin-password (not in Git).')
    print('Use runtime.json values for later compose.jenkins.yml commands.')
