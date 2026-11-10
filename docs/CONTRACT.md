# API contract — Facility Issue Reporting

Group B selected case 8, Laporan Kerusakan Fasilitas Kampus. The backend implements the following schema; frontend, Docker, and Jenkins owners should align with it. Field names are team design choices, not a lecturer-specified JSON schema.

## Runtime agreement

| Item | Proposed value |
|---|---|
| Backend service / listen address | `backend`, `0.0.0.0:8000` |
| Frontend service / published address | `frontend`, host `http://localhost:18080` → Nginx port 80 |
| Custom bridge network | `app-net` |
| Named volume | `facility-data` |
| Data file inside backend | `/var/lib/backend_data/facility_reports.json` |
| Browser API base | `/api/reports` |
| Nginx upstream mapping | `/api/reports` → `http://backend:8000/reports`, retaining query parameters |
| Compose project name | `cloud-midterm`, stable across deployments |

Compose can prefix resource names with its project name. If literal engine resource names are needed for the demonstration, set explicit network/volume `name` values and use them consistently.

## API

Report fields:

| Field | Meaning | Validation |
|---|---|---|
| `title` | Short issue title, e.g. AC mati | Required, nonempty string, max 200 characters |
| `location` | Building/room/facility location | Required, nonempty string, max 200 characters |
| `description` | Details of the damage | Required, nonempty string, max 2000 characters |
| `reporter` | Name of person reporting | Optional string, max 100 characters; defaults to empty string |

The backend strips leading/trailing whitespace and rejects non-string field values. Resolved reports are removed using DELETE; no separate status/update operation is required.

Unknown report fields are rejected with 400. Requests require `Content-Type: application/json` and a valid Content-Length; maximum body size is 16 KiB (larger bodies return 413). Unsupported methods on `/reports` return 405.

`GET /reports` → 200:

```json
[{"title":"AC mati","location":"Ruang A101","description":"AC tidak menyala","reporter":"Farrel"}]
```

Empty storage returns `[]`.

`POST /reports`, `Content-Type: application/json`, body:

```json
{"title":"AC mati","location":"Ruang A101","description":"AC tidak menyala","reporter":"Farrel"}
```

Returns 201 and the normalized created report object.

`DELETE /reports?index=0` → 200:

```json
{"deleted":{"title":"AC mati","location":"Ruang A101","description":"AC tidak menyala","reporter":"Farrel"}}
```

Errors use JSON such as `{"error":"index must be a non-negative integer"}`. Malformed JSON, non-object body, invalid fields, or missing/invalid/duplicate index: 400. Unknown route or out-of-range index: 404. Unexpected storage failure: 500 without exposing stack traces or overwriting existing data.

Delete uses the current zero-based array position, as specified by the case. Refresh the list after every successful mutation; serialize UI mutations to avoid accidental double clicks. This simple index scheme is intended for the class demonstration and is vulnerable to stale indices if several clients modify the list concurrently.

## Persistence expectations

Write UTF-8 JSON to the volume path; initialize an absent file only. Use a lock around in-process read-modify-write operations and atomic file replacement so simultaneous requests do not lose writes or leave partial JSON. A corrupt existing file should produce an observable error and retain the file for diagnosis.

## Tests and handoffs

- Backend owner supplies example requests and automated tests for the three methods, validation, and restart persistence.
- Frontend owner can build against the GET fixture above, then verify real requests through Nginx.
- Docker owner verifies POST → remove backend container → recreate → GET returns the same report through Nginx.
- Jenkins owner uses a non-mutating HTTP check of `/api/reports`, verifies a 200 status and a JSON list, and waits/retries within a bounded timeout. Build checks must not create or delete demo data.

## Case-change compatibility

`/tasks` is no longer supported and returns 404. The backend opens `facility_reports.json` only; existing `tasks.json` is left untouched. Do not reuse old task fixtures as reports. The integrated Jenkinsfile now deploys this stack and checks `/api/reports` through Nginx on APP_PORT (default 18080). Live Jenkins/webhook verification passed on 10 November 2026, including an automatic successful build #2.
