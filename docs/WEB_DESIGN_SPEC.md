# Spesifikasi Desain Web Simulasi SKD `v1.1` — *Calm Civic Exam Desk*

> Proyek: `botSKD` (`~/dev/botSKD`) · Tiket: `WEB-02` · Tanggal: 2026-12-29
> Rujukan panduan: **Modern Web Guidance** (`npx -y modern-web-guidance@latest`, retrieved 2026-12-29)

Dokumen ini adalah *two-pass design plan* untuk antarmuka web simulasi SKD publik `v1.1`: pass pertama menetapkan struktur, prioritas konten, dan alur; pass kedua menetapkan token visual, tipografi, gerak, dan aksesibilitas. Dokumen ini menjadi acuan tunggal untuk `web/index.html`, `web/css/styles.css`, dan `web/js/app.js`.

---

## 1. Rujukan Modern Web Guidance

Panduan diambil dengan perintah berikut dan keputusan desain merujuk langsung ke *use case* terkait:

```bash
npx -y modern-web-guidance@latest search "dialog"
npx -y modern-web-guidance@latest search "dark mode color scheme"
npx -y modern-web-guidance@latest search "accessibility keyboard focus"
npx -y modern-web-guidance@latest search "responsive performance"
npx -y modern-web-guidance@latest retrieve dialog,html,dark-mode,dark-mode-toggle,accessibility,color
```

| Topik | ID panduan | Keputusan yang diambil |
| :--- | :--- | :--- |
| Modal & konfirmasi | `dialog`, `html` | Semua dialog konfirmasi (reset progres, impor data, panduan pintasan keyboard, keluar sesi) memakai elemen natif `<dialog>` dan dibuka dengan `showModal()`. Tidak menambah `role="dialog"`, `aria-modal`, atau *focus trap* manual. Judul dialog memakai `aria-labelledby`, tombol tutup terlihat, dan fokus awal ke aksi aman. `::backdrop` diberi `overscroll-behavior: contain`. |
| Tema gelap & `color-scheme` | `dark-mode`, `dark-mode-toggle`, `color` | `:root` memakai `color-scheme: light dark`. Tema terang menjadi default tampilan; preferensi `system` mengikuti `prefers-color-scheme`, sedangkan pilihan `light`/`dark` menimpa lewat atribut `[data-theme]` pada `<html>` dan disimpan di `localStorage`. Pasangan token diuji kontras WCAG AA. |
| Aksesibilitas & fokus | `accessibility`, `html` | Satu `<h1>` per layar aktif, hierarki heading berurutan, *landmark* semantik (`header`, `nav`, `main`, `footer`), atribut `lang="id"`, `:focus-visible` dengan kontras minimal 3:1, serta target sentuh minimal 44×44 px. Status penting diumumkan lewat `aria-live="polite"`. |
| Performa & struktur | `html` | Zero-build: HTML5 semantik, CSS tunggal, tiga modul ES (`engine.js`, `storage.js`, `app.js`), tanpa font atau skrip pihak ketiga yang memblokir render. `preload` tidak dipakai untuk aset kecil; data bank dimuat paralel setelah *shell* tampil. |
| Gerak & preferensi | `accessibility`, `color` | Animasi dibatasi untuk transisi halus dan dimatikan total pada `@media (prefers-reduced-motion: reduce)`. Status jawaban tidak pernah disampaikan hanya dengan warna; selalu ada teks/label. |

---

## 2. Pass 1 — Struktur, Konten, dan Alur

### 2.1 Prinsip

1. **Tenang seperti meja ujian:** satu tugas utama per layar, tanpa iklan, tanpa angka yang berkedip, tanpa nada menghakimi.
2. **Bacaan dulu:** lebar area baca maksimal `720px`; teks soal `1.05–1.15rem` dengan `line-height: 1.65`.
3. **Jujur soal batas:** timer 45 detik terlihat jelas, tetapi warna berubah bertahap (netral → amber → merah tenang) dan tetap disertai teks status.
4. **Kendali di tangan pengguna:** sesi bisa dilanjutkan setelah *reload*, progres bisa diekspor dan diimpor, reset selalu lewat dialog konfirmasi.

### 2.2 Empat Layar Utama

#### Layar 1 — Beranda (Mode Launcher)

