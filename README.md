# Laporan Kerusakan Fasilitas Kampus

Kelompok B — Cloud Computing UTS, studi kasus 8. Aplikasi menerima laporan fasilitas rusak, menampilkan daftar laporan, dan menghapus laporan yang sudah selesai.

Frontend, backend, dan Docker sudah terintegrasi dan diuji. Jenkins lokal khusus proyek aktif di port 18082. Build #4 memakai PAT classic, dipicu GitHub push, dan SUCCESS pada kelima stage; tampilan ter-update dan data bertahan. Bukti API dan screenshot tersedia pada hasil pengujian. Lihat [hasil pengujian](docs/evidence/VERIFICATION.md).

## Anggota dan kontribusi

| Nama / GitHub | NIM | Bagian |
|---|---|---|
| Farrel Ardya Ghalyndra / arelardya | 101012330102 | Backend, setup repo, integrasi |
| Ovi Orlanda Br Ginting / oviorlanda | 101012300191 | Frontend HTML/JS |
| Muhammad Rizaldi Shidiq / flyingsundaman | 101012300319 | Docker, Nginx, network, storage |
| Faustin Ryden Boky / rydenboky | 101012300254 | Jenkins CI/CD |

Nama lengkap dan NIM seluruh anggota sudah terisi.

## Arsitektur

```mermaid
flowchart LR
    Browser -->|localhost:18080| Frontend[frontend: Nginx]
    Host[Folder frontend di host] -->|Bind mount read-only| Frontend
    Frontend -->|/api/reports ke backend:8000/reports| Backend[backend: Python]
    Backend -->|facility_reports.json| Volume[(Named volume: facility-data)]
    GitHub[GitHub main] -->|Push webhook| Jenkins[Jenkins]
    Jenkins -->|Lima stage pipeline| Docker[Docker Compose pada agent facility-docker]
```

Kedua service berada di custom bridge network `app-net`. Backend tidak memublikasikan port ke host. Browser mengakses API melalui Nginx; DNS Docker `backend` digunakan oleh Nginx. Nginx melakukan resolusi ulang DNS setelah container backend diganti.

## Menjalankan aplikasi

Prasyarat: Git, Docker Engine/Desktop yang sedang berjalan, dan Docker Compose v2 dengan dukungan `up --wait` serta `--wait-timeout`. Untuk Windows, gunakan Docker Desktop dengan Linux containers dan terminal WSL.

```sh
git clone https://github.com/arelardya/cloud-computing-midterm.git
cd cloud-computing-midterm
docker compose up -d --build --wait --wait-timeout 90
```

Repo private: login GitHub dan terima undangan kolaborator terlebih dahulu.

Buka **http://localhost:18080**. Untuk menghentikan aplikasi tanpa menghapus data:

```sh
docker compose down
```

Jika port 18080 sudah digunakan, jalankan `APP_PORT=18081 docker compose up -d` lalu buka port tersebut. Gunakan nilai APP_PORT yang sama pada perintah Compose berikutnya. Untuk akses dari perangkat lain, konfigurasi binding/host secara sengaja; default aplikasi hanya dipublikasikan pada loopback host.

## API dan penyimpanan

- `GET /reports`: daftar laporan, HTTP 200.
- `POST /reports`: tambah laporan, HTTP 201.
- `DELETE /reports?index=0`: hapus laporan berdasarkan posisi daftar, HTTP 200.
- Kesalahan input: 400; path/index tidak ditemukan: 404; file data bermasalah: 500.

Browser memakai `/api/reports`, yang diproksikan ke `/reports` pada backend. Contoh request melalui Nginx:

```sh
curl -i http://localhost:18080/api/reports
curl -i -X POST http://localhost:18080/api/reports \
  -H 'Content-Type: application/json' \
  -d '{"title":"AC mati","location":"A101","description":"AC tidak menyala","reporter":"Kelompok B"}'
curl -i -X DELETE 'http://localhost:18080/api/reports?index=0'
```

