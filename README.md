# Cloud Computing Midterm

Group B — Case 8: Facility Issue Reporting (Laporan Kerusakan Fasilitas Kampus). The revised Python backend is implemented and tested locally. Frontend and Docker integration remain; the existing Jenkinsfile still needs to be updated by its owner for the new case.

## Selected case

Case 8: **Laporan Kerusakan Fasilitas Kampus (Facility Issue Reporting)**. Students submit reports such as a broken AC or projector, view the report list, and delete resolved reports. The backend uses `/reports`, stores `facility_reports.json`, and expects the Docker named volume `facility-data`.

## Team

| Slot | Name | NIM | Role |
|---|---|---|---|
| A | Farrel (confirm full submission name) | TBD | Backend + initial repo setup |
| B | Ovi | 101012300191 | Frontend |
| C | Rizaldi | 101012300319| Docker, storage, networking |
| D | TBD | TBD | Jenkins, webhook, deployment |

Farrel owns the backend. The other three roles are awaiting team assignment.

## Run the backend locally

Requires Python 3.10 or newer; there are no third-party dependencies. From the repository folder:

```sh
DATA_DIR=./data PORT=8000 python3 app.py
```

The API listens on port 8000. Open `http://localhost:8000/reports` to see the JSON list. Stop it with Ctrl+C. The local `data/` folder is ignored by Git. Restart with the same directory to retain records.

Run the tests from a separate terminal:

```sh
python3 -m unittest discover -s tests -v
```

See [backend usage and walkthrough](docs/BACKEND.md) for request examples, design notes, and integration instructions.

## Plan and shared decisions

- [Four-person work plan](docs/TEAM_PLAN.md): ownership, acceptance checks, and schedule.
- [Backend usage and walkthrough](docs/BACKEND.md): local setup, API examples, and handoff.
- [Proposed API and integration contract](docs/CONTRACT.md): agree before coding.
- [GitHub setup](docs/GITHUB_SETUP.md): publish, invite collaborators, and use branches.
- [Demo and submission checklist](docs/DEMO.md): evidence required for the grade.
- [Message to send your group](docs/GROUP_MESSAGE.md): ready to adapt and send yourself.

## Target architecture

```mermaid
flowchart LR
  User[Browser] -->|HTTP on host port 8080| Nginx[frontend: Nginx]
  Nginx -->|/api/reports forwarded to backend:8000/reports| Python[backend: Python app.py]
  Host[Host frontend folder] -->|Bind mount| Nginx
  Python -->|JSON file| Volume[(facility-data named volume)]
  GitHub[GitHub main push] -->|Webhook| Jenkins[Jenkins]
  Jenkins -->|Checkout, Syntax Check, Build Image, Automated Deployment, Health Check| Docker[Docker Compose host]
```

Both app services will join the custom bridge network `app-net`. Backend traffic stays inside the Docker network; only Nginx needs a published app port. Nginx resolves `backend` through Docker DNS; browser JavaScript calls a same-origin URL.

## Required final files

| File | Owner |
|---|---|
| `app.py` | Backend |
| `frontend/index.html` | Frontend |
| `Dockerfile`, `docker-compose.yml`, `nginx.conf`, `.dockerignore` | Docker |
| `Jenkinsfile` | Jenkins |
| `README.md`, evidence, demo | All four, each documents their part |

The assignment names `index.html` without specifying a directory; this proposed layout keeps the bind-mounted frontend folder separate. Use the root instead if the lecturer requires that exact layout.

## Handoff after the case change

The backend now expects `title`, `location`, and `description` (required), plus optional `reporter`. See [the API contract](docs/CONTRACT.md) for examples. Frontend should use `/api/reports`; Nginx should forward that to `backend:8000/reports`. Docker should mount `facility-data` at `/var/lib/backend_data`.

The existing Jenkinsfile still refers to `/tasks`, `team-task-data`, and container port 5000. Its owner must align these with `/reports`, `facility-data`, and backend port 8000, or explicitly configure a different PORT. Its current skip-on-missing-file behavior and webhook setup still need verification. The backend revision does not complete that integration.

Old `tasks.json` data is left untouched and is not loaded as facility reports. No automatic migration is performed.

## Completion status

- [x] Select case 8 for Group B
- [ ] Confirm exact deadline
- [ ] Add four names/NIMs and assign owners
- [ ] Agree on API contract and deployment host
- [ ] Implement and verify all four roles
- [x] Implement backend and verify local API behavior
- [ ] Add verified full-stack and Jenkins installation instructions
- [ ] Record a 5–8 minute demo and add the video link
- [ ] Submit the repository link, README, and demo through the required campus channel

## Reference documentation

- Docker Compose networking: https://docs.docker.com/compose/how-tos/networking/
- Docker Compose volumes: https://docs.docker.com/reference/compose-file/volumes/
- Bind mounts: https://docs.docker.com/engine/storage/bind-mounts/
- Declarative Jenkins Pipeline: https://www.jenkins.io/doc/book/pipeline/syntax/
- GitHub push trigger: https://www.jenkins.io/doc/pipeline/steps/params/pipelinetriggers/

The source assignment is the supplied Cloud Computing Chunin Exam PDF. Do not put credentials, runtime JSON data, or the assignment PDF in Git unless you intend to share them.
