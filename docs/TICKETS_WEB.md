# Tickets — Web Simulasi Latihan SKD Publik (`botSKD` v1.1)

> Proyek: `botSKD` (`~/dev/botSKD`) · Vault hub: `~/vault/01-Projects/botSKD/index.md`
> Rujukan MVP v1.0: `docs/TICKETS.md` (`SKD-01`–`SKD-14`, `[x] DONE`)
> Tanggal dibuat: 2026-12-29 · Target rilis: **Web Simulasi Publik `v1.1` (Cloudflare Pages, 150 soal TWK & TKP)**

---

## Ringkasan Keputusan Terkunci (ADR Web `v1.1`)

1. **Model Akses & Hosting:** **Publik bebas** (tanpa login, biaya **Rp 0**) di-host pada **Cloudflare Pages** (gratis untuk repo GitHub privat `gusnaldikrist/botSKD`, *unlimited bandwidth*, auto-deploy tiap push).
2. **Stack Zero-Build:** **HTML5 semantik + CSS modern + Vanilla ES Modules + PWA** pada direktori `web/`. Tidak memakai bundler/framework npm runtime agar bebas *dependency rot*, ringan (<60 KB kode + ~120 KB bank soal terkompresi), berjalan lokal dengan `python3 -m http.server`, dan dapat diuji otomatis menggunakan built-in `node --test`.
3. **Single Source of Truth:** Bank soal kanonik tetap berada di `bank_soal/bank_twk_v1.json`, `bank_soal/bank_tkp_v1.json`, dan `bank_soal/manifest_v1.json`. Skrip Python stdlib-only `src/build_web_assets.py` menyalin dan memverifikasi SHA-256 ke `web/data/` saat build (sehingga soal tidak pernah diedit/diduplikasi manual di `web/`).
4. **Penyimpanan Progres Pengguna:** Murni di sisi browser (`localStorage` dengan versi skema + auto-save sesi aktif agar tahan *reload*), dilengkapi fitur **Ekspor / Impor JSON tervalidasi** untuk cadangan dan pindah perangkat.
5. **Parity Engine Penuh:** Seluruh aturan deterministik pada `src/quiz_engine.py` (6 mode, SRS domain-aware TWK biner & TKP 3-tingkat, rotasi subskill seimbang, pairing berurutan *Minimal-Pair*, peringkat 7-tupel `weak-axis`, *triage* 45 detik CAT, proyeksi skor BKN `65/150` & `166/225`) dipindahkan ke modul murni `web/js/engine.js` dan diuji *parity*-nya.
6. **Standar Kualitas UI & Bahasa:**
   - Mengikuti panduan **Modern Web Guidance** (`<dialog>` natif, `color-scheme`, fokus aksesibel `:focus-visible`, `prefers-reduced-motion`).
   - Arah desain **Calm Civic Exam Desk**: tema terang default (`#F7F8FA` / `#FFFFFF`, aksen cobalt `#1D4ED8` & teal TKP `#0F766E`) + mode gelap, tipografi **Plus Jakarta Sans** + **IBM Plex Mono** (angka tabular untuk timer & skor), tata letak *reading-first* `max-width: 720px`.
   - Seluruh UI copy & microcopy patuh **Bahasa Indonesia polos** (`bahasa-indonesia-plain`): *sentence case*, sapaan konsisten "kamu", kalimat aktif pendek, non-menghakimi, format angka Indonesia.

---

## Arsitektur Sistem & Alur Data

```text
bank_soal/                          (Single Source of Truth — terlacak Git)
├── bank_twk_v1.json  (75 soal)
├── bank_tkp_v1.json  (75 soal)
└── manifest_v1.json  (SHA-256 & metrik)
        │
        ▼  python3 src/build_web_assets.py (verifikasi SHA-256 + salin + meta.json)
web/                                (Build output directory Cloudflare Pages)
├── data/                           (generated saat build; di-ignore Git)
│   ├── bank_twk_v1.json
│   ├── bank_tkp_v1.json
│   └── web_meta.json               (versi, hash gabungan, timestamp build)
├── index.html                      (4 view semantik + native <dialog>)
├── css/styles.css                  (Design tokens Calm Civic Exam Desk)
├── js/
│   ├── engine.js                   (Pure ES module — 100% parity quiz_engine.py)
│   ├── storage.js                  (localStorage versioned + Export/Import JSON)
│   └── app.js                      (UI controller, timer 45s, keyboard, DOM aman)
├── manifest.webmanifest            (PWA metadata)
├── sw.js                           (Service Worker offline-ready)
├── icon.svg                        (Ikon vektor ringan)
└── _headers                        (Security & caching headers Cloudflare Pages)
```

---

## Kontrak Parity Engine (`src/quiz_engine.py` → `web/js/engine.js`)