- Header ringkas: nama aplikasi, tautan navigasi `Latihan`, `Statistik`, tombol `Tema`, tombol `Pintasan`.
- Banner pemulihan sesi (jika ada sesi aktif belum selesai): ringkasan sesi + tombol `Lanjutkan sesi` dan `Mulai baru`.
- Kartu status belajar: jumlah kartu jatuh tempo hari ini, jumlah soal sudah dilihat dari 150, proyeksi CAT terakhir.
- Form mulai latihan: 6 pilihan mode (kartu radio dengan deskripsi satu kalimat), filter subskill opsional (11 pilihan dengan nama lengkap), target jumlah soal (`5`, `10`, `12`, `20`, `30`), tombol utama `Mulai latihan`.

```text
Desktop (1280px)                                  Mobile (360px–430px)
+----------------------------------------------+  +--------------------------+
| botSKD       Latihan  Statistik  Tema  ?     |  | botSKD    Tema  ?        |
+----------------------------------------------+  +--------------------------+
| [Banner: Lanjutkan sesi sebelumnya?]         |  | [Banner sesi]            |
|                                              |  |                          |
| Status belajar hari ini                     |  | Status belajar           |
| [Jatuh tempo: 0] [Dilihat: 0/150] [Proyeksi] |  | [0] [0/150] [—]          |
|                                              |  |                          |
| Pilih mode latihan                           |  | Pilih mode latihan       |
| ( ) Campuran TWK + TKP                       |  | ( ) Campuran TWK + TKP   |
| ( ) Khusus TWK                               |  | ( ) Khusus TWK           |
| ... 6 kartu mode                             |  | ...                      |
|                                              |  |                          |
| Subskill (opsional) [Semua subskill v]       |  | Subskill [Semua v]       |
| Jumlah soal [10 v]          [ Mulai latihan ]|  | Jumlah [10 v] [Mulai]    |
+----------------------------------------------+  +--------------------------+
```

#### Layar 2 — Ruang Ujian (Quiz Runner)

- **CAT Exam Bar** (sticky di atas saat sesi berjalan): tombol `Keluar sesi`, progress bar `3/10`, label mode, dan timer tabular khusus mode CAT (`00:12` → amber pada ≥35 detik → merah tenang pada >45 detik, dengan badge teks `Waktu rawan`/`Lewat batas`).
- Kartu soal: nomor urut, badge domain (`TWK`/`TKP`), badge subskill, badge `Review` bila kartu jatuh tempo, teks `stem`, daftar opsi A–E sebagai tombol radio aksesibel (`role="radiogroup"`).
- Tombol `Kirim jawaban` aktif setelah satu opsi dipilih.
- Kotak pancingan (di luar mode CAT) muncul setelah jawaban TWK salah atau TKP Poin 1–3: teks petunjuk deterministik + tombol `Coba pilih lagi` dan `Langsung lihat pembahasan`.
- Kartu pembahasan kaya muncul setelah jawaban final atau melewati pancingan.

```text
Desktop (1280px)                                  Mobile (360px–430px)
+----------------------------------------------+  +--------------------------+
| [Keluar]  Mode Campuran  [====------] 3/10  |  | [Keluar] 3/10    00:12   |
|            Timer CAT: 00:12 (tabular)        |  +--------------------------+
+----------------------------------------------+  | TWK · TWK-NAS · Review   |
| TWK · TWK-NAS · Review                       |  | Soal 3                   |
| Soal 3                                       |  | Stem soal ...            |
| Stem soal ...                                |  |                          |
| ( ) A. Opsi A                                |  | ( ) A. Opsi A            |
| ( ) B. Opsi B                                |  | ( ) B. Opsi B            |
| ... E                                        |  | ... E                    |
| [ Kirim jawaban ]                            |  | [ Kirim jawaban ]        |
+----------------------------------------------+  +--------------------------+
```

#### Layar 3 — Kartu Pembahasan

- Ringkasan status: `Benar`, `Belum tepat`, atau badge poin TKP `Poin 5` s.d. `Poin 1`.
- Kunci jawaban dan `key_reason`.
- Analisis semua opsi A–E; opsi pilihan pengguna ditandai label `Pilihanmu`, opsi kunci ditandai `Kunci`.
- TWK: kotak `Jembatan keledai`, `primary_ref`, jadwal review berikutnya.
- TKP: kotak khusus `Beda Poin 5 vs Poin 4`, daftar gradasi 5→1 dengan `score_tags` dan analisis tiap opsi, `Jembatan keledai`, jadwal review.
- Minimal-Pair: panel `Perbandingan soal kembar` dua kolom saat saudara kedua selesai, memuat `pair_variable`, topik, kunci, dan pilihan pengguna pada kedua soal.
- Soal review yang sudah benar (`explanationMode: compact`): tampilan ringkas dengan tombol `Tampilkan lengkap` / `Tampilkan ringkas`.
- Tombol `Soal berikutnya` (atau `Lihat ringkasan` di soal terakhir).

