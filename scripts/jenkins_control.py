"""Operate the dedicated local Jenkins without printing credentials."""
import argparse
import base64
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPCookieProcessor, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:18082'


class Jenkins:
    def __init__(self, state):
        self.state = state
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))
        password = (state / 'secrets/admin-password').read_text().strip()
        self.authorization = 'Basic ' + base64.b64encode(('admin:' + password).encode()).decode()
        self.crumb = None

    def request(self, path, data=None, content_type=None):
        headers = {'Authorization': self.authorization}
        if data is not None:
            if self.crumb is None:
                self.crumb = json.loads(self.request('/crumbIssuer/api/json'))
            headers[self.crumb['crumbRequestField']] = self.crumb['crumb']
        if content_type:
            headers['Content-Type'] = content_type
        with self.opener.open(Request(BASE + path, data=data, headers=headers), timeout=30) as response:
            return response.read()

    def status(self):
        return json.loads(self.request('/job/cloud-midterm/api/json?tree=name,lastBuild[number,building,result,url],inQueue'))


def runtime_env(state):
    return {**os.environ, **json.loads((state / 'runtime.json').read_text())}


def publish_hook(state):
    logs = subprocess.check_output(['docker', 'compose', '-f', 'compose.jenkins.yml', 'logs', '--no-color', 'tunnel'],
                                   cwd=ROOT, env=runtime_env(state), stderr=subprocess.STDOUT, text=True)
    matches = re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com', logs)
    if not matches:
        raise RuntimeError('Tunnel URL is not available yet; retry after the tunnel starts')
    base_url = matches[-1]
    try:
        with urlopen(base_url + '/', timeout=10) as response:
            raise RuntimeError('Webhook gateway unexpectedly exposes the public root')
    except HTTPError as error:
        if error.code != 404:
            raise RuntimeError('Tunnel is not ready; restart it and retry') from error
    url = base_url + '/github-webhook/'
    payload = {'name': 'web', 'active': True, 'events': ['push'],
               'config': {'url': url, 'content_type': 'json', 'insecure_ssl': '0',
                          'secret': (state / 'secrets/webhook-secret').read_text().strip()}}
    record = state / 'webhook.json'
    hook = json.loads(record.read_text()) if record.exists() else None
    suffix = '/' + str(hook['id']) if hook else ''
    result = subprocess.run(['gh', 'api', '--method', 'PATCH' if hook else 'POST',
                             'repos/arelardya/cloud-computing-midterm/hooks' + suffix, '--input', '-'],
                            input=json.dumps(payload), text=True, capture_output=True, check=True,
                            env={**os.environ, 'GH_TOKEN': (state / 'secrets/github-token').read_text().strip()})
    response = json.loads(result.stdout)
    public = {'id': response['id'], 'url': url, 'active': response['active']}
    record.write_text(json.dumps(public, indent=2) + '\n')
    print(json.dumps(public))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--min-build', type=int, default=1)
    parser.add_argument('action', choices=['status', 'linter', 'build', 'wait', 'publish-hook'])
    args = parser.parse_args()
    state = args.state_dir.resolve()
    if args.action == 'publish-hook':
        publish_hook(state)
    else:
        j = Jenkins(state)
        if args.action == 'status':
            print(json.dumps(j.status()))
        elif args.action == 'linter':
            boundary = '----facility-jenkins-validation'
            body = ('--' + boundary + '\r\nContent-Disposition: form-data; name="jenkinsfile"\r\nContent-Type: text/plain\r\n\r\n').encode()
            body += (ROOT / 'Jenkinsfile').read_bytes() + ('\r\n--' + boundary + '--\r\n').encode()
            response = j.request('/pipeline-model-converter/validate', body, 'multipart/form-data; boundary=' + boundary).decode()
            print(response.strip())
            if 'successfully validated' not in response:
                raise SystemExit(1)
        elif args.action == 'build':
            j.request('/job/cloud-midterm/build', b'')
            print('Build queued')
        else:
            deadline = time.monotonic() + 900
            last = None
            while time.monotonic() < deadline:
                status = j.status()
                if status != last:
                    print(json.dumps(status), flush=True)
                    last = status
                build = status.get('lastBuild')
                if build and build['number'] >= args.min_build and not build['building'] and not status.get('inQueue'):
                    raise SystemExit(0 if build['result'] == 'SUCCESS' else 1)
                time.sleep(5)
            raise SystemExit('Timed out waiting for build')
