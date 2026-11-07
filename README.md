# Cloud Computing Midterm

Status: the Python backend and Docker infrastructure (Nginx, Network, Storage Volume, Compose) are implemented and configured. Frontend and Jenkins integration remains. Case 6 is the working proposal; confirm it and the exact deadline with the group.

## Proposed case

Case 6: **Team Task & Note List**. It fits the required GET/POST/DELETE pattern with a small data model. The split also works for the other nine cases; change the resource path, data filename, and volume name together before coding.

## Team

| Slot | Name | NIM | Role |
|---|---|---|---|
| A | Farrel (confirm full submission name) | TBD | Backend + initial repo setup |
| B | TBD | TBD | Frontend |
| C | Rizal | TBD | Docker, storage, networking |
| D | TBD | TBD | Jenkins, webhook, deployment |

Farrel owns the backend. The other three roles are awaiting team assignment.

## Run the backend locally

Requires Python 3.10 or newer; there are no third-party dependencies. From the repository folder:

```sh
DATA_DIR=./data PORT=8000 python3 app.py
```

The API listens on port 8000. Open `http://localhost:8000/tasks` to see the JSON list. Stop it with Ctrl+C. The local `data/` folder is ignored by Git. Restart with the same directory to retain records.

Run the tests from a separate terminal:

```sh
python3 -m unittest discover -s tests -v
```

See [backend usage and walkthrough](docs/BACKEND.md) for request examples, design notes, and integration instructions.

## Menjalankan Aplikasi dengan Docker Compose (Rizal - Role C)

Seluruh stack (Frontend Nginx, Backend Python API, Custom Bridge Network `app-net`, dan Named Volume `team-task-data`) didefinisikan secara deklaratif di `docker-compose.yml`.

### 1. Menjalankan Seluruh Stack

Pastikan Docker Desktop aktif di mesin Anda, lalu jalankan:

```sh
docker compose up -d --build
```

Setelah kontainer berjalan:
- **Frontend Web UI:** Buka [http://localhost:8080](http://localhost:8080) di browser.
- **Backend API Direct / Jenkins Health Check:** [http://localhost:5000/tasks](http://localhost:5000/tasks).

Periksa status kontainer:
```sh
docker compose ps
```

### 2. Memeriksa Isolasi Custom Bridge Network (`app-net`)

Untuk memverifikasi bahwa kontainer terhubung dan terisolasi dalam bridge network `app-net`:
```sh
docker network inspect app-net
```
Di dalam Nginx, komunikasi ke Backend dilakukan via DNS name kontainer (`http://backend:5000/tasks`).

### 3. Pengujian Bind Mount (Live Reload Frontend)

Frontend memanfaatkan **Host Bind Mount** (`./frontend` di-mount ke `/usr/share/nginx/html`).
1. Buka [http://localhost:8080](http://localhost:8080) di browser.
2. Edit file `frontend/index.html` (misal ubah teks judul atau warna).
3. Simpan file lalu refresh browser.
4. Perubahan langsung terlihat **tanpa perlu rebuild image** atau restart kontainer.

### 4. Pengujian Data Immunity (Named Volume Persistence)

Fitur ini menjamin data tetap persisten di dalam Docker Named Volume `team-task-data` (`/var/lib/backend_data/tasks.json`):
1. Tambahkan sebuah tugas baru melalui UI di `http://localhost:8080` atau jalankan:
   ```sh
   curl -X POST http://localhost:8080/tasks \
     -H "Content-Type: application/json" \
     -d '{"title":"Uji Data Immunity","assignee":"Rizal","note":"Harus tetap ada setelah container backend dihapus"}'
   ```
2. Hapus kontainer backend secara paksa (simulasi container crash / dismantle):
   ```sh
   docker rm -f team-task-backend-container
   ```
3. Nyalakan kembali service backend:
   ```sh
   docker compose up -d backend
   ```
4. Refresh browser atau akses kembali `http://localhost:8080/tasks`.
5. **Hasil:** Data tugas tidak hilang karena tersimpan aman di dalam Named Volume `team-task-data`.

### 5. Menghentikan Stack

```sh
docker compose down
```
> [!NOTE]
> Jangan gunakan flag `-v` (`docker compose down -v`) jika ingin tetap mempertahankan data di dalam Named Volume untuk pengujian berikutnya.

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
- [x] Implement backend and verify local API behavior (Role A)
- [x] Implement Docker, Nginx, Named Volume, and Custom Bridge Network (Role C - Rizal)
- [ ] Implement and verify frontend (Role B)
- [ ] Verify Jenkins CI/CD pipeline & automated deployment (Role D)
- [ ] Record a 5–8 minute demo and add the video link
- [ ] Submit the repository link, README, and demo through the required campus channel

## Reference documentation

- Docker Compose networking: https://docs.docker.com/compose/how-tos/networking/
- Docker Compose volumes: https://docs.docker.com/reference/compose-file/volumes/
- Bind mounts: https://docs.docker.com/engine/storage/bind-mounts/
- Declarative Jenkins Pipeline: https://www.jenkins.io/doc/book/pipeline/syntax/
- GitHub push trigger: https://www.jenkins.io/doc/pipeline/steps/params/pipelinetriggers/

The source assignment is the supplied Cloud Computing Chunin Exam PDF. Do not put credentials, runtime JSON data, or the assignment PDF in Git unless you intend to share them.