```text
Desktop (1280px)                                  Mobile (360px–430px)
+----------------------------------------------+  +--------------------------+
| STATUS: Benar · Kunci B                      |  | Benar · Kunci B          |
| Alasan kunci ...                             |  | Alasan kunci ...         |
|                                              |  |                          |
| Analisis opsi                                |  | Analisis opsi            |
| [A] Pilihanmu - ...                          |  | [A] Pilihanmu - ...      |
| [B] Kunci - ...                              |  | [B] Kunci - ...          |
| ...                                          |  | ...                      |
|                                              |  |                          |
| [Beda Poin 5 vs Poin 4] (khusus TKP)         |  | [Beda Poin 5 vs Poin 4]  |
| [Perbandingan soal kembar] (jika ada)        |  | [Perbandingan kembar]    |
| Jembatan keledai: ...                        |  | Jembatan keledai: ...    |
| Rujukan: ...                                 |  | Rujukan: ...             |
| Review berikutnya: 30 Des 2026               |  | Review berikutnya: ...   |
| [ Tampilkan lengkap ]     [ Soal berikutnya ]|  | [Ringkas] [Berikutnya]   |
+----------------------------------------------+  +--------------------------+
```

#### Layar 4 — Ringkasan Sesi, Statistik, dan Riwayat

- Ringkasan sesi: jumlah dijawab, proyeksi skor CAT BKN dengan status `Lulus acuan`/`Belum lulus acuan` terhadap ambang `65/150` (TWK) dan `166/225` (TKP), rata-rata waktu jawab, jumlah *over-triage* (mode CAT), tombol `Latih kelemahan dari sesi ini` dan `Kembali ke beranda`.
- Statistik global: 11 progress bar penguasaan subskill, 3 `trap_tags` tersering meleset, riwayat 20 soal terakhir dengan jadwal ulang.
- Tindakan data: `Ekspor progres`, `Impor progres`, `Hapus progres` (dialog konfirmasi destruktif).

```text
Desktop (1280px)                                  Mobile (360px–430px)
+----------------------------------------------+  +--------------------------+
| Ringkasan sesi                               |  | Ringkasan sesi           |
| Proyeksi TWK 75/150 (Lulus acuan)            |  | TWK 75/150 (Lulus)       |
| Proyeksi TKP 180/225 (Lulus acuan)           |  | TKP 180/225 (Lulus)      |
| Rata-rata waktu 28 detik · Over-triage: 1    |  | 28 dtk · 1 lewat batas   |
| [Latih kelemahan]        [Ke beranda]        |  | [Latih kelemahan]        |
+----------------------------------------------+  +--------------------------+
| Statistik belajar                           |  | Statistik belajar        |
| TWK-NAS  [######----] 2/14 dikuasai          |  | TWK-NAS [####----] 2/14  |
| ... 11 subskill                              |  | ...                      |
| Jebakan tersering: tag (2/4 meleset)         |  | Jebakan tersering: ...   |
| Riwayat 20 soal terakhir                     |  | Riwayat                  |
| [Ekspor progres] [Impor progres] [Hapus]     |  | [Ekspor] [Impor] [Hapus] |
+----------------------------------------------+  +--------------------------+
```

### 2.3 Alur Data Ringkas

```text
startup → muat 3 JSON paralel → load state localStorage → render Beranda
Beranda → startSession → selectNextQuestion → Ruang Ujian
Jawab → shouldOfferProbe? → (ya) kotak pancingan → coba lagi / lihat pembahasan
                            → (tidak) recordAnswer → Kartu Pembahasan
Soal berikutnya → selectNextQuestion → ... → done → Ringkasan Sesi → Statistik
```

---

## 3. Pass 2 — Token Visual, Tipografi, Gerak

### 3.1 Palet Warna & Kontras WCAG AA

Semua rasio dihitung dengan rumus luminans relatif WCAG 2.2. Nilai minimum teks normal adalah `4.5:1`.

#### Tema terang (default)

