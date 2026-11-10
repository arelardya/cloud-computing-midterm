# Jenkins lokal — Kelompok B

Jenkins proyek ini dibuat terpisah dari instalasi lain. Dashboard: **http://localhost:18082**, job: **cloud-midterm**, username: **admin**. Pipeline mengambil branch main dari GitHub private, kemudian menjalankan Checkout → Syntax Check → Build Image → Automated Deployment → Health Check.

## Instalasi dari awal

Prasyarat: Docker Desktop/Engine + Compose berjalan, Git, Python 3.10+, dan GitHub CLI yang sudah login ke akun dengan akses repo serta pengelolaan webhook. Tools Python/Node/Git/Docker untuk job diinstal di image Jenkins. Jenkins memakai Docker daemon host; gunakan instalasi lab khusus dengan akses admin terbatas.

Dari folder repo, tentukan direktori state **di luar repo**. Contoh Bash:

```sh
FACILITY_STATE="$(pwd)/../../work/facility-jenkins"
python3 scripts/start_jenkins.py --state-dir "$FACILITY_STATE" --pat-file /PATH/PRIVAT/github-pat
```

Saat instalasi pertama, buat PAT classic dengan scope repo dan admin:repo_hook pada akun GitHub pemilik repo. Simpan nilainya dalam file privat di luar repo dan berikan melalui --pat-file. Script membuat password admin dan webhook secret acak, lalu menyimpan credential dalam direktori state dengan permission terbatas. Restart instalasi yang sama cukup memakai --state-dir; PAT tidak perlu dimasukkan ulang. Tidak ada secret yang disimpan di Git. Direktori home Jenkins dipasang pada absolute path yang sama di host dan container sehingga bind mount frontend dari workspace tetap valid.

Image menginstal plugin melalui `jenkins/plugins.txt`. Bootstrap `jenkins/init.groovy` membuat admin dengan autentikasi aktif, satu executor berlabel `facility-docker`, credential `github-cloud-midterm`, verifikasi HMAC SHA-256 webhook, dan job Pipeline-from-SCM untuk `*/main`. Bootstrap hanya berlaku pada instance baru; marker mencegah penimpaan user/credential pada restart.

Tunggu dashboard siap. Untuk melihat password lokal, jalankan sendiri perintah berikut; jangan tampilkan nilainya dalam rekaman atau screenshot:

```sh
cat "$FACILITY_STATE/secrets/admin-password"
```

Jika state directory berbeda dari contoh, gunakan direktori yang dipilih saat instalasi. Password disimpan di `secrets/admin-password`; token Ryden tidak digunakan.

## Validasi dan build awal

```sh
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" status
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" linter
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" build
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" wait
```

Build awal memuat trigger `githubPush()` dan konfigurasi SCM. Setelah itu push ke main dapat memicu polling/build melalui webhook.

## Tunnel dan webhook

Compose Jenkins menyediakan gateway Nginx dan Cloudflare Quick Tunnel. Gateway hanya menerima POST `/github-webhook/`; path lainnya mendapat 404. Dashboard tidak dibuka melalui tunnel. Plugin GitHub memverifikasi signature menggunakan secret yang sama dengan GitHub.

```sh
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" publish-hook
```

Script membaca URL tunnel dari log, membuat atau memperbarui webhook milik instalasi ini pada repo, dan menyimpan ID/URL publiknya dalam `webhook.json` di state directory. Event yang dipilih hanya push. Secret disampaikan melalui stdin API, tidak dicetak.

Quick Tunnel membutuhkan internet dan bisa putus setelah laptop sleep atau mendapat URL baru setelah tunnel direstart. Jalankan kembali startup script untuk menyegarkan tunnel dan memperbarui webhook; script menunggu Jenkins siap dan memeriksa endpoint publik sebelum menyimpan URL. Untuk perubahan URL tanpa restart, gunakan `publish-hook`. Biarkan Docker, Jenkins, dan tunnel tetap aktif selama demo. Untuk penggunaan permanen gunakan alamat/tunnel tetap; jangan mengandalkan URL Quick Tunnel yang sudah berhenti.

## Deployment

Aplikasi tetap berada di http://localhost:18080. Container Jenkins bergabung dengan `app-net`, sehingga health check menggunakan `APP_HEALTH_URL=http://frontend`. Ini mengecek Nginx dan API yang sebenarnya; `localhost` di dalam container Jenkins bukan host laptop.

Backend tetap menggunakan volume `facility-data`, project Compose `cloud-midterm`, dan port internal 8000. Workspace Jenkins harus tetap ada karena frontend membaca bind mount dari sana. Job tidak membersihkan workspace setelah build dan tidak menjalankan `down -v`.

Instalasi Jenkins lain di port 8082 dan aplikasi lain di port 8080 tidak diubah.

## Menghentikan atau menjalankan kembali

Nilai environment Compose disimpan tanpa secret di `runtime.json`. Untuk stop/restart tanpa menghapus state, jalankan:

```sh
python3 - "$FACILITY_STATE" <<'PYTHON'
import json, os, subprocess, sys
from pathlib import Path
state = Path(sys.argv[1]).resolve()
env = {**os.environ, **json.loads((state / 'runtime.json').read_text())}
subprocess.run(['docker', 'compose', '-f', 'compose.jenkins.yml', 'stop'], env=env, check=True)
PYTHON
```

Untuk menjalankan kembali: `python3 scripts/start_jenkins.py --state-dir "$FACILITY_STATE"`, lalu cek apakah webhook perlu diperbarui. Jangan menghapus direktori state karena berisi user, credential, dan riwayat build. Jangan commit atau membagikan direktori state.

## Bukti

Hasil build, trigger webhook, serta commit yang diuji dicatat di [evidence/VERIFICATION.md](evidence/VERIFICATION.md). Rekaman presentasi tetap harus menunjukkan push → webhook → lima stage → aplikasi berubah dan data tetap tersimpan.

## Jenis credential sesuai panduan kelas

Credential `github-cloud-midterm` sudah diganti menjadi **PAT classic** milik arelardya dengan scope `repo` dan `admin:repo_hook`, kedaluwarsa 10 Desember 2026. Webhook publisher juga memakai PAT yang sama. Metadata tanpa token tersedia pada [evidence/github-pat.json](evidence/github-pat.json).

Untuk mengganti PAT setelah kedaluwarsa, buat PAT classic baru di GitHub lalu simpan sementara ke file privat di luar repo. Jalankan:

```sh
python3 scripts/install_jenkins_pat.py --state-dir "$FACILITY_STATE" --token-file /PATH/PRIVAT/github-pat-baru
python3 scripts/jenkins_control.py --state-dir "$FACILITY_STATE" publish-hook
```

Script memeriksa tipe token, akun, dan scope melalui API GitHub; memperbarui credential Jenkins tanpa mencetak secret; lalu menghapus file sementara setelah berhasil. Credential ID tetap sama. Setelah itu lakukan push uji. Jangan memasukkan token ke chat, screenshot, video, atau Git.

## Bukti run yang sudah selesai

Build #2 pada commit e263654 dipicu GitHub push dan sukses pada kelima stage. UI berubah dan data bertahan. Detail API dan screenshot ada pada evidence/VERIFICATION.md.

Verifikasi PAT: build #4 pada commit bb6bd19 otomatis dipicu webhook dan seluruh stage SUCCESS. Bukti API: [evidence/jenkins-pat-build-4.json](evidence/jenkins-pat-build-4.json).