`title`, `location`, dan `description` wajib diisi; `reporter` opsional. Detail bentuk JSON dan batas kolom ada di [kontrak API](docs/CONTRACT.md). Data disimpan di `/var/lib/backend_data/facility_reports.json` pada named volume `facility-data`. Satu proses backend per volume; indeks DELETE harus berasal dari daftar terbaru.

## Bukti volume dan bind mount

1. Tambahkan laporan lewat UI.
2. Jalankan perintah berikut tanpa menghapus volume:

```sh
docker compose rm -s -f backend
docker compose up -d --wait --wait-timeout 90 backend
```

3. Muat ulang UI; laporan harus tetap ada. Nginx tidak perlu direstart.
4. Ubah teks pada `frontend/index.html`, lalu refresh browser. Perubahan tampil tanpa build image karena folder itu di-bind-mount read-only ke Nginx. Kembalikan perubahan latihan bila diperlukan.

`docker compose down -v` menghapus data dan bukan bagian deployment atau demo persistensi.

## Pengujian

Python lokal memerlukan versi 3.10+; tidak ada dependency pip. Pemeriksaan JavaScript memerlukan Node.js.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/check_frontend.py
python3 scripts/health_check.py http://127.0.0.1:18080
python3 scripts/integration_check.py
```

Tes integrasi membuat stack, volume, network, dan port terpisah yang bersifat sementara. Tes memeriksa API melalui Nginx, validasi, bind mount tanpa restart, penghapusan/pembuatan ulang backend, persistensi, DNS, dan kegagalan health check. Hanya resource tes tersebut yang dibersihkan otomatis.

Backend dapat dijalankan tanpa Docker untuk pengembangan: `DATA_DIR=./data PORT=8000 python3 app.py`. Endpoint langsungnya `http://localhost:8000/reports`.

## Jenkins CI/CD

Ikuti [setup Jenkins lokal](docs/JENKINS_SETUP.md). Dashboard: http://localhost:18082, username admin. Password dibuat lokal di luar repo. Pipeline memiliki lima stage:

1. Checkout branch main.
2. Syntax Check: Python, JavaScript, unit tests, dan konfigurasi Compose.
3. Build Image.
4. Automated Deployment memakai Compose dan volume yang sama.
5. Health Check: halaman frontend dan JSON API lewat Nginx, dengan batas waktu dan retry.

File wajib yang hilang atau health check yang gagal membuat build gagal. Build bersamaan dinonaktifkan. Bootstrap Jenkins menyiapkan executor berlabel `facility-docker` dengan Git, Python, Node.js, serta Docker Compose. Workspace dipasang pada path host yang sama; health check dari container Jenkins menggunakan `http://frontend` lewat app-net. Workspace yang dipakai bind mount harus tetap ada dan tidak dibersihkan setelah build.

## Demo dan pengumpulan

- [Skenario video 5–8 menit](docs/DEMO.md): UI/API, persistensi saat backend dihapus, bind mount, serta push GitHub sampai auto-deploy.
- [Hasil pengujian dan screenshot](docs/evidence/VERIFICATION.md).
- Tautan video tersedia di bawah. Pastikan dosen dapat membuka repository dan folder video, lalu submit sesuai kolom yang tersedia di LMS.
- Credential Jenkins sudah memakai PAT classic dengan scope `repo` dan `admin:repo_hook`, berlaku sampai 10 Desember 2026. Nilai token tidak disimpan di repo.

**Video demo (5 menit 2 detik):** [Buka folder video di Google Drive](https://drive.google.com/drive/folders/19WIAGjo6rU_kNcv2yDIsTJbfplJjt_Lb?usp=sharing).

## Referensi

- [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/)
- [Docker volumes](https://docs.docker.com/reference/compose-file/volumes/)
- [Jenkins Pipeline](https://www.jenkins.io/doc/book/pipeline/syntax/)
- [Jenkins GitHub plugin dan webhook](https://plugins.jenkins.io/github/)