| Token | Nilai | Pemakaian | Pasangan uji | Rasio |
| :--- | :--- | :--- | :--- | :---: |
| `--bg-canvas` | `#F7F8FA` | Latar halaman | `--ink-primary` di atas canvas | 16.69:1 |
| `--bg-surface` | `#FFFFFF` | Kartu & panel | `--ink-primary` di atas surface | 17.74:1 |
| `--ink-primary` | `#111827` | Teks utama | di atas `--bg-surface` | 17.74:1 |
| `--ink-muted` | `#4B5563` | Teks sekunder | di atas `--bg-surface` | 7.56:1 |
| `--accent-primary` | `#1D4ED8` | Cobalt aksi & tautan | di atas `--bg-surface`; teks putih di atas aksen | 6.70:1 |
| `--accent-tkp` | `#0F766E` | Teal identitas TKP | di atas `--bg-surface`; teks putih di atas aksen | 5.47:1 |
| `--ok` (benar/poin 5) | `#15803D` | Status benar | di atas `--bg-surface` | 5.02:1 |
| `--ok-soft` / `--ok-ink` | `#DCFCE7` / `#166534` | Latar & teks kotak benar | `--ok-ink` di atas `--ok-soft` | 6.49:1 |
| `--near` (poin 4) | `#B45309` | Status near-miss | di atas `--bg-surface` | 5.02:1 |
| `--near-soft` / `--near-ink` | `#FEF3C7` / `#92400E` | Latar & teks kotak near-miss | `--near-ink` di atas `--near-soft` | 6.37:1 |
| `--wrong` (keliru/over-triage) | `#B91C1C` | Status keliru & lewat batas | di atas `--bg-surface` | 6.47:1 |
| `--wrong-soft` / `--wrong-ink` | `#FEE2E2` / `#991B1B` | Latar & teks kotak keliru | `--wrong-ink` di atas `--wrong-soft` | 6.80:1 |

#### Tema gelap (`[data-theme="dark"]` atau `prefers-color-scheme: dark`)

| Token | Nilai | Pemakaian | Pasangan uji | Rasio |
| :--- | :--- | :--- | :--- | :---: |
| `--bg-canvas` | `#0B1220` | Latar halaman | `--ink-primary` di atas canvas | 17.01:1 |
| `--bg-surface` | `#111827` | Kartu & panel | `--ink-primary` di atas surface | 16.12:1 |
| `--ink-primary` | `#F3F4F6` | Teks utama | di atas `--bg-surface` | 16.12:1 |
| `--ink-muted` | `#9CA3AF` | Teks sekunder | di atas `--bg-surface` | 6.99:1 |
| `--accent-primary` | `#93C5FD` | Cobalt terang | di atas `--bg-surface`; teks gelap di atas aksen | 9.84:1 |
| `--accent-tkp` | `#5EEAD4` | Teal terang | di atas `--bg-surface`; teks gelap di atas aksen | 11.99:1 |
| `--ok` (benar/poin 5) | `#4ADE80` | Status benar | di atas `--bg-surface` | 10.18:1 |
| `--ok-soft` / `--ok-ink` | `#123524` / `#BBF7D0` | Latar & teks kotak benar | `--ok-ink` di atas `--ok-soft` | 11.10:1 |
| `--near` (poin 4) | `#FBBF24` | Status near-miss | di atas `--bg-surface` | 10.63:1 |
| `--near-soft` / `--near-ink` | `#3A2A0A` / `#FDE68A` | Latar & teks kotak near-miss | `--near-ink` di atas `--near-soft` | 11.13:1 |
| `--wrong` (keliru/over-triage) | `#F87171` | Status keliru & lewat batas | di atas `--bg-surface` | 6.41:1 |
| `--wrong-soft` / `--wrong-ink` | `#3B1212` / `#FECACA` | Latar & teks kotak keliru | `--wrong-ink` di atas `--wrong-soft` | 11.33:1 |

### 3.2 Tipografi

- **UI & bacaan HOTS:** `"Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif` (tidak memuat font eksternal agar bebas permintaan jaringan dan siap offline; bila font terpasang di perangkat, otomatis dipakai).
- **Angka timer & skor:** `"IBM Plex Mono", ui-monospace, "SFMono-Regular", Consolas, monospace` dengan `font-variant-numeric: tabular-nums`.
- Skala: `h1` `1.75rem`/`700`, `h2` `1.25rem`/`600`, body `1rem`/`1.65`, kecil `0.875rem`, microcopy `0.8125rem`.
- Panjang baris area baca dijaga `max-width: 720px`; paragraf soal tidak melebihi `68ch`.

