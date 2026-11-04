# Proposed integration contract — agree before coding

This is a team design proposal, not a lecturer-specified JSON schema. It assumes case 6.

## Runtime agreement

| Item | Proposed value |
|---|---|
| Backend service / listen address | `backend`, `0.0.0.0:8000` |
| Frontend service / published address | `frontend`, host `http://localhost:8080` → Nginx port 80 |
| Custom bridge network | `app-net` |
| Named volume | `team-task-data` |
| Data file inside backend | `/var/lib/backend_data/tasks.json` |
| Browser API base | `/api/tasks` |
| Nginx upstream mapping | `/api/tasks` → `http://backend:8000/tasks`, retaining query parameters |
| Compose project name | `cloud-midterm`, stable across deployments |

Compose can prefix resource names with its project name. If literal engine resource names are needed for the demonstration, set explicit network/volume `name` values and use them consistently.

## API

Task fields: `title` (required nonempty string, max 200 characters), `assignee` (optional string, max 100), `note` (optional string, max 1000). Optional fields default to empty strings. The backend strips leading/trailing whitespace and rejects non-string field values. Do not add dates, status updates, authentication, or extra endpoints until core requirements work.

The backend implements this proposal. Unknown task fields are rejected with 400. Requests require `Content-Type: application/json` and a valid Content-Length; maximum body size is 16 KiB (larger bodies return 413). Unsupported methods on `/tasks` return 405. Team approval of the contract is still pending.

`GET /tasks` → 200:

```json
[{"title":"Configure Docker","assignee":"Member C","note":"Prove named-volume persistence"}]
```

Empty storage returns `[]`.

`POST /tasks`, `Content-Type: application/json`, body:

```json
{"title":"Configure Docker","assignee":"Member C","note":"Prove named-volume persistence"}
```

Returns 201 and the normalized created task object.

`DELETE /tasks?index=0` → 200:

```json
{"deleted":{"title":"Configure Docker","assignee":"Member C","note":"Prove named-volume persistence"}}
```

Errors use JSON such as `{"error":"index must be a non-negative integer"}`. Malformed JSON, non-object body, invalid fields, or missing/invalid/duplicate index: 400. Unknown route or out-of-range index: 404. Unexpected storage failure: 500 without exposing stack traces or overwriting existing data.

Delete uses the current zero-based array position, as specified by the case. Refresh the list after every successful mutation; serialize UI mutations to avoid accidental double clicks. This simple index scheme is intended for the class demonstration and is vulnerable to stale indices if several clients modify the list concurrently.

## Persistence expectations

Write UTF-8 JSON to the volume path; initialize an absent file only. Use a lock around in-process read-modify-write operations and atomic file replacement so simultaneous requests do not lose writes or leave partial JSON. A corrupt existing file should produce an observable error and retain the file for diagnosis.

## Tests and handoffs

- Backend owner supplies example requests and automated tests for the three methods, validation, and restart persistence.
- Frontend owner can build against the GET fixture above, then verify real requests through Nginx.
- Docker owner verifies POST → remove backend container → recreate → GET returns the same task through Nginx.
- Jenkins owner uses a non-mutating HTTP check of `/api/tasks`, verifies a 200 status and a JSON list, and waits/retries within a bounded timeout. Build checks must not create or delete demo data.
