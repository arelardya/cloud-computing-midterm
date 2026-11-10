# Setup Jenkins — Kelompok B

Status: Jenkinsfile sudah diperbaiki; eksekusi pipeline pada Jenkins dan webhook GitHub belum diverifikasi karena akses server akan diberikan kemudian. Dokumen ini adalah langkah konfigurasi yang harus dijalankan pada server tersebut.

## Host dan agent

Gunakan agent khusus berlabel `facility-docker` pada mesin yang menjalankan Docker. Instal Git, Python 3.10+, Node.js, Docker Engine/Desktop dan Docker Compose v2 yang mendukung `up --wait --wait-timeout`. User agent harus dapat menjalankan Docker.

Pada Manage Jenkins → Nodes, tambahkan/konfigurasi node tersebut dan label `facility-docker`. Sambungkan agent dengan mekanisme Jenkins yang sesuai mesin. Batasi deployment ini ke satu job dan satu agent. Pastikan workspace berada pada path lokal di host daemon Docker dan tetap tersedia setelah build.

Jika controller Jenkins berupa container, jangan menganggap direktori di dalam controller otomatis tersedia pada host Docker. Gunakan agent pada host daemon atau samakan absolute path workspace melalui bind mount di agent. Gunakan Python/Node/Docker dari agent, bukan mengandalkan instalasi pada controller.

Plugin: Pipeline (termasuk Declarative), Git, GitHub, Credentials, dan Timestamper. Gunakan Jenkins dengan autentikasi aktif. Jangan memublikasikan dashboard/admin Jenkins tanpa autentikasi.

## Kredensial GitHub

1. Pemilik akun membuat PAT sesuai panduan tugas (classic token, scope `repo` dan `admin:repo_hook`, masa berlaku terbatas).
2. Simpan di Manage Jenkins → Credentials sebagai Username with password, misalnya credential ID `github-cloud-midterm`; token menjadi password.
3. Jangan menaruh token pada repo, screenshot, video, atau Console Output.

Token untuk checkout private repo harus dapat membaca repo. Token untuk mengatur webhook memerlukan izin webhook; jika webhook dibuat manual melalui akun pemilik repo, credential checkout tidak perlu dipakai untuk pembuatan hook otomatis.

## Job

1. Buat job Pipeline bernama `cloud-midterm`.
2. Definition: **Pipeline script from SCM**, SCM: Git.
3. Repository URL: `https://github.com/arelardya/cloud-computing-midterm.git`.
4. Pilih credential GitHub tadi. Branch Specifier: `*/main`. Script Path: `Jenkinsfile`.
5. Simpan, lalu Build Now sekali untuk memuat definisi trigger dari Jenkinsfile. Pastikan lima stage lolos.
6. Port app default 18080. Jika bentrok di host agent, ubah APP_PORT di Jenkinsfile sekaligus URL demo. Health check memakai nilai APP_PORT yang sama.

Pakai workspace stabil; jangan menambah `cleanWs()` pada post-build karena frontend sedang membaca folder tersebut. Jangan pakai `down -v`, mengubah nama volume antar-build, atau menjalankan deployment yang sama pada agent berbeda.

## Webhook

1. Siapkan alamat HTTPS Jenkins yang dapat dijangkau GitHub. `localhost` atau IP privat saja tidak dapat digunakan GitHub. Jika memakai tunnel, endpoint harus tetap aktif selama demo dan diverifikasi setelah alamat berubah.
2. Di repo GitHub → Settings → Webhooks → Add webhook, gunakan URL `https://ALAMAT-JENKINS/github-webhook/` (tambahkan context path Jenkins bila ada).
3. Content type: `application/json`; events: **Just the push event**; Active: aktif.
4. Konfigurasikan secret yang sama di GitHub dan GitHub plugin Jenkins sesuai versi plugin. Simpan secret di credential/configuration server; aktifkan verifikasi TLS.
5. Di job, pastikan **GitHub hook trigger for GITScm polling** aktif; Jenkinsfile juga mendeklarasikan `githubPush()`.
6. Periksa Recent Deliveries: respons 2xx. Jika koneksi gagal, cek URL, tunnel/firewall, autentikasi endpoint webhook, dan log plugin.

## Bukti keberhasilan yang wajib direkam

- Commit perubahan kecil yang terlihat ke main.
- GitHub mencatat push webhook terkirim dengan sukses.
- Jenkins otomatis memulai build tanpa menekan Build Now.
- Semua lima stage sukses dan halaman aplikasi memuat perubahan.
- Laporan sebelumnya tetap ada setelah deployment.
- Catat commit SHA, URL/nomor build, waktu, dan hasil pada `docs/evidence/VERIFICATION.md`.

Belum ada klaim bahwa langkah server/webhook ini sudah selesai. URL, credential, dan akses server perlu diverifikasi saat tersedia.