### 3.3 Tata Letak, Gerak, & Komponen

- Grid kontainer `max-width: 960px` untuk halaman, area baca `720px` di tengah. Padding halaman `1rem` di mobile, `2rem` di desktop.
- Radius `12px` untuk kartu, `8px` untuk tombol, bayangan halus `0 1px 2px rgba(17, 24, 39, 0.06)`.
- Tombol dan opsi jawaban minimal `min-height: 44px`; opsi jawaban ditampilkan sebagai blok penuh dengan huruf A–E tebal dan teks opsi.
- Status benar/near-miss/keliru selalu memakai pasangan ikon/teks + warna; border kiri tebal berbeda.
- Fokus: `:focus-visible { outline: 3px solid var(--accent-primary); outline-offset: 2px; }`.
- Gerak: transisi `150ms ease`; pada `prefers-reduced-motion: reduce` semua transisi/animasi dimatikan.
- Mode gelap mengikuti `prefers-color-scheme` saat preferensi `system`; toggle tema menulis `[data-theme]` dan memperbarui `meta[name="color-scheme"]`.

---

## 4. Kamus Microcopy Bahasa Polos (RASA)

Kerangka RASA dipakai untuk pesan penting: **Recognize** keadaan pengguna, **Acknowledge** perasaan atau kesulitan, **Support** dengan langkah konkret, **Ask** konfirmasi bila perlu. Seluruh copy memakai *sentence case*, sapaan "kamu", kalimat aktif pendek, tanpa istilah menghakimi, tanpa singkatan Latin, dan tanpa kapitalisasi dekoratif.

### 4.1 Navigasi & Beranda

| Konteks | Teks UI |
| :--- | :--- |
| Judul aplikasi | `Simulasi SKD` |
| Navigasi | `Latihan`, `Statistik`, `Tema`, `Pintasan` |
| Judul halaman beranda | `Latihan soal SKD` |
| Subjudul | `Pilih mode, kerjakan soal, lalu pelajari pembahasannya.` |
| Banner sesi | `Ada sesi yang belum selesai. Lanjutkan atau mulai sesi baru.` |
| Tombol lanjut | `Lanjutkan sesi` |
| Tombol baru | `Mulai sesi baru` |
| Kartu jatuh tempo | `Jatuh tempo hari ini` |
| Kartu dilihat | `Soal sudah dilihat` |
| Kartu proyeksi | `Proyeksi CAT terakhir` |
| Label kosong proyeksi | `Belum ada data` |
| Judul pilih mode | `Pilih mode latihan` |
| Deskripsi `mix` | `Campuran seimbang TWK dan TKP.` |
| Deskripsi `twk` | `Fokus pada 5 pilar wawasan kebangsaan.` |
| Deskripsi `tkp` | `Fokus pada 6 aspek perilaku kerja dengan skor 1–5.` |
| Deskripsi `minimal-pair` | `Pasangan soal kembar berurutan untuk melatih ketelitian.` |
| Deskripsi `cat-timed` | `Simulasi berwaktu 45 detik per soal tanpa pancingan.` |
| Deskripsi `weak-axis` | `Prioritaskan soal dari materi yang paling sering meleset.` |
| Label subskill | `Filter subskill (opsional)` |
| Opsi semua subskill | `Semua subskill` |
| Label target | `Jumlah soal` |
| Tombol mulai | `Mulai latihan` |

### 4.2 Ruang Ujian & Pancingan

| Konteks | Teks UI |
| :--- | :--- |
| Tombol keluar | `Keluar sesi` |
| Badge review | `Review` |
| Label timer | `Waktu` |
| Status timer normal | `Tempo aman` |
| Status timer amber | `Waktu rawan` |
| Status timer merah | `Lewat batas 45 detik` |
| Tombol kirim | `Kirim jawaban` |
| Instruksi opsi | `Pilih satu jawaban, lalu tekan Enter atau tombol kirim.` |
| Judul pancingan | `Coba periksa sekali lagi` |
| Tombol coba lagi | `Coba pilih lagi` |
| Tombol lewati | `Langsung lihat pembahasan` |
| Konfirmasi keluar | `Sesi masih berjalan. Progres tersimpan otomatis. Keluar sekarang?` |
| Tombol tetap lanjut | `Lanjut mengerjakan` |
| Tombol keluar yakin | `Keluar ke beranda` |

