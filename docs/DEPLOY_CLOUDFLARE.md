# Panduan Deploy Web Simulasi SKD ke Cloudflare Pages

> Proyek: `botSKD` (`~/dev/botSKD`) · Rilis: `v1.1`
> Hasil akhir: situs publik `https://<nama-proyek>.pages.dev` yang diperbarui otomatis setiap push ke `main`.

Panduan ini cukup diikuti sekali dari awal sampai situs aktif. Perkiraan waktu: kurang dari 5 menit.

---

## 1. Siapkan Repo

1. Pastikan perubahan web sudah ada di branch `main` repo GitHub privat `gusnaldikrist/botSKD`.
2. Jalankan pemeriksaan lokal singkat sebelum push:

```bash
python3 src/build_web_assets.py
python3 -m http.server --directory web
```

Buka `http://localhost:8000` di browser. Jika beranda dan soal tampil, repo siap.

> Folder `web/data/` tidak ikut di-commit karena di-ignore Git. Cloudflare Pages akan membuatnya otomatis lewat perintah build.

---

## 2. Hubungkan Repo ke Cloudflare Pages

1. Masuk ke [Cloudflare Dashboard](https://dash.cloudflare.com/) dan pilih akun kamu.
2. Buka menu **Workers & Pages**.
3. Klik **Create**.
4. Pilih tab **Pages**, lalu klik **Connect to Git**.
5. Pilih penyedia **GitHub** dan izinkan akses ke repo `gusnaldikrist/botSKD`.
6. Pilih repo `gusnaldikrist/botSKD`, lalu klik **Begin setup**.

---

## 3. Isi Konfigurasi Build

Isi form konfigurasi persis seperti tabel berikut:

| Kolom | Nilai |
| :--- | :--- |
| **Project name** | `botskd` (atau nama lain yang kamu suka) |
| **Production branch** | `main` |
| **Framework preset** | `None` |
| **Build command** | `python3 src/build_web_assets.py` |
| **Build output directory** | `web` |

Biarkan opsi lain kosong, lalu klik **Save and Deploy**.

Tunggu beberapa detik sampai status deploy berubah menjadi **Success**. Cloudflare akan memberi alamat seperti:

```text
https://botskd.pages.dev
```

---

## 4. Verifikasi Hasil Deploy

1. Buka alamat `https://<nama-proyek>.pages.dev` di browser.
2. Cek beranda tampil dan tombol **Mulai latihan** bisa dipakai.
3. Verifikasi header keamanan aktif:

```bash
curl -I https://<nama-proyek>.pages.dev/
curl -I https://<nama-proyek>.pages.dev/data/web_meta.json
```

Hasil yang diharapkan memuat baris berikut:

```text
Content-Security-Policy: default-src 'self'; ...
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
Cache-Control: public, max-age=0, must-revalidate
```

Header berasal dari berkas `web/_headers`; Cloudflare Pages membacanya otomatis tanpa konfigurasi tambahan.

---

## 5. Pasang Domain Kustom (Opsional, Gratis)

1. Pastikan domain sudah aktif di akun Cloudflare yang sama.
2. Buka proyek Pages, lalu masuk ke tab **Custom domains**.
3. Klik **Set up a custom domain**, isi misalnya `skd.namadomainmu.com`, lalu klik **Continue**.
4. Jika domain masih di registrar lain, ikuti petunjuk DNS yang muncul (biasanya menambah record `CNAME` ke `<nama-proyek>.pages.dev`).
5. Tunggu status domain berubah menjadi **Active**. Sertifikat HTTPS dibuat otomatis oleh Cloudflare.

---

## 6. Alur Update dan Rollback

### Update otomatis

Setiap kali ada push ke branch `main`, Cloudflare Pages otomatis:

1. Menjalankan `python3 src/build_web_assets.py`.
2. Menerbitkan ulang isi folder `web/`.
3. Mengganti situs produksi dalam hitungan detik.

Tidak perlu langkah manual lain. Service Worker di browser pengguna akan mengambil `web/data/*.json` terbaru karena strategi *network-first* dan cache data dikunci dengan `bank_hash`.

### Rollback instan

Jika deploy terbaru bermasalah:

1. Buka proyek Pages di Cloudflare Dashboard.
2. Masuk ke tab **Deployments**.
3. Temukan deploy terakhir yang sehat, klik menu tiga titik di kanannya.
4. Pilih **Rollback to this deployment**.

Situs langsung kembali ke versi sebelumnya tanpa mengubah repo.

---

## 7. Pemecahan Masalah Singkat

| Gejala | Penyebab umum | Solusi |
| :--- | :--- | :--- |
| Build gagal dengan pesan checksum | `bank_soal/*.json` berubah tanpa memperbarui `manifest_v1.json` | Jalankan `python3 src/build_release_bank.py` (atau perbarui manifest) lalu commit keduanya |
| Halaman 404 setelah deploy | Build output directory salah | Pastikan nilainya `web`, bukan `web/` atau `dist` |
| Perubahan soal belum terlihat | Cache Service Worker lama | Pastikan `web/data/*.json` memakai *network-first*; naikkan `CACHE_VERSION` di `web/sw.js` saat rilis baru, lalu refresh dua kali |
| Header keamanan tidak muncul | `web/_headers` tidak ikut ter-deploy | Pastikan berkas ada di `web/_headers` dan build output directory `web` |

---

## 8. Biaya

Paket gratis Cloudflare Pages mencakup bandwidth tak terbatas dan build bulanan yang cukup untuk proyek ini. Tidak ada server, database, atau langganan yang perlu dibayar.
