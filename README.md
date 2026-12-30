# botSKD

**botSKD** adalah kumpulan materi belajar, bank soal, dan teman latihan interaktif untuk persiapan ujian **SKD CPNS**, khususnya bagian **TWK** (Tes Wawasan Kebangsaan) dan **TKP** (Tes Karakteristik Pribadi).

Tujuannya sederhana: membantu kamu terbiasa membedakan opsi jawaban yang tampak mirip, memahami alasan di balik jawaban benar, dan siap menghadapi batas waktu ujian CAT.

## Apa Saja yang Ada di Dalamnya?

- **616 soal latihan terkurasi** (`v2.1`: **484 TWK** + **132 TKP**)
  - **484 soal TWK** dari dua sumber: **75 soal berASN** (`v1.0`) dan **409 soal Dhedi R Ghazali** (`v2.0`). Materinya mencakup Nasionalisme, Integritas, Bela Negara, Bahasa Indonesia termasuk EYD V, dan Pilar Negara.
  - **132 soal TKP** dengan skor 1–5 dari dua sumber: **75 soal Fandi AP** (`v1.0`) dan **57 soal berASN** (`v2.1`, 40 gradasi penuh + 17 kalibrasi `Parsial Audio` bertanda `HEURISTIK_PEMATERI`). Aspeknya Pelayanan Publik, Jejaring Kerja, Sosial Budaya, TIK, Profesionalisme, dan Anti-Radikalisme.
  - **3 kanal sumber** yang bisa difilter di web maupun CLI: **berASN** (75 TWK + 57 TKP = 132 soal), **Fandi AP** (75 TKP), dan **Dhedi R Ghazali** (409 TWK).
  - Termasuk **24 pasang soal kembar (48 soal)** untuk melatih kepekaan membedakan dua situasi yang hampir sama.
- **Materi ringkas dan kartu saku PDF**
  - Catatan materi TWK berASN dan `KARTU_SAKU_TWK_CPNS.pdf` di folder `twk_skd_cpns_berasn/`.
  - Kumpulan soal dan ringkasan pola TWK Dhedi R Ghazali di folder `bank_soal_twk_dhedi_ghazali/`.
  - Bank soal dan materi TKP berASN (9 file Markdown + log ekstraksi + panduan core values) di folder `bank_soal_dan_materi_tkp_berasn/`.
  - Catatan materi TKP Fandi AP dan `KARTU_SAKU_TKP_CPNS.pdf` di folder `tkp_skd_cpns_fandiap/`.
- **Pembahasan berbahasa sederhana**
  - Setiap soal dibahas dengan kalimat pendek dan jelas, lengkap dengan alasan mengapa opsi lain kurang tepat dan jembatan keledai untuk mengingatnya.
- **Latihan bertahap yang adaptif**
  - Soal yang sudah dikuasai akan muncul kembali lebih jarang, sedangkan soal yang masih keliru atau hampir benar (Poin 4 di TKP) akan dijadwalkan ulang lebih cepat.

## Cara Menggunakan Lewat Browser (Web Simulasi)

Selain lewat asisten AI, kamu bisa langsung berlatih di web publik gratis tanpa memasang apa pun:

