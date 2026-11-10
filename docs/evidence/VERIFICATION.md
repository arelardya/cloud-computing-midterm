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

## Masih menunggu

- Validasi Jenkinsfile dan build pada server Jenkins sebenarnya.
- Konfigurasi webhook dan bukti push main memicu auto-deploy.
- Rekaman video presentasi 5–8 menit. Nama/NIM seluruh anggota sudah dilengkapi di README.

Lima stage sudah ada dalam kode; hasil tes lokal tidak dianggap sebagai bukti bahwa Jenkins/webhook telah berjalan.
