# Hasil pengujian integrasi

Tanggal: 10 November 2026 (Asia/Jakarta).

## Sudah diverifikasi

| Pemeriksaan | Hasil |
|---|---|
| Unit/API tests Python lokal 3.14 | 7 tes lolos |
| Unit/API tests pada image Python 3.11 | 7 tes lolos |
| Syntax JavaScript frontend dengan Node.js | Lolos |
| Konfigurasi Docker Compose | Valid |
| API GET/POST/DELETE lewat Nginx `/api/reports` | Lolos, termasuk query index dan kode 400/404 |
| Bind mount frontend | Edit terlihat tanpa rebuild/restart container frontend |
| Named volume | Laporan tetap ada setelah container backend dihapus dan dibuat ulang |
| DNS Docker setelah backend dibuat ulang | Nginx tetap bisa mengakses backend tanpa direstart |
| Health check negatif | Menghasilkan exit code gagal ketika backend dimatikan |
| Browser desktop dan mobile | Tambah, reload, hapus berhasil; tidak ada page error atau overflow horizontal |
| Infrastruktur | Custom bridge app-net, volume facility-data, frontend bind mount read-only |

`python3 scripts/integration_check.py` mengulangi tes Docker pada resource tes terpisah, lalu menghapus resource tes tersebut. Data demo tidak dihapus.

## Screenshot browser

Data pada screenshot merupakan record uji, yang sudah dihapus setelah pengujian.

![Desktop](frontend-desktop.png)

![Mobile](frontend-mobile.png)

## Jenkins dan webhook — bukti langsung

Jenkins lokal: **2.580.2**, dashboard `http://localhost:18082`, job `cloud-midterm`.

- Build #1: SUCCESS, build awal manual untuk memuat trigger dan memverifikasi seluruh stage.
- Build #2: **SUCCESS**, dipicu otomatis oleh `GitHubPushCause` (`Started by GitHub push by arelardya`).
- Commit yang dibangun: `e2636546a94471691b3ac663527767420c7a1cba`.
- Push webhook GitHub: HTTP **200**, dikirim 10 November 2026 16:51:14 WIB; delivery ID `3853239089666982000`.
- Checkout, Syntax Check, Build Image, Automated Deployment, Health Check: seluruhnya SUCCESS.
- Teks UI berubah menjadi `Laporkan fasilitas kelas yang rusak. Kelompok B.` setelah auto-deploy.
- Record `Proyektor rusak - bukti CI/CD` yang dibuat sebelum push tetap tersedia sesudah deploy.
- Signature webhook salah: ditolak HTTP 400. Dashboard melalui URL tunnel: ditutup HTTP 404.
- Quick Tunnel pernah terputus; setelah restart dan pembaruan URL webhook, pengujian push otomatis berhasil. Startup script kini menyegarkan tunnel/webhook.

Data ringkas dari API Jenkins: [jenkins-build-2.json](jenkins-build-2.json).

![Lima stage Jenkins berhasil](jenkins-pipeline.png)

![Aplikasi setelah auto-deploy dan data tetap ada](frontend-deployed.png)

## Masih diperlukan untuk pengumpulan

- Rekaman video presentasi 5–8 menit dan tautannya di README.
- Repo dan video dapat diakses dosen; submit ke LMS.
PAT classic sesuai panduan sudah terpasang pada credential Jenkins `github-cloud-midterm`. Scope yang diverifikasi lewat GitHub API: `repo` dan `admin:repo_hook`; kedaluwarsa 10 Desember 2026. Konfigurasi webhook berhasil diperbarui memakai PAT ini. Lihat [metadata tanpa secret](github-pat.json).

## Verifikasi ulang dengan PAT classic

Build **#4 SUCCESS**, otomatis dipicu push commit `bb6bd19`, setelah credential Jenkins diganti ke PAT classic. Seluruh lima stage lolos. Credential aktif pada Jenkins diverifikasi bertipe PAT classic dan cocok dengan secret lokal, tanpa mencetak nilainya. API GitHub mengonfirmasi scope `repo` dan `admin:repo_hook`; pembaruan webhook memakai PAT juga berhasil.

Bukti API: [jenkins-pat-build-4.json](jenkins-pat-build-4.json). Tidak ada token di dalam berkas bukti.

Nama/NIM seluruh anggota sudah dilengkapi di README.
