# Audit UI/UX Mobile-First & Blueprint Redesign (`botSKD` v2.0)

> **Proyek:** `botSKD` (`~/dev/botSKD`) · **Situs diuji:** `https://botskd.pages.dev` (commit `2679452`)
> **Tanggal:** 2026-12-29 · **Kerangka:** `ui-ux-pro-max` (`~/.gemini/config/skills/ui-ux-pro-max/`), `bahasa-indonesia-plain`, `frontend-design`
> **Viewport uji:** Mobile primer `375×812` (DPR 2, Light & Dark Mode) dan small Android `360×740` (Playwright Chromium Touch)
> **Landasan utama:** **Mobile-First** — pengalaman mengerjakan soal HOTS dan belajar pembahasan yang nyaman dengan satu tangan di HP.

---

## 1. Ringkasan Metrik Terukur (Kondisi `v1.2`)

| Metrik Mobile (`375×812`) | Nilai Aktual | Target `v2.0` | Dampak UX |
| :--- | :---: | :---: | :--- |
| Tinggi Header Beranda | `149px` (18,3% layar, 3 baris) | `52px` (1 baris + Bottom Tab Bar) | +97px ruang konten |
| Tinggi Header Ruang Ujian CAT | `134px` (16,6% layar, 3 baris) | `52px` (1 baris + progress line 3px) | +82px ruang baca soal |
| Posisi Tombol `Mulai latihan` | `y = 1455px` (2× swipe) | **Sticky Bottom Dock** (selalu terlihat) | 0 swipe untuk mulai |
| Posisi Tombol `Kirim jawaban` | `y = 1362px` | **Sticky Bottom Dock** (thumb-zone) | 1 tap tanpa scroll turun |
| Visibilitas Pancingan/Pembahasan pasca-submit | `false` (`y = 1391–1431px`, `scrollY = 0`) | **100% langsung terlihat di viewport** | Hapus efek "layar diam" |
| Tinggi Halaman Pembahasan TKP | `4857px` (6× layar; tombol lanjut di `4629px`) | `~1100px` (progressive disclosure + sticky CTA) | -75% beban scroll |
| Bobot Font Paragraf Soal HOTS | `700` (ALL-BOLD 369 karakter) | `400` regular + `600` kalimat pertanyaan | Mata tidak cepat lelah |
| `touch-action` / `:active` / `safe-area-inset` | `false` / `false` / `false` | `true` / `true` / `true` | Rasa responsif seperti app |

---

## 2. Daftar Temuan Prioritas (P0 → P2)

### P0 — Kritis (Fondasi Redesign)
1. **Blind feedback pasca-submit (`preventScroll: true`):** Kotak Pancingan (`y=1391px`) dan Pembahasan (`y=1398–1431px`) muncul jauh di bawah lipatan layar sementara viewport diam di `scrollY=0`. **Solusi:** Pancingan sebagai bottom sheet/auto-scroll langsung; Pembahasan melipat kartu soal (`<details>`) dan memunculkan Verdict Banner di puncak layar.
2. **Header 3 baris raksasa & tombol keyboard `Pintasan` bocor ke HP:** Header beranda `149px` dan header ujian `134px`. **Solusi:** Top bar 52px + Bottom Tab Bar 56px (`Latihan`, `Statistik`) di beranda/statistik; sembunyikan `Pintasan` di `@media (pointer: coarse)`; ruang ujian *distraction-free* tanpa logo & tanpa bottom nav (top bar 52px 1 baris + progress bar 3px).
3. **Absennya Sticky Bottom Action Dock (Thumb-Zone):** Tombol aksi utama di beranda (`1455px`), soal (`1362px`), dan pembahasan (`4629px`) tidak berada di jangkauan ibu jari. **Solusi:** Sticky Bottom Dock dengan `env(safe-area-inset-bottom)` untuk *Mulai latihan*, *Kirim jawaban*, dan *Soal berikutnya*.
4. **Paragraf soal ALL-BOLD & wall-of-text pembahasan (4.857px):** `#question-stem` memakai `<h2>` bold untuk 14 baris teks; analisis 5 opsi terbuka semua sekaligus; `score_tags` TKP menampilkan kode mentah `snake_case` (`responsif_prioritas_layanan_tuntas`). **Solusi:** Badan soal Regular `400` + sorot kalimat pertanyaan terakhir `600`; urutkan pembahasan berdasarkan prioritas belajar (*Verdict → Alasan Kunci → Beda Poin 5 vs 4 / Minimal-Pair → Jembatan Keledai → Accordion `<details>` 5 opsi → Rujukan & SRS*); format `score_tags` jadi teks bersih tanpa underscore.

### P1 — Tinggi (Ergonomi & Polish `ui-ux-pro-max`)
5. **Word-break cacat di Statistik (`Nasionalism` / `e`):** `.mastery-row` terlalu sempit di `375px`. **Solusi:** Susun vertikal 2 baris (nama subskill + badge `0/14` di baris atas; progress bar + meta dilihat di bawah).
6. **Kartu status beranda memakan ~350px:** 3 tile status vertikal mendorong daftar mode keluar dari layar pertama. **Solusi:** *Compact 3-column horizontal metric strip* (~76px).
7. **Mobile CSS & Touch Polish:** Tambah `viewport-fit=cover`, `env(safe-area-inset-*)`, `touch-action: manipulation`, feedback `:active` (`80–120ms`, tanpa layout shift), `min-height: 100dvh`, ikon SVG 20px stroke `1.75px` konsisten, dan sesuaikan copy hint di perangkat touch (hapus *"tekan Enter"*).

### P2 — Menengah (Alur Belajar & Konsistensi)
8. **Beranda zero-scroll:** Grid 2 kolom kompak untuk 6 mode + panel `<details>` untuk *"Atur filter materi & jumlah soal"* yang menampilkan ringkasan pilihan aktif pada labelnya.
9. **Dialog & Ringkasan Sesi:** Tombol dialog full-width/simetris di mobile; sembunyikan kartu proyeksi domain kosong (`count === 0`) di Ringkasan Sesi; format waktu `< 1 detik` secara ramah.
10. **Pengalaman baca & cache:** Opsional tombol ukuran teks (`A- / A+`) saat membaca soal HOTS; ubah `Cache-Control` `/js/*` & `/css/*` di `web/_headers` menjadi `max-age=0, must-revalidate`.

---

## 3. Paket Eksekusi Redesign (`v2.0`)

| Paket | Fokus | File Utama |
| :---: | :--- | :--- |
| **Paket 1** | Shell Mobile-First: Top bar 52px, Bottom Tab Bar SVG, Sticky Bottom Action Dock, Safe Area, Touch & `:active` | `web/index.html`, `web/css/styles.css` |
| **Paket 2** | Beranda Zero-Scroll: Metric Strip 3 kolom, Mode Grid kompak, Collapsible Filter yang tetap sinkron penuh | `web/index.html`, `web/css/styles.css`, `web/js/app.js` |
| **Paket 3** | Ruang Ujian & Pembahasan Nyaman di HP: Tipografi Regular+Question highlight, Pancingan terlihat/sheet, Soal lipat + Progressive Disclosure pembahasan, *Minimal-Pair* di atas, `score_tags` ramah | `web/index.html`, `web/css/styles.css`, `web/js/app.js` |
| **Paket 4** | Polish Statistik (`Nasionalisme` fix), Dialog, Summary, Header Cache `_headers`, SW `botskd-v2.0`, & Re-Audit Playwright (`360px`/`375px`/`390px`/`1280px` Light+Dark) | `web/css/styles.css`, `web/js/app.js`, `web/_headers`, `web/sw.js` |