### 4.3 Pembahasan & Ringkasan

| Konteks | Teks UI |
| :--- | :--- |
| Status TWK benar | `Benar` |
| Status TWK belum tepat | `Belum tepat` |
| Status TKP | `Poin 5` s.d. `Poin 1` |
| Label kunci | `Kunci jawaban` |
| Label pilihan pengguna | `Pilihanmu` |
| Judul analisis opsi | `Analisis semua opsi` |
| Judul beda poin | `Beda Poin 5 vs Poin 4` |
| Judul perbandingan | `Perbandingan soal kembar` |
| Judul jembatan keledai | `Jembatan keledai` |
| Label rujukan | `Rujukan` |
| Label review berikutnya | `Review berikutnya` |
| Tombol ringkas/lengkap | `Tampilkan lengkap` / `Tampilkan ringkas` |
| Tombol berikutnya | `Soal berikutnya` |
| Tombol lihat ringkasan | `Lihat ringkasan` |
| Judul ringkasan | `Ringkasan sesi` |
| Proyeksi lulus | `Lulus acuan` |
| Proyeksi belum lulus | `Belum lulus acuan` |
| Label rata-rata waktu | `Rata-rata waktu jawab` |
| Label over-triage | `Soal lewat batas waktu` |
| Tombol latih kelemahan | `Latih kelemahan dari sesi ini` |
| Tombol ke beranda | `Kembali ke beranda` |

### 4.4 Statistik, Data, & Pesan Sistem

| Konteks | Teks UI |
| :--- | :--- |
| Judul statistik | `Statistik belajar` |
| Judul penguasaan | `Penguasaan per subskill` |
| Label kosong riwayat | `Belum ada soal yang dikerjakan.` |
| Judul jebakan | `Jebakan tersering` |
| Label kosong jebakan | `Belum ada pola jebakan yang tercatat.` |
| Judul riwayat | `Riwayat 20 soal terakhir` |
| Tombol ekspor | `Ekspor progres` |
| Tombol impor | `Impor progres` |
| Tombol hapus | `Hapus progres` |
| Dialog hapus judul | `Hapus semua progres?` |
| Dialog hapus isi | `Semua riwayat jawaban, jadwal review, dan statistik akan hilang dari perangkat ini. Tindakan ini tidak bisa dibatalkan.` |
| Tombol batal | `Batal` |
| Tombol hapus yakin | `Hapus progres` |
| Dialog impor judul | `Impor progres` |
| Dialog impor valid | `File progres valid. Ganti data saat ini dengan data dari file?` |
| Dialog impor tombol | `Pakai data ini` |
| Error impor format | `File ini tidak bisa dibaca. Pastikan kamu memilih file JSON hasil ekspor dari aplikasi ini.` |
| Error impor skema | `Isi file tidak sesuai. Data progres kamu saat ini tidak diubah.` |
| Peringatan kuota penuh | `Penyimpanan browser penuh. Progres hanya tersimpan selama halaman ini terbuka. Ekspor progres untuk menyimpan cadangan.` |
| Peringatan mode privat | `Browser memblokir penyimpanan lokal. Progres hanya tersimpan sementara selama halaman terbuka.` |
| Peringatan JSON rusak | `Data tersimpan tidak bisa dibaca. Aplikasi memulai progres baru yang bersih.` |
| Error muat bank | `Gagal memuat bank soal. Periksa koneksi internet lalu coba lagi.` |
| Tombol coba lagi | `Coba lagi` |
| Judul pintasan | `Pintasan keyboard` |
| Baris pintasan | `A–E atau 1–5: pilih opsi`, `Enter: kirim jawaban atau lanjut`, `Esc: tutup dialog` |
| Tombol tutup | `Tutup` |

### 4.5 Audit Copy

- Sapaan konsisten "kamu" di seluruh pesan.
- Tidak ada kata menghakimi seperti "salahmu", "gagal total", atau "malas".
- Tidak ada singkatan Latin seperti "mis." atau "dll." di teks UI.
- Tidak ada kapitalisasi seluruh huruf untuk dekorasi; badge memakai huruf normal atau kapital awal.
- Format angka dan tanggal mengikuti kebiasaan Indonesia (`1.250`, `30 Des 2026`).
