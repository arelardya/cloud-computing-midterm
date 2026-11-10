"""Exercise a disposable Compose stack; never touches the demo volume."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from health_check import check

ROOT = Path(__file__).resolve().parents[1]
identity = 'facility-test-' + uuid.uuid4().hex[:10]
env = {**os.environ, 'APP_PORT': '0', 'VOLUME_NAME': identity + '-data',
       'NETWORK_NAME': identity + '-net'}


def compose(*args, capture=False):
    return subprocess.run(['docker', 'compose', '-p', identity, *args], cwd=ROOT,
                          env=env, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def request(method='GET', path='/api/reports', body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(base + path, data=data, method=method,
                  headers={'Content-Type': 'application/json'})
    try:
        with urlopen(req, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


page = ROOT / 'frontend' / 'index.html'
original = page.read_bytes()
try:
    compose('up', '-d', '--build', '--wait', '--wait-timeout', '120')
    address = compose('port', 'frontend', '80', capture=True).strip()
    base = 'http://' + address
    check(base)
    assert request() == (200, [])
    first = {'title': 'AC mati', 'location': 'A101', 'description': 'Tidak menyala', 'reporter': 'Tim B'}
    second = {**first, 'title': 'Proyektor rusak'}
    assert request('POST', body=first) == (201, first)
    assert request('POST', body=second) == (201, second)
    assert request('DELETE', '/api/reports?index=1') == (200, {'deleted': second})
    assert request()[1] == [first], 'Delete must preserve the correct array item'
    assert request('POST', body={'title': ''})[0] == 400
    assert request(path='/api/missing')[0] == 404
    print('PASS: proxy GET/POST/DELETE, query forwarding, validation, and 404', flush=True)

    frontend_id = compose('ps', '-q', 'frontend', capture=True).strip()
    marker = '<!-- bind-mount-integration-proof -->'
    page.write_bytes(original + marker.encode())
    deadline = time.monotonic() + 15
    while True:
        with urlopen(base, timeout=5) as response:
            visible = marker in response.read().decode()
        if visible:
            break
        if time.monotonic() >= deadline:
            raise AssertionError('Bind-mounted edit did not become visible')
        time.sleep(0.5)
    assert compose('ps', '-q', 'frontend', capture=True).strip() == frontend_id
    page.write_bytes(original)
    print('PASS: frontend bind mount changes visible without rebuild/restart', flush=True)

    compose('rm', '-s', '-f', 'backend')
    compose('up', '-d', '--wait', '--wait-timeout', '90', 'backend')
    check(base)
    assert request()[1] == [first], 'Data must survive backend container removal'
    assert compose('ps', '-q', 'frontend', capture=True).strip() == frontend_id
    print('PASS: named-volume persistence and DNS recovery without restarting Nginx', flush=True)
    assert request('DELETE', '/api/reports?index=0')[0] == 200
    assert request() == (200, [])
    # Health checks must fail when the app is not available.
    compose('stop', 'backend')
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/health_check.py'), base, '--timeout', '2'],
                            capture_output=True, text=True)
    assert result.returncode != 0, 'A stopped backend must fail the health check'
    print('PASS: health check fails when backend is unavailable', flush=True)
finally:
    page.write_bytes(original)
    compose('down', '--volumes', '--remove-orphans')