- **Situs live:** [https://botskd.pages.dev](https://botskd.pages.dev) — status rilis: **Bank Soal `v2.1`** (`616` soal: 484 TWK + 132 TKP) + **Web PWA `v2.2`** (filter 3 kanal sumber, offline).

Atau jalankan secara lokal di perangkatmu:

```bash
python3 src/build_web_assets.py
python3 -m http.server --directory web
```

Lalu buka `http://localhost:8000`. Situs web ini berisi:

- **6 mode latihan** (campuran, TWK, TKP, minimal-pair, simulasi CAT berwaktu, fokus kelemahan).
- **Filter sumber soal opsional** pada panel filter di Beranda (`Semua sumber`, `berASN — TWK & TKP`, `Fandi AP — TKP`, atau `Dhedi R Ghazali — TWK`). Sumber yang tidak punya soal pada mode aktif otomatis dinonaktifkan dengan keterangan `(0 soal)`.
- **Pembahasan lengkap** dengan analisis semua opsi, beda Poin 5 vs Poin 4 untuk TKP, perbandingan soal kembar, dan jembatan keledai.
- **Progres tersimpan di browser** lengkap dengan ekspor dan impor berkas JSON.
- **Dukungan offline** lewat service worker dan tampilan yang nyaman di HP maupun desktop.

Panduan menerbitkannya secara gratis di Cloudflare Pages ada di `docs/DEPLOY_CLOUDFLARE.md`.

## Cara Menggunakan

### 1. Mulai Sesi Latihan

Buka proyek ini di asisten AI yang sudah memasang skill `skd-twk-tkp-drill`, lalu ketik salah satu kalimat berikut:

- `"/skd-twk-tkp-drill"` atau `"latihan skd"` — akan muncul pilihan mode latihan.
- `"latihan twk"` atau `"khusus twk"` — langsung mulai soal TWK.
- `"drill tkp"` atau `"latihan tkp"` — langsung mulai soal TKP.
- `"minimal-pair skd"` — langsung berlatih pasangan soal yang hampir sama.
- `"simulasi cat skd"` — latihan berwaktu dengan target **45 detik per soal**.

### 2. Pilih Mode Latihan

Jika tidak menyebutkan mode di awal, kamu bisa memilih salah satu dari 6 mode berikut:

1. **Campuran TWK + TKP** — gabungan seimbang kedua materi.
2. **Khusus TWK** — fokus pada 5 pilar wawasan kebangsaan.
3. **Khusus TKP** — fokus pada 6 aspek perilaku kerja (skor 1–5).
4. **Minimal-Pair** — pasangan soal kembar secara berurutan untuk melatih ketelitian.
5. **Simulasi CAT Berwaktu** — tanpa pancingan petunjuk, target 45 detik per soal.
6. **Fokus Kelemahan** — memprioritaskan jenis soal yang paling sering meleset.

### 3. Jawab Soal & Pelajari Pembahasan

1. Soal ditampilkan satu per satu dengan pilihan **A sampai E**.
2. Jika jawaban TWK belum tepat atau skor TKP masih 1–3 (di luar mode simulasi berwaktu), kamu bisa mendapat **1 pertanyaan pancingan** agar sempat mencoba berpikir ulang sebelum kunci dibuka.
3. Untuk TKP dengan skor **4 (hampir benar)**, pembahasan langsung muncul untuk menunjukkan beda tipis antara Poin 5 dan Poin 4.
4. Di akhir sesi, akan muncul ringkasan hasil beserta **proyeksi skor CAT BKN** (ambang lulus acuan: TWK **65/150**, TKP **166/225**).

### 4. Perintah Praktis Saat Latihan

Kamu bisa mengetik perintah ini kapan saja di tengah sesi:

| Perintah | Fungsi |
| :--- | :--- |
| `berhenti` | Menghentikan latihan dan menampilkan ringkasan sesi. |
| `statistik` | Melihat akurasi per materi, jenis jebakan tersulit, dan proyeksi skor CAT. |
| `riwayat` | Melihat daftar soal yang pernah dikerjakan dan jadwal ulangnya. |
| `just tell me` | Melewati pancingan dan langsung membuka kunci serta pembahasan. |
| `topik <KODE>` | Mengarahkan soal berikutnya ke materi tertentu (misalnya `TWK-NAS` atau `TKP-PP`). |
| `reset quiz` | Menghapus progres latihan (akan diminta konfirmasi terlebih dahulu). |

## Daftar Folder Utama

- `twk_skd_cpns_berasn/` — catatan materi TWK berASN dan kartu saku PDF.
- `bank_soal_twk_dhedi_ghazali/` — bank soal TWK Dhedi R Ghazali dan ringkasan pola pembeda opsi.
- `tkp_skd_cpns_fandiap/` — catatan materi TKP Fandi AP dan kartu saku PDF.
- `bank_soal_dan_materi_tkp_berasn/` — bank soal dan materi TKP berASN (9 file Markdown) untuk 57 soal baru `v2.1`.
- `bank_soal/` — kumpulan 616 soal latihan TWK dan TKP terkurasi (`v2.1`: 484 TWK + 132 TKP).
- `web/` — aplikasi web simulasi SKD (HTML, CSS, modul JavaScript, dan berkas PWA `v2.2`).
- `docs/` — dokumentasi proyek, termasuk panduan deploy web.
- `src/` dan `tests/` — berkas pendukung aplikasi latihan dan pengujian.

## Catatan

Proyek ini dibuat untuk kebutuhan latihan mandiri. Proyeksi skor di akhir sesi merupakan perkiraan dari latihan yang dikerjakan, bukan jaminan hasil resmi ujian CAT BKN.