| Fitur | Spesifikasi Kanonik `quiz_engine.py` | Target Implementasi `web/js/engine.js` |
| :--- | :--- | :--- |
| **6 Mode Latihan** | `mix`, `twk`, `tkp`, `minimal-pair`, `cat-timed`, `weak-axis` | Identik (`target` default `10`, khusus `minimal-pair` default `12`; dapat diubah user) |
| **SRS TWK (2-tingkat)** | Benar tanpa probe → `1, 3, 7, 16, 35` hari (`reps + 1`); Salah / pakai probe → `10 menit` (`reps = 0`, `lapses + 1`) | Identik |
| **SRS TKP (3-tingkat)** | Poin 5 tanpa probe → `1, 3, 7, 16, 35` hari (`reps + 1`); Poin 4 tanpa probe → `1 hari` (`reps` tetap, `near_miss_count + 1`); Poin 1–3 / probe → `10 menit` (`reps = 0`, `lapses + 1`) | Identik |
| **Rotasi Unseen** | Bergantian `TWK`↔`TKP` (mode `mix`) dan round-robin subskill (`TWK-NAS`..`TWK-PIL`, `TKP-PP`..`TKP-AR`) | Identik dengan cursor tersimpan di state |
| **Minimal-Pair** | Mengeluarkan saudara ke-1 lalu ke-2 dari `pair_id` sama secara berurutan; mengeluarkan objek `pair_comparison` saat saudara ke-2 dijawab | Identik + tampilan perbandingan berdampingan di UI |
| **Weak-Axis Ranking** | Peringkat 7-tupel: `(due & lapsed/near-miss, -(lapses*2+near), -tag_misses, -sub_weakness, is_due, due_at, id)` | Identik |
| **Pancingan (Probe)** | Aktif jika `mode !== "cat-timed"`; berlaku untuk TWK salah atau TKP Poin 1–3 (TKP Poin 4 langsung dibedah tanpa probe) | Deterministik 1x per soal memakai `discriminator_axis` & `decision_tree_node` (tanpa LLM) |
| **CAT-Timed & Proyeksi** | Batas *triage* `45` detik/soal (`over_triage` bila `latency_sec > 45`); TWK `correct/count * 150` (lulus `>= 65`); TKP `score_sum/(count*5) * 225` (lulus `>= 166`) | Identik + timer real-time tabular di header |

---

## Papan Status & Dependency Graph

```text
Fase 0 (Fondasi)       : WEB-01 (Build Pipeline) ──┐
                         WEB-02 (Design Spec) ─────┼──▶ WEB-06 (HTML + CSS) ──┐
                                                   │                          │
Fase 1 (Core JS)       : WEB-03 (JS Engine) ───────┼──▶ WEB-04 (Parity Tests)  ├──▶ WEB-07 (App UI) ──▶ WEB-08 (PWA & CF) ──▶ WEB-09 (QA & CI) ──▶ WEB-10 (Docs & Release)
                         WEB-05 (Storage/Backup) ──┘                          │
```

| ID | Fase | Judul Tiket | Prioritas | Ukuran | Depends On | Status |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: |
| `WEB-01` | 0 | Pipeline Sinkronisasi & Verifikasi Aset Bank Soal (`build_web_assets.py`) | P0 | S | `SKD-11` | `[x] DONE` |
| `WEB-02` | 0 | Riset Modern Web Guidance & Spesifikasi Design System (`WEB_DESIGN_SPEC.md`) | P0 | S | — | `[x] DONE` |
| `WEB-03` | 1 | Porting Deterministic Quiz Engine ke ES Modules (`web/js/engine.js`) | P0 | L | `WEB-01` | `[x] DONE` |
| `WEB-04` | 1 | Parity Unit Test Suite JS vs Python (`tests/test_web_engine.mjs`) | P0 | M | `WEB-03` | `[x] DONE` |
| `WEB-05` | 1 | Modul Persistensi `localStorage`, Auto-Save Sesi, & Ekspor/Impor JSON (`web/js/storage.js`) | P0 | S | `WEB-03` | `[x] DONE` |
| `WEB-06` | 2 | Kerangka Semantik HTML5 & Stylesheet *Calm Civic Exam Desk* (`web/index.html`, `web/css/styles.css`) | P0 | M | `WEB-02` | `[x] DONE` |
| `WEB-07` | 2 | Controller Aplikasi, Runner CAT 45 Detik, Pembahasan Kaya, & Statistik (`web/js/app.js`) | P0 | L | `WEB-04`, `WEB-05`, `WEB-06` | `[x] DONE` |
| `WEB-08` | 3 | Dukungan PWA Offline & Hardening Header Cloudflare Pages (`manifest`, `sw.js`, `_headers`) | P1 | S | `WEB-07` | `[x] DONE` |
| `WEB-09` | 4 | Uji End-to-End Browser, Audit Aksesibilitas, & CI Guardrail (`.github/workflows/ci.yml`) | P0 | M | `WEB-08` | `[x] DONE` |
| `WEB-10` | 4 | Dokumentasi Rilis, Panduan Deploy Cloudflare Pages, & Vault Logging | P0 | S | `WEB-09` | `[x] DONE` |

