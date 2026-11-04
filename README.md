# Cloud Computing Midterm — Planning Starter

Status: planning only. Case, owners, and deadline are awaiting team agreement. This repository does not yet contain a runnable application.

## Proposed case

Case 6: **Team Task & Note List**. It fits the required GET/POST/DELETE pattern with a small data model. The split also works for the other nine cases; change the resource path, data filename, and volume name together before coding.

## Team

| Slot | Name | NIM | Role |
|---|---|---|---|
| A | TBD | TBD | Backend |
| B | TBD | TBD | Frontend |
| C | TBD | TBD | Docker, storage, networking |
| D | TBD | TBD | Jenkins, webhook, deployment |

These slots are proposed roles, not assigned people. The repo creator may choose any role.

## Plan and shared decisions

- [Four-person work plan](docs/TEAM_PLAN.md): ownership, acceptance checks, and schedule.
- [Proposed API and integration contract](docs/CONTRACT.md): agree before coding.
- [GitHub setup](docs/GITHUB_SETUP.md): publish, invite collaborators, and use branches.
- [Demo and submission checklist](docs/DEMO.md): evidence required for the grade.
- [Message to send your group](docs/GROUP_MESSAGE.md): ready to adapt and send yourself.

## Target architecture

```mermaid
flowchart LR
  User[Browser] -->|HTTP on host port 8080| Nginx[frontend: Nginx]
  Nginx -->|/api/tasks forwarded to backend:8000/tasks| Python[backend: Python app.py]
  Host[Host frontend folder] -->|Bind mount| Nginx
  Python -->|JSON file| Volume[(team-task-data named volume)]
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

## Completion status

- [ ] Agree on case and exact deadline
- [ ] Add four names/NIMs and assign owners
- [ ] Agree on API contract and deployment host
- [ ] Implement and verify all four roles
- [ ] Replace this planning README with verified local and Jenkins installation instructions
- [ ] Record a 5–8 minute demo and add the video link
- [ ] Submit the repository link, README, and demo through the required campus channel

## Reference documentation

- Docker Compose networking: https://docs.docker.com/compose/how-tos/networking/
- Docker Compose volumes: https://docs.docker.com/reference/compose-file/volumes/
- Bind mounts: https://docs.docker.com/engine/storage/bind-mounts/
- Declarative Jenkins Pipeline: https://www.jenkins.io/doc/book/pipeline/syntax/
- GitHub push trigger: https://www.jenkins.io/doc/pipeline/steps/params/pipelinetriggers/

The source assignment is the supplied Cloud Computing Chunin Exam PDF. Do not put credentials, runtime JSON data, or the assignment PDF in Git unless you intend to share them.
