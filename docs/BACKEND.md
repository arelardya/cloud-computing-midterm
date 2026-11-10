# Backend usage and handoff

Owner: Farrel. Group B, case 8: Laporan Kerusakan Fasilitas Kampus (Facility Issue Reporting).

## Start and test

Requires Python 3.10+ and no installed packages. Run from the repository directory:

```sh
DATA_DIR=./data PORT=8000 python3 app.py
```

The process binds to `0.0.0.0:8000`, accepting connections from the host/network. Use it for the classroom/local app; the final Docker configuration should publish Nginx and keep backend access within the app network.

In a second terminal:

```sh
curl -i http://localhost:8000/reports

curl -i -X POST http://localhost:8000/reports \
  -H 'Content-Type: application/json' \
  -d '{"title":"AC mati","location":"Ruang A101","description":"AC tidak menyala","reporter":"Farrel"}'

curl -i http://localhost:8000/reports

curl -i -X DELETE 'http://localhost:8000/reports?index=0'
```

List returns 200 and an array, add returns 201 and the new object, and delete returns 200 with the removed object under `deleted`. Index is the current zero-based position in the GET list. See CONTRACT.md for exact fields and errors.

Validation example, expected 400:

```sh
curl -i -X POST http://localhost:8000/reports \
  -H 'Content-Type: application/json' -d '{"title":""}'
```

Unknown route, expected 404:

```sh
curl -i http://localhost:8000/missing
```

## Automated verification

```sh
python3 -m unittest discover -s tests -v
```

Seven tests exercise real HTTP requests, covering CRUD, normalization, invalid bodies and indices, status codes, persistence across a server restart and fresh interpreter, corrupt-file preservation, concurrent POST requests, and the new storage filename with the old `/tasks` route rejected. They use temporary directories and an ephemeral loopback port; demo data is not touched.

Result on 10 November 2026: all seven tests passed using Python 3.14 locally and Python 3.11 in the backend image. The declared minimum of Python 3.10 has not been separately tested. Frontend and Docker persistence integration passed; live Jenkins deployment and GitHub push-triggered build #2 passed. See evidence/VERIFICATION.md.

## How the code works

1. `main()` reads `DATA_DIR` and `PORT`, creates the store, and starts the HTTP server.
2. `ReportHandler` checks the route and method, parses incoming JSON, validates report fields, and sends JSON responses.
3. `ReportStore` reads/writes `facility_reports.json`; it locks the complete read-modify-write sequence to avoid lost writes between server threads.
4. Writes go to a temporary file in the same directory, are flushed, then replace the original file atomically. Corrupt existing data produces 500 and is retained rather than silently reset.

Use one backend process/replica per data directory. The lock coordinates threads in one process, not multiple containers. Index-based deletion can target the wrong report if another client changes list positions between fetching and deleting; refresh the list after each mutation and avoid concurrent demo clients.

## Teammate integration

**Frontend owner:** consume the array from `GET /api/reports` through Nginx. POST the documented report object, then fetch again; DELETE using the displayed item's array index, then fetch again. Use DOM text properties for user input and show API error messages. The backend intentionally does not enable CORS because the planned proxy keeps requests on the same origin.

**Docker owner:** start with `python3 app.py`, listen on internal port 8000, mount `facility-data` at `/var/lib/backend_data`, and ensure the runtime user can write there. Without `DATA_DIR`, that is the default location. Proxy `/api/reports` to `backend:8000/reports` and preserve query parameters. There is no database dependency or requirements.txt to install.

**Jenkins owner:** syntax-check with `python3 -m py_compile app.py`, then run the unit tests. The post-deploy health check should GET `/api/reports` through Nginx, require 200, and parse a JSON list. Do not mutate application data during the health check.

## Persistence demo

Local rehearsal: add a recognizable report, stop the process, restart it with the same DATA_DIR, and GET the list. For the graded Docker demonstration, repeat after removing and recreating the backend container while retaining its named volume. Local restart tests alone do not establish named-volume correctness.

## What to explain in the presentation

“Our Python server supports GET, POST, and DELETE for reports. It validates incoming JSON and returns clear HTTP status codes. Records live in a JSON file at the volume mount path, so replacing the backend container retains them. A lock prevents overlapping requests from losing updates, and atomic replacement avoids partially written JSON.”

## Change from case 6

Reports require `title`, `location`, and `description`; `reporter` is optional. Old `assignee` and `note` fields are no longer accepted. Existing `tasks.json` is not modified or imported. `/tasks` now returns 404; the only application resource is `/reports`.

The integrated Jenkinsfile uses the reports API through Nginx. Compose keeps the backend internal on port 8000 and publishes Nginx on 18080 by default. DATA_DIR remains unchanged. See JENKINS_SETUP.md for the remaining server configuration.

Walk through `handle_api`, `validate_report`, and `ReportStore` so you can explain the request-to-file flow and answer questions.
