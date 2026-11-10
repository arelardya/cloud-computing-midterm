# Laporan Kerusakan Fasilitas Kampus

Proyek UTS Cloud Computing Kelompok B, studi kasus 8. Aplikasi untuk menambah, melihat, dan menghapus laporan fasilitas kampus yang rusak.

## Anggota

| Nama | NIM | Bagian |
|---|---|---|
| Farrel Ardya Ghalyndra | 101012330102 | Backend dan integrasi |
| Faustin Ryden Boky | 101012300254 | Jenkins CI/CD |
| Ovi Orlanda Br Ginting | 101012300191 | Frontend |
| Muhammad Rizaldi Shidiq | 101012300319 | Docker dan Nginx |

## Arsitektur

```mermaid
flowchart LR
    Browser -->|localhost:18080| Nginx[Frontend: Nginx]
    Host[Folder frontend] -->|Bind mount| Nginx
    Nginx -->|backend:8000| Python[Backend: Python]
    Python --> Volume[(facility-data)]
    GitHub[Push ke main] -->|Webhook| Jenkins
    Jenkins -->|Build dan deploy| Compose[Docker Compose]
```

Frontend memakai HTML dan vanilla JavaScript. Kedua service terhubung lewat custom bridge network `app-net`. Data disimpan sebagai `facility_reports.json` dalam named volume `facility-data`.

## Menjalankan aplikasi

Pastikan Git, Docker, dan Docker Compose tersedia. Untuk repo private, akun GitHub harus memiliki akses.

```sh
git clone https://github.com/arelardya/cloud-computing-midterm.git
cd cloud-computing-midterm
docker compose up -d --build --wait --wait-timeout 90
```

Buka http://localhost:18080. Untuk menghentikan aplikasi tanpa menghapus data, jalankan `docker compose down`.

## API

- `GET /reports` — menampilkan daftar laporan.
- `POST /reports` — menambah laporan.
- `DELETE /reports?index=0` — menghapus laporan berdasarkan indeks.

Kolom `title`, `location`, dan `description` wajib diisi; `reporter` opsional. Frontend mengakses `/api/reports` melalui proxy Nginx. Contoh JSON dan respons ada di [kontrak API](docs/CONTRACT.md).

## Penyimpanan dan bind mount

Tambahkan laporan, lalu hapus dan buat ulang container backend:

```sh
docker compose rm -s -f backend
docker compose up -d --wait --wait-timeout 90 backend
```

Data laporan tetap tersimpan. Untuk mencoba bind mount, ubah teks di `frontend/index.html`, lalu refresh browser. Perubahan tampil tanpa rebuild image. Jangan gunakan `down -v` jika data ingin dipertahankan.

## Jenkins

Siapkan GitHub CLI yang sudah login dan PAT classic dengan scope `repo` serta `admin:repo_hook`. Simpan PAT dalam file privat di luar repo, lalu jalankan:

```sh
python3 scripts/start_jenkins.py --state-dir ../jenkins-state --pat-file /path/ke/pat
```

Dashboard Jenkins tersedia di http://localhost:18082. Detail login, webhook, dan cara menjalankan ulang ada di [panduan Jenkins](docs/JENKINS_SETUP.md).

Push ke `main` memicu lima stage: **Checkout → Syntax Check → Build Image → Automated Deployment → Health Check**. Alur ini sudah diuji sampai auto-deploy berhasil. Password dan token tidak disimpan di repo.

## Pengujian

```sh
python3 -m unittest discover -s tests -v
```

[Bukti pengujian dan screenshot](docs/evidence/VERIFICATION.md) mencakup API, persistensi, bind mount, dan pipeline Jenkins.

## Video demo

[Video demo — Google Drive](https://drive.google.com/drive/folders/19WIAGjo6rU_kNcv2yDIsTJbfplJjt_Lb?usp=sharing) · durasi 5 menit 2 detik.
