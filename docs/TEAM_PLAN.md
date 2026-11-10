# Four-person work plan

Current status (10 November): frontend/backend/Docker integrated and tested; Jenkins rebuilt locally; webhook-triggered build #2 succeeded. The original schedule below is retained as the initial plan, not a claim of completion. Current instructions: README.md and docs/JENKINS_SETUP.md.

## Scope

Build one small fullstack app using Python, plain HTML/JS, Nginx, Docker Compose, JSON persistence in a named volume, and a GitHub-triggered Jenkins pipeline. Avoid adding authentication, a database server, a JS framework, or extra features before the required demo works.

The rubric gives backend 20%, frontend 15%, Docker/storage 25%, Jenkins 25%, and documentation/demo 15%. Documentation is shared work; giving one person only documentation leaves the infrastructure work overloaded.

## Ownership and definition of done

Confirmed owner: Farrel takes role A (backend) and initial repo setup. Frontend: Ovi (oviorlanda); Docker: Rizaldi (flyingsundaman); Jenkins: rydenboky. Group B selected case 8, Facility Issue Reporting, on 8 November 2026. Use `/reports`, `facility_reports.json`, and named volume `facility-data`; refer to the updated CONTRACT.md.

| Role | Files / responsibility | Acceptance checks | Documentation / demo contribution |
|---|---|---|---|
| A — Backend | `app.py`, backend tests; JSON GET/POST/DELETE, validation, persistent file writes | Valid JSON/status codes; bad body/index gets 400; absent item/path gets 404; data survives process restart; no silent reset on corrupt data | API examples, error behavior, storage path; explain API |
| B — Frontend | `frontend/index.html` and optional plain CSS/JS | List/add/delete with `fetch`; list updates without manual refresh; visible loading/errors; user text rendered safely; no console errors | UI instructions and screenshots; demonstrate user flow |
| C — Docker | `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `nginx.conf` | Two services on custom bridge; Nginx proxies to service name; named volume persists after backend removal; frontend bind-mount edit appears without image rebuild; clean clone starts | Architecture diagram, local setup, persistence and bind-mount evidence |
| D — Jenkins | `Jenkinsfile`, job configuration, credentials, GitHub webhook, deployment host | Declarative pipeline with Checkout → Syntax Check → Build Image → Automated Deployment → Health Check; push to main triggers a successful deployment; failed health check fails build | Jenkins install/config steps and screenshots; demonstrate push → deployment |

Each person owns their files and reviews one teammate's PR. Suggested review ring: A reviews B, B reviews C, C reviews D, D reviews A. Help each other at integration, but record actual contributions honestly.

## How to choose your role

| Your preference | Best fit | Workload / dependency |
|---|---|---|
| A clear coding task you can finish and test independently | Backend | Medium; define the API first so frontend can work |
| Visual work and quick feedback | Frontend | Medium; add browser/error testing and demo assembly to balance the smaller rubric share |
| Learning the main Docker concepts assessed in class | Docker | Medium–high; central integration role; pairs with Jenkins |
| Automation, debugging tools, and access to the deployment machine | Jenkins | High variability; start immediately because credentials, networking, and host setup can block progress |

Suggested default for the repo creator: backend plus initial coordination, if no stronger preference. Repo creation does not make you responsible for implementing all other roles. Prefer Docker instead if your goal is to practice the core cloud material. Give Jenkins to someone who can access and keep the demo host available.

## Schedule for the remainder of this week

Planning date: Wednesday, 4 November 2026, Asia/Jakarta. The exact class deadline is unconfirmed. This is a proposed schedule through Sunday, 8 November; compress it if submission is earlier. Finish the demo at least a day before the actual cutoff where possible.

| Target | All-team checkpoint | Parallel work |
|---|---|---|
| Wed 4 Nov | Pick case, roles, deadline, API shape, and deployment host; publish repo | A starts API; B uses agreed sample JSON; C starts Compose/Nginx; D proves Jenkins and webhook connectivity |
| Thu 5 Nov | First working local integration | A/B merge usable flows; C demonstrates mounts/network; D reaches first automated test/build |
| Fri 6 Nov | Complete push-to-deploy path | Verify main webhook, stable deployment paths, volume survival, frontend live edit, failed input handling |
| Sat 7 Nov | Feature freeze, fresh-clone rehearsal, record video | Each member finishes README section and speaks in demo; resolve broken instructions |
| Sun 8 Nov, only if deadline allows | Final submission buffer | Check repo permissions, video access, names/NIMs, required files, and submit |

Start Jenkins on day one; do not wait for the application to be finished. A hello-world pipeline and webhook delivery can validate connectivity first.

## Shared decisions to settle before implementation

1. Exact LMS cutoff and video submission method.
2. Case 8 is selected. The case list explicitly provides `/reports` for this case; implementation uses that path rather than the generic `/messages` example.
3. One deployment host, its OS, Docker/Compose availability, and Jenkins agent access.
4. GitHub repo owner/visibility and all collaborator usernames.
5. API field names and response shapes in CONTRACT.md.
6. Stable Compose project name and persistent host deployment directory, shared by Docker/Jenkins owners.

## Integration pitfalls to resolve together

- The browser cannot resolve Docker's `backend` service name. Use a same-origin Nginx proxy.
- Bind mounts refer to the Docker daemon host. A Jenkins container workspace path may not exist on that host; use an agreed host checkout/deployment path and document it.
- Keep a stable Compose project name so builds reuse the intended volume. Never use `docker compose down -v` in normal deployment or the persistence demonstration.
- Nginx may retain an old backend IP after recreation. Test proxy access after backend removal and configure DNS refresh or restart Nginx as needed.
- The pipeline must fail when a health check fails; a logged error followed by success is insufficient.
- Keep the deployment checkout available because Nginx reads frontend files from its bind mount. Avoid cleanup that removes those live files.
- A private repo requires lecturer access. Store the assignment's required PAT in Jenkins Credentials; never in files, screenshots, commits, or chat.

## Suggested GitHub issues

Create four implementation issues using the role rows above, plus one shared issue for integration/demo. Assign after the group agrees; do not infer names from these slots. Close issues only after acceptance evidence is attached.
