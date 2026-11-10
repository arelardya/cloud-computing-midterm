# Demo and submission checklist

Target recording length: 5–8 minutes. Aim for about 6 minutes 30 seconds.

| Time | Speaker | Evidence |
|---|---|---|
| 0:00–0:40 | Any / all introduced | Case, four names/NIMs, architecture diagram |
| 0:40–1:50 | Backend + frontend | GET/list, POST/add, DELETE/remove, asynchronous UI update; briefly show invalid input handling |
| 1:50–3:10 | Docker | Show named volume and custom network; add recognizable data, remove backend container, recreate it and prove data remains through the UI/API |
| 3:10–3:40 | Frontend + Docker | Edit bind-mounted UI text; refresh browser and show change without rebuilding the frontend image |
| 3:40–5:50 | Jenkins | Make a visible harmless code change, push/merge main, show webhook delivery, five successful stages, and the updated running application |
| 5:50–6:30 | All / closing speaker | Repo, reproducible setup instructions, contributions, and video/submission links |

Allow extra time up to 8 minutes for an uncut build. Rehearse the whole path before recording; use genuine logs and evidence from your actual deployment.

## Current rehearsal (10 November)

The local app is at `http://localhost:18080`. API, bind mount, container-removal persistence, and browser flows passed integration tests. Use README.md for commands. Jenkins/webhook footage and complete video still require the server access that will be provided later. Do not describe a manual Docker deployment as webhook-triggered CI/CD.

## Before recording

- [ ] Clean clone can start using the README instructions.
- [ ] Python API returns JSON and sensible 400/404 responses.
- [ ] UI lists, adds, and deletes without manual refresh after each operation.
- [ ] Network inspection shows both services on the custom bridge.
- [ ] Backend persists JSON in a named volume; frontend uses a host bind mount.
- [ ] Container removal/recreation preserves a recognizable record. Do not delete the volume.
- [ ] Nginx can still reach the recreated backend.
- [ ] An actual main push triggers Jenkins automatically via GitHub webhook.
- [ ] All five stages run and health check failure can fail the pipeline.
- [ ] No token values or credentials are visible in the recording.

## Final hand-in

- [ ] Repo contains `app.py`, `index.html`, `Dockerfile`, `docker-compose.yml`, `Jenkinsfile` (directory layout explained).
- [ ] README contains all four names/NIMs, selected case, architecture diagram, local setup, and Jenkins setup.
- [ ] Video lasts 5–8 minutes and includes UI/API, container-removal persistence, and automatic CI/CD.
- [ ] Lecturer can open both repository and video.
- [ ] Required links/files are submitted to LMS/portal before the confirmed cutoff.