> Catatan paralelisme:
> - Pada **Fase 0**, `WEB-01` dan `WEB-02` independen dan dapat dikerjakan paralel.
> - Setelah `WEB-01` & `WEB-02` selesai, jalur logika (`WEB-03` → `WEB-04` + `WEB-05`) dapat berjalan paralel dengan jalur struktur/gaya visual (`WEB-06`).

---

## Detail Tiket

### Fase 0 — Fondasi Data & Desain

#### `WEB-01` — Pipeline Sinkronisasi & Verifikasi Aset Bank Soal
- **Priority:** P0 · **Size:** S · **Depends on:** `SKD-11` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_web_assets.py` (Python 3.12 stdlib-only)
  - `tests/test_build_web_assets.py`
  - Pembaruan `.gitignore` (menambahkan `web/data/` sebagai output build deterministik)
- **Scope:**
  - Membaca `bank_soal/manifest_v1.json`, `bank_soal/bank_twk_v1.json`, dan `bank_soal/bank_tkp_v1.json`.
  - Memverifikasi integritas SHA-256 kedua berkas bank soal terhadap nilai di `manifest_v1.json`; gagalkan build dengan pesan jelas (exit code non-zero) jika checksum tidak cocok atau file hilang.
  - Menyalin `bank_twk_v1.json` dan `bank_tkp_v1.json` ke `web/data/` (terkompaksi atau valid JSON UTF-8), serta menghasilkan `web/data/web_meta.json` berisi `version`, `bank_hash` (hash gabungan 12 karakter untuk cache-busting Service Worker), `total_items`, `domain_counts`, `subskill_counts`, dan `minimal_pair_count`.
  - Mendukung flag `--bank-dir`, `--out-dir`, dan `--check` (mode verifikasi tanpa menulis).
- **Acceptance Criteria:**
  - [x] `python3 src/build_web_assets.py` berjalan dengan Python 3.12 stdlib saja (tanpa dependensi eksternal) dan keluar dengan exit code `0`.
  - [x] `web/data/bank_twk_v1.json` (75 item), `web/data/bank_tkp_v1.json` (75 item), dan `web/data/web_meta.json` ter-generate deterministik.
  - [x] `pytest -q tests/test_build_web_assets.py` lulus 100% (mencakup kasus sukses, checksum rusak gagal, dan file hilang gagal).
  - [x] Seluruh test lama (`pytest -q`) tetap lulus tanpa regresi.

#### `WEB-02` — Riset Modern Web Guidance & Spesifikasi Design System
- **Priority:** P0 · **Size:** S · **Depends on:** — · **Status:** `[x] DONE`
- **Deliverables:**
  - `docs/WEB_DESIGN_SPEC.md`
- **Scope:**
  - Menjalankan pencarian dan pembacaan panduan **Modern Web Guidance** (`npx -y modern-web-guidance@latest`) untuk pola kunci aplikasi: native modal `<dialog>`, dark mode (`color-scheme`), keyboard accessibility/focus, responsive layout, serta performa loading.
  - Merumuskan dokumen *two-pass design plan* **Calm Civic Exam Desk**:
    - **Palet Warna (Light & Dark):** 6 token utama (`--bg-canvas`, `--bg-surface`, `--ink-primary`, `--ink-muted`, `--accent-primary`, `--accent-tkp`) + 3 warna semantik (benar/poin 5, *near-miss* poin 4, keliru/over-triage) yang lulus kontras WCAG AA (`>= 4.5:1`).
    - **Tipografi:** Plus Jakarta Sans (UI & bacaan HOTS) + IBM Plex Mono (`font-variant-numeric: tabular-nums` untuk timer 45 detik & angka skor), lengkap dengan fallback font sistem.
    - **Wireframe ASCII & Tata Letak:** 4 layar utama (Beranda, Ruang Ujian, Kartu Pembahasan, Statistik & Riwayat) untuk viewport desktop (`max-width: 720px`) dan mobile (`360px`–`430px`).
    - **Kamus Microcopy Bahasa Polos:** Tabel label tombol, judul, status kosong, pesan pancingan, pesan salah, dan teks konfirmasi reset yang telah diaudit memakai kaidah `bahasa-indonesia-plain` + framework RASA.
- **Acceptance Criteria:**
  - [x] Panduan `modern-web-guidance` relevan telah diambil dan dirujuk untuk keputusan `<dialog>`, `color-scheme`, dan aksesibilitas.
  - [x] Semua pasangan warna teks-latar di spesifikasi memenuhi rasio kontras WCAG AA (`>= 4.5:1`).
  - [x] Seluruh draft UI copy di spesifikasi bebas dari istilah menghakimi, kapitalisasi ALL-CAPS dekoratif, singkatan Latin (`mis.`, `dll.`), dan ketidakkonsistenan sapaan ("kamu").

---

### Fase 1 — Core Engine & Persistence

#### `WEB-03` — Porting Deterministic Quiz Engine ke ES Modules
- **Priority:** P0 · **Size:** L · **Depends on:** `WEB-01` · **Status:** `[x] DONE`
- **Deliverables:**
  - `web/js/engine.js`
- **Scope:**
  - Implementasi *pure ES module* tanpa akses `window`/`document`/`localStorage` (seluruh waktu `now` dan state diinjeksi sebagai argumen agar deterministik dan mudah diuji).
  - Konstanta & aturan identik `src/quiz_engine.py`:
    - `SRS_INTERVALS_DAYS = [1, 3, 7, 16, 35]`, `TWK_SUBSKILLS`, `TKP_SUBSKILLS`, `OPTION_KEYS = ['A','B','C','D','E']`.
    - `TWK_PASSING_GRADE = 65`, `TWK_MAX_SCORE = 150`, `TKP_PASSING_GRADE = 166`, `TKP_MAX_SCORE = 225`, `CAT_TRIAGE_SEC = 45`.
  - Fungsi publik utama:
    - `createEmptyState()` — menginisialisasi `cardStates`, `attemptLog`, `rotationCursor`, `activeSession`, `sessionCounter`.
    - `startSession(state, bank, options, now)` — validasi konflik mode/domain/subskill, set `target`, `allowProbe = mode !== 'cat-timed'`, hitung `eligibleCount`.
    - `selectNextQuestion(state, bank, options, now)` — mendukung 6 mode penuh (`mix`, `twk`, `tkp`, `minimal-pair` berurutan, `cat-timed`, `weak-axis` 7-tupel), prioritas kartu jatuh tempo (*oldest overdue first*), rotasi subskill seimbang untuk *unseen*, dan hasil `done: true` + `nextDue` + `sessionSummary` saat target terpenuhi/habis.
    - `shouldOfferProbe(item, chosen, allowProbe, probeAlreadyUsed)` — menentukan apakah pancingan 1x ditawarkan (`TWK` salah atau `TKP` skor `1–3` saat `allowProbe === true`; **false** untuk `TKP` Poin 4 *near-miss* dan mode `cat-timed`).
    - `buildProbeHint(item)` — menyusun petunjuk deterministik singkat dari `discriminator_axis` dan `decision_tree_node` tanpa membocorkan kunci jawaban.
    - `recordAnswer(state, bank, params, now)` — menghitung skor, memperbarui SRS (2-tingkat TWK, 3-tingkat TKP termasuk Poin 4 = 1 hari tanpa reset `reps`), mencatat `attemptLog`, mendeteksi `overTriage`, menyusun `pairComparison` saat saudara ke-2 *Minimal-Pair* selesai, serta `explanationMode` (`compact` vs `full`).
    - `computeStatus(state, bank, now)`, `computeStats(state, bank)`, `getHistory(state, limit)` — menghitung penguasaan 11 subskill, kartu jatuh tempo hari ini, top-3 `weakest_trap_tags`, dan proyeksi skor CAT BKN.
- **Acceptance Criteria:**
  - [x] `web/js/engine.js` dapat diimpor langsung di Node (`v26`) maupun browser modern tanpa bundler/transpiler.
  - [x] Tidak ada mutasi tak terduga terhadap objek `bank` dan tidak bergantung pada `Date.now()` tersembunyi (clock selalu bisa diinjeksi).
  - [x] Seluruh 6 mode, logika pancingan, SRS TWK/TKP, *Minimal-Pair*, `weak-axis`, dan proyeksi CAT terimplementasi penuh.

#### `WEB-04` — Parity Unit Test Suite JS vs Python
- **Priority:** P0 · **Size:** M · **Depends on:** `WEB-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `tests/test_web_engine.mjs`
- **Scope:**
  - Suite test menggunakan `node:test` dan `node:assert/strict` (zero npm dependencies) terhadap bank soal nyata `bank_soal/bank_twk_v1.json` dan `bank_soal/bank_tkp_v1.json`.
  - Skenario wajib yang diuji (cerminan `tests/test_quiz_engine.py`):
    1. Validasi parameter konflik (`mode: 'twk'` + `domain: 'tkp'`, subskill tidak cocok domain, target `<= 0`).
    2. Rotasi seimbang `mix` (`TWK`↔`TKP` dan rotasi subskill round-robin).
    3. Prioritas review *overdue* terlama sebelum kartu *unseen*.
    4. SRS TWK: progresi penuh `1 → 3 → 7 → 16 → 35 → 35` hari; reset ke `10 menit` (`reps=0`, `lapses+1`) saat salah atau memakai probe.
    5. SRS TKP 3-tingkat: Poin 5 naik interval; **Poin 4 (*near-miss*)** jadwal ulang `1 hari`, `reps` tetap, `near_miss_count` naik, dan `shouldOfferProbe` mengembalikan `false`; Poin 1–3 atau probe reset ke `10 menit`.
    6. Mode `minimal-pair`: saudara A lalu B muncul berurutan, dan `pairComparison` hanya muncul setelah saudara ke-2 dijawab.
    7. Mode `weak-axis`: kartu jatuh tempo dengan *lapses*/*near-miss* dan `trap_tags` bermasalah keluar lebih dulu dibanding kartu lain.
    8. Mode `cat-timed`: `allowProbe === false`, flag `overTriage === true` bila `latencySec > 45`, dan akurasi proyeksi CAT BKN (TWK `>= 65/150`, TKP `>= 166/225`).
    9. *Golden parity check*: menjalankan skenario campuran yang sama pada `src/quiz_engine.py` (via `child_process` Python) dan membandingkan `question_id`, `score`, `reps`, `interval_days`, `due_at`, dan `cat_bkn_projection` dengan hasil `web/js/engine.js` hingga 100% cocok.
- **Acceptance Criteria:**
  - [x] `node --test tests/test_web_engine.mjs` berjalan bersih dengan exit code `0` dan minimal 15 test case lulus.
  - [x] *Golden parity check* membuktikan 0 selisih perhitungan antara Python engine dan JS engine.

#### `WEB-05` — Modul Persistensi `localStorage`, Auto-Save Sesi, & Ekspor/Impor JSON
- **Priority:** P0 · **Size:** S · **Depends on:** `WEB-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `web/js/storage.js`
  - Penambahan test storage & import/export di `tests/test_web_engine.mjs` (menggunakan mock storage adapter)
- **Scope:**
  - Menyimpan state progres di `localStorage` dengan kunci berversi (`botskd_state_v1`) dan preferensi UI terpisah (`botskd_prefs_v1`: tema `system`/`light`/`dark`, mode pembahasan penuh).
  - Menangani *edge cases* penyimpanan browser: kuota penuh (`QuotaExceededError`), mode privat/incognito yang memblokir `localStorage` (fallback graceful ke *in-memory state* dengan peringatan ramah di UI), serta JSON korup (reset aman tanpa crash).
  - Menyimpan `activeSession` (termasuk status pancingan soal aktif) sehingga jika pengguna tidak sengaja me-refresh halaman di tengah latihan, sesi dapat dilanjutkan mulus.
  - Fitur **Ekspor Progres** (menghasilkan file `botskd-progres-YYYY-MM-DD.json` lengkap dengan `schema_version` dan `exported_at`) dan **Impor Progres** dengan validasi struktur ketat (menolak file rusak/asing dengan pesan error Bahasa Indonesia polos, tanpa menimpa data lama bila validasi gagal).
- **Acceptance Criteria:**
  - [x] State yang disimpan dan dimuat ulang identik (round-trip fidelity 100%).
  - [x] Impor file JSON tidak valid, kosong, atau skema salah ditolak secara aman dan data pengguna saat ini tetap utuh.
  - [x] Aplikasi tidak crash bila `localStorage` tidak tersedia.

---

### Fase 2 — Antarmuka Pengguna & Pengalaman Latihan CAT

#### `WEB-06` — Kerangka Semantik HTML5 & Stylesheet *Calm Civic Exam Desk*
- **Priority:** P0 · **Size:** M · **Depends on:** `WEB-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `web/index.html`
  - `web/css/styles.css`
- **Scope:**
  - Struktur HTML5 semantik (`<header>`, `<main>`, `<section>`, `<nav>`, `<dialog>`, `aria-live="polite"` untuk status feedback & peringatan timer, `role="radiogroup"` / tombol aksesibel untuk opsi A–E).
  - Implementasi penuh token visual dari `docs/WEB_DESIGN_SPEC.md`:
    - Light mode default + Dark mode (`[data-theme="dark"]` & `prefers-color-scheme: dark`).
    - Bar navigasi kontekstual: di Beranda menampilkan navigasi ringkas (Latihan, Statistik, Tema); di Ruang Ujian berubah menjadi *CAT Exam Bar* berisi tombol keluar aman, progress bar, dan timer tabular 45 detik (warna normal → amber pada ≥35 detik → merah tenang pada >45 detik).
    - Styling khusus blok pembahasan: pembeda visual jelas antara jawaban dipilih, kunci benar/Poin 5, *near-miss* Poin 4, kotak **Beda Poin 5 vs Poin 4**, kotak **Perbandingan Soal Kembar (*Minimal-Pair*)**, dan blok **Jembatan Keledai**.
    - Responsif halus dari `360px` (HP layar kecil, target tap ≥44×44px) hingga desktop (`max-width: 720px` area baca).
    - Menghormati `@media (prefers-reduced-motion: reduce)` dan menyediakan skip-link / `:focus-visible` yang tegas.
- **Acceptance Criteria:**
  - [x] Tidak ada *horizontal scroll* pada viewport `360px`, `768px`, maupun `1280px`.
  - [x] Seluruh dialog konfirmasi (reset progres, impor data, panduan pintasan keyboard) memakai elemen `<dialog>` natif.
  - [x] Tombol opsi A–E memiliki area sentuh ≥44px dan status hover/selected/correct/near-miss/wrong tetap dapat dibedakan walau tanpa mengandalkan warna semata (ada label/badge teks).

#### `WEB-07` — Controller Aplikasi, Runner CAT 45 Detik, Pembahasan Kaya, & Statistik
- **Priority:** P0 · **Size:** L · **Depends on:** `WEB-04`, `WEB-05`, `WEB-06` · **Status:** `[x] DONE`
- **Deliverables:**
  - `web/js/app.js`
- **Scope:**
  - **Bootstrap & Loading:** Memuat `web/data/bank_twk_v1.json`, `bank_tkp_v1.json`, dan `web_meta.json` secara paralel saat startup, dengan *loading state* rapi dan pesan *retry* ramah bila jaringan bermasalah.
  - **Layar Beranda (Mode Launcher):**
    - Banner pemulihan sesi bila ada sesi belum selesai ("Lanjutkan sesi sebelumnya" atau "Mulai sesi baru").
    - Pilihan 6 mode dengan deskripsi singkat 1 kalimat, pemilih filter subskill opsional (11 kode `TWK-NAS`..`TKP-AR` lengkap dengan nama lengkapnya, bukan kode mentah saja), dan pemilih target jumlah soal (`5`, `10`, `12`, `20`, `30`).
    - Kartu ringkas status belajar: jumlah soal yang jatuh tempo hari ini, total soal sudah dilihat dari 150, dan proyeksi CAT terakhir.
  - **Layar Ruang Ujian (Quiz Runner):**
    - Menampilkan nomor urut, badge domain/subskill/review, teks `stem` bersih, dan 5 opsi A–E.
    - **Alur Pancingan 1x (di luar mode CAT):** saat TWK salah atau TKP Poin 1–3 pada percobaan pertama, munculkan kotak pancingan (dari `buildProbeHint`) dengan 2 pilihan aksi jelas: **"Coba pilih lagi"** atau **"Langsung lihat pembahasan"**. Untuk TKP Poin 4 (*near-miss*), langsung buka pembahasan tanpa pancingan.
    - **Timer Mode CAT:** menghitung mundur/berjalan per soal secara akurat berbasis `performance.now()` (tidak melenceng saat tab di-throttle), menandai *over-triage* bila >45 detik, dan mencatat `latencySec`.
    - **Pintasan Keyboard (Desktop):** `A`–`E` (atau `1`–`5`) pilih opsi, `Enter` kirim/lanjut soal berikutnya, `Esc` tutup dialog — dinonaktifkan otomatis saat fokus di input/dialog.
  - **Kartu Pembahasan Kaya:**
    - TWK: status Benar/Belum tepat, kunci jawaban, `key_reason`, analisis semua 5 opsi A–E (dengan sorotan pada opsi yang dipilih user), `mnemonic`, `primary_ref`, dan jadwal review SRS berikutnya.
    - TKP: badge skor yang didapat (`Poin 1` s.d. `Poin 5`), **kotak khusus Pembeda Poin 5 vs Poin 4 (`point_5_vs_4_diff`)**, tabel/daftar gradasi skor 5→1 lengkap dengan `score_tags` & `option_analysis`, `mnemonic`, dan jadwal review SRS.
    - *Minimal-Pair*: saat soal ke-2 selesai, tampilkan panel perbandingan berdampingan (`pair_variable`, topik & kunci soal A vs soal B, serta pilihan user pada keduanya).
    - Toggle **"Tampilkan ringkas / lengkap"** pada soal review yang sudah benar (`explanationMode: compact`).
  - **Layar Ringkasan Sesi, Statistik & Riwayat:**
    - Ringkasan akhir sesi: proyeksi skor CAT BKN dengan status lulus/belum terhadap ambang `65/150` (TWK) & `166/225` (TKP), rata-rata waktu jawab, jumlah *over-triage* (mode CAT), dan tombol langsung **"Latih kelemahan dari sesi ini"**.
    - Halaman Statistik global: progres bar penguasaan 11 subskill, 3 `trap_tags` tersering meleset, riwayat 20 soal terakhir lengkap dengan jadwal ulangnya, serta tombol **Ekspor Progres**, **Impor Progres**, dan **Hapus Progres** (dengan dialog konfirmasi destruktif).
  - **Keamanan DOM:** Seluruh teks dari JSON bank soal dirender melalui `textContent` / helper DOM terstruktur (tanpa menyisipkan string mentah ke `innerHTML`) agar 100% kebal XSS.
- **Acceptance Criteria:**
  - [x] Semua 6 mode dapat dijalankan dari awal hingga layar Ringkasan Sesi tanpa error di konsol browser.
  - [x] Reload browser di tengah sesi memulihkan progres soal aktif tanpa kehilangan jawaban sebelumnya.
  - [x] Navigasi penuh dapat dilakukan hanya dengan keyboard (`Tab`, `A–E`, `Enter`, `Esc`).
  - [x] Tidak ada penggunaan `innerHTML` dengan data mentah dari JSON maupun input pengguna.

---

### Fase 3 — PWA Offline & Hardening Cloudflare Pages

#### `WEB-08` — Dukungan PWA Offline & Konfigurasi Cloudflare Pages
- **Priority:** P1 · **Size:** S · **Depends on:** `WEB-07` · **Status:** `[x] DONE`
- **Deliverables:**
  - `web/manifest.webmanifest`
  - `web/sw.js`
  - `web/icon.svg`
  - `web/_headers`
- **Scope:**
  - `manifest.webmanifest`: nama aplikasi (`Simulasi SKD — botSKD`), `short_name` (`botSKD`), `display: standalone`, `theme_color` & `background_color` selaras palet, ikon SVG responsif.
  - `sw.js`: pre-cache app shell (`index.html`, `css/styles.css`, `js/*.js`, `icon.svg`, `manifest.webmanifest`) dan cache bank soal `web/data/*.json` dengan strategi *network-first* untuk data + *cache-first/revalidate* untuk aset statis, dilengkapi versi cache yang mudah di-bump saat rilis baru agar pengguna tidak terjebak cache lama.
  - `web/_headers` (format resmi Cloudflare Pages):
    - Header keamanan pada `/*`: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: DENY`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, serta `Content-Security-Policy` ketat (mengizinkan aset self + Google Fonts bila dipakai, tanpa `unsafe-inline` script).
    - Header cache terukur: `Cache-Control: public, max-age=0, must-revalidate` untuk `index.html`, `sw.js`, dan `/data/*`, serta cache lebih panjang untuk aset statis berversi.
- **Acceptance Criteria:**
  - [x] `manifest.webmanifest` valid JSON dan terdaftar di `web/index.html`.
  - [x] Service Worker terdaftar bersih pada origin HTTPS / `localhost` dan aplikasi tetap bisa membuka soal setelah jaringan dimatikan (*offline*).
  - [x] Sintaks `web/_headers` valid sesuai spesifikasi Cloudflare Pages dan tidak memblokir loading CSS/JS/JSON/font aplikasi sendiri.

---

### Fase 4 — QA End-to-End, CI/CD, & Rilis

#### `WEB-09` — Uji End-to-End Browser, Audit Aksesibilitas, & CI Guardrail
- **Priority:** P0 · **Size:** M · **Depends on:** `WEB-08` · **Status:** `[x] DONE`
- **Deliverables:**
  - `.github/workflows/ci.yml`
  - `data/web_e2e_report.md` (laporan verifikasi lokal, berada di folder `data/` yang di-ignore Git)
- **Scope:**
  - Menyusun `.github/workflows/ci.yml` yang berjalan otomatis pada `push` dan `pull_request` ke `main`:
    1. `python3 src/validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict`
    2. `pytest -q`
    3. `python3 src/build_web_assets.py`
    4. `node --test tests/test_web_engine.mjs`
  - Menjalankan verifikasi lokal terhadap server statis `python3 -m http.server --directory web`:
    - Cek status HTTP `200` seluruh aset (`index.html`, CSS, 3 modul JS, 3 berkas `web/data/*.json`, PWA files).
    - Uji alur nyata 6 mode (`mix`, `twk`, `tkp`, `minimal-pair`, `cat-timed`, `weak-axis`), skenario pancingan TWK/TKP 1–3, skenario TKP Poin 4 tanpa pancingan, *Minimal-Pair* side-by-side, timer *over-triage* >45 detik, Ekspor/Impor JSON valid & korup, Reset progres, dan toggle Light/Dark mode.
    - Cek responsif (`360×800` mobile & `1280×800` desktop) dan navigasi keyboard penuh.
- **Acceptance Criteria:**
  - [x] Seluruh 4 tahap verifikasi CI lulus 100% di lokal dengan 0 error & 0 warning.
  - [x] 0 error konsol JS, 0 request gagal (`404`/`500`), dan 0 teks terpotong pada viewport mobile & desktop.
  - [x] Laporan hasil uji terekam di `data/web_e2e_report.md`.

#### `WEB-10` — Dokumentasi Rilis, Panduan Deploy Cloudflare Pages, & Vault Logging
- **Priority:** P0 · **Size:** S · **Depends on:** `WEB-09` · **Status:** `[x] DONE`
- **Deliverables:**
  - `docs/DEPLOY_CLOUDFLARE.md`
  - Pembaruan `README.md` (menambahkan seksi Web Simulasi & cara jalankan lokal)
  - Pembaruan `~/vault/01-Projects/botSKD/` (`index.md`, `decisions.md`, `changelog.md`, `session-log.md`)
- **Scope:**
  - Menulis panduan deploy langkah-demi-langkah di `docs/DEPLOY_CLOUDFLARE.md`:
    - Menghubungkan repo privat `gusnaldikrist/botSKD` di Cloudflare Dashboard → **Workers & Pages → Create → Pages → Connect to Git**.
    - Konfigurasi eksak: **Framework preset:** `None`, **Build command:** `python3 src/build_web_assets.py`, **Build output directory:** `web`, **Production branch:** `main`.
    - Opsi tambahan: memasang domain kustom gratis via Cloudflare DNS, cara memverifikasi `web/_headers` aktif, dan cara rollback deploy instan di Cloudflare Dashboard.
  - Memperbarui `README.md` memakai gaya Bahasa Indonesia non-teknikal yang konsisten dengan revisi terakhir.
  - Mencatat status rilis `v1.1` dan keputusan arsitektur ke vault sesuai `.agents/rules/vault-logging.md`.
- **Acceptance Criteria:**
  - [x] `docs/DEPLOY_CLOUDFLARE.md` cukup jelas untuk dieksekusi dalam <5 menit tanpa perlu mencari dokumentasi eksternal.
  - [x] `README.md` memuat cara jalankan lokal (`python3 src/build_web_assets.py && python3 -m http.server --directory web`) dan tautan ke panduan deploy.
  - [x] Seluruh file vault `botSKD` terbarui dengan format frontmatter YAML & wikilink valid.

---

## Matriks Risiko & Mitigasi

| Risiko | Dampak | Mitigasi |
| :--- | :---: | :--- |
| **Kunci jawaban terlihat di DevTools** karena bank JSON dimuat di browser | Rendah (memang latihan mandiri publik bebas) | Diterima secara sadar dalam ADR `v1.1`. UI tetap menyembunyikan kunci sebelum jawaban dikunci. Bila kelak butuh tryout tertutup berperingkat, pindahkan penilaian ke Cloudflare Pages Functions (v2.0). |
| **Progres belajar hilang** saat user membersihkan cache browser atau ganti HP | Sedang | Sediakan tombol **Ekspor / Impor JSON** yang jelas di halaman Statistik + peringatan ramah sebelum aksi Reset. |
| **Cache Service Worker nyangkut** saat bank soal diperbarui ke `v1.1+` | Sedang | Gunakan strategi *network-first* untuk `web/data/*.json` dan kunci versi cache menggunakan `bank_hash` dari `web/data/web_meta.json`. |
| **Logic drift** antara `src/quiz_engine.py` dan `web/js/engine.js` | Tinggi | `WEB-04` mewajibkan *golden parity test* otomatis yang membandingkan output Python dan JS pada skenario identik dan dijalankan di CI (`WEB-09`). |
| **Perbedaan versi Python di build image Cloudflare Pages** | Rendah | `src/build_web_assets.py` hanya memakai stdlib dasar Python (`json`, `hashlib`, `pathlib`, `shutil`, `argparse`) yang kompatibel mulai Python 3.9+ hingga 3.12+. |

---

## Out of Scope (`v1.1`)

Hal berikut sengaja ditunda ke rilis berikutnya (`v2.0`) agar `v1.1` cepat rilis, stabil, dan tetap Rp 0:
- Bank soal TIU dan ekspansi ke 300 soal.
- Sistem akun/login, database cloud (Supabase/Cloudflare D1), dan *leaderboard* global.
- Chat AI Socratic bebas (pancingan di `v1.1` bersifat deterministik 1x berbasis `discriminator_axis` & `decision_tree_node`).

---

## Definition of Done (DoD) Rilis `v1.1`

Rilis Web Simulasi Publik `v1.1` dinyatakan selesai apabila seluruh syarat berikut terpenuhi:
1. Seluruh tiket `WEB-01` s.d. `WEB-10` berstatus `[x] DONE`.
2. `python3 src/validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict` lulus `0 error / 0 warning`.
3. `pytest -q` lulus 100% (46 test lama + test pipeline web baru).
4. `node --test tests/test_web_engine.mjs` lulus 100% termasuk *golden parity test* terhadap `src/quiz_engine.py`.
5. Smoke test & uji alur 6 mode pada server lokal `web/` lulus di viewport mobile (`360px`) & desktop (`1280px`) tanpa error konsol.
6. Perubahan siap di-commit & di-push setelah persetujuan eksplisit user, lalu di-deploy ke Cloudflare Pages (`*.pages.dev`).
