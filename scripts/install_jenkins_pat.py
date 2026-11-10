"""Validate a local classic PAT, then update the dedicated Jenkins credential."""
import argparse
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen
from urllib.parse import urlencode

from jenkins_control import Jenkins


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--token-file', type=Path, required=True)
    args = parser.parse_args()
    state = args.state_dir.resolve()
    token = args.token_file.read_text().strip()
    if not token.startswith('ghp_'):
        raise SystemExit('A GitHub classic PAT is required')
    request = Request('https://api.github.com/user', headers={
        'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
        'User-Agent': 'cloud-midterm-jenkins-setup'})
    with urlopen(request, timeout=20) as response:
        user = json.load(response)
        scopes = {s.strip() for s in response.headers.get('X-OAuth-Scopes', '').split(',')}
        expiration = response.headers.get('GitHub-Authentication-Token-Expiration', 'not reported')
    if not {'repo', 'admin:repo_hook'} <= scopes:
        raise SystemExit('Required scopes are repo and admin:repo_hook')
    expected = json.loads((state / 'runtime.json').read_text())['GITHUB_LOGIN']
    if user['login'] != expected:
        raise SystemExit('PAT account does not match the configured GitHub account')
    secret_file = state / 'secrets/github-token'
    previous = secret_file.read_bytes()
    secret_file.write_text(token)
    secret_file.chmod(0o600)
    # Allow Docker Desktop bind-mount propagation before the controller reads it.
    time.sleep(1)
    script = '''
import com.cloudbees.plugins.credentials.SystemCredentialsProvider
import com.cloudbees.plugins.credentials.domains.Domain
import com.cloudbees.plugins.credentials.CredentialsScope
import com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl

def store = SystemCredentialsProvider.getInstance().getStore()
def old = store.getCredentials(Domain.global()).find { it.id == 'github-cloud-midterm' }
assert old != null
String pat = new File('/run/secrets/github_token').text.trim()
assert pat.startsWith('ghp_')
def credential = new UsernamePasswordCredentialsImpl(CredentialsScope.GLOBAL,
    'github-cloud-midterm', 'GitHub classic PAT for midterm checkout and hooks',
    System.getenv('GITHUB_LOGIN'), pat)
assert store.updateCredentials(Domain.global(), old, credential)
println('Classic PAT installed in github-cloud-midterm')
'''
    try:
        result = Jenkins(state).request('/scriptText', urlencode({'script': script}).encode(),
                                        'application/x-www-form-urlencoded').decode()
        if 'Classic PAT installed' not in result:
            raise RuntimeError('Jenkins did not confirm credential replacement')
    except Exception:
        secret_file.write_bytes(previous)
        raise
    record = {'type': 'PAT classic', 'account': user['login'],
              'scopes': sorted(scopes), 'expiration': expiration,
              'jenkins_credential_id': 'github-cloud-midterm'}
    (state / 'credential-metadata.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))
    if args.token_file.resolve() != secret_file.resolve():
        args.token_file.unlink()
