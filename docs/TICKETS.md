# Tickets — Bank Soal & Agent Skill SKD (TWK & TKP)

> Proyek: `botSKD` (`~/dev/botSKD`) · Vault hub: `~/vault/01-Projects/botSKD/index.md`
> Tanggal dibuat: 2026-12-29 · Target rilis: **MVP v1.0 (150 soal + 1 Agent Skill terpadu)**

---

## Ringkasan Keputusan Terkunci

1. **Ukuran Bank Soal MVP v1.0:** **150 soal terkalibrasi** (**75 TWK** + **75 TKP**), termasuk **24 pasang (48 soal) *Minimal-Pair*** yang terintegrasi.
2. **Gap Korpus TWK (EYD V, tanda baca, kata baku/serapan):** Dilengkapi **4–5 soal** berbasis rujukan resmi EYD V / KBBI VI dengan **pola penalaran HOTS mirip `berASN`** (bukan hafalan kering).
3. **Arsitektur Skill:** **1 skill terpadu** (`skd-twk-tkp-drill`) di `~/.gemini/config/skills/skd-twk-tkp-drill/`. Jika dipanggil tanpa menyebutkan mode/domain, **agent wajib menampilkan pop-up (`ask_question`) untuk memilih mode terlebih dahulu** sebelum memulai sesi.
4. **Penyimpanan Aset:** Bank soal kanonik disimpan di `bank_soal/*.json` (terlacak Git, tidak terkena `.gitignore` `data/` maupun `*.jsonl`); *seed manifest* & artefak audit sementara disimpan di `data/`.

---

## Alokasi Eksak MVP 150 Soal

### A. TWK — 75 Soal (5 Pilar)
| Kode | Pilar | Jumlah | Termasuk Minimal-Pair | Sumber Utama |
| :--- | :--- | :---: | :---: | :--- |
| `TWK-NAS` | Nasionalisme | 14 | 3 pasang (6 soal) | `twk_skd_cpns_berasn/02_NASIONALISME.md`, `08_PLAYBOOK_*` |
| `TWK-INT` | Integritas | 14 | 3 pasang (6 soal) | `twk_skd_cpns_berasn/03_INTEGRITAS.md`, `08_PLAYBOOK_*` |
| `TWK-BEL` | Bela Negara | 14 | 2 pasang (4 soal) | `twk_skd_cpns_berasn/04_BELA_NEGARA.md`, `08_PLAYBOOK_*` |
| `TWK-PIL` | Pilar Negara | 21 | 3 pasang (6 soal) | `twk_skd_cpns_berasn/05_PILAR_NEGARA.md`, `08_PLAYBOOK_*` |
| `TWK-BIN` | Bahasa Indonesia (+ EYD V ala berASN) | 12 | 1 pasang (2 soal) | `twk_skd_cpns_berasn/06_BAHASA_INDONESIA.md` + EYD V / KBBI VI |
| **Total TWK** | | **75** | **12 pasang (24 soal)** | |

### B. TKP — 75 Soal (6 Aspek)
| Kode | Aspek | Jumlah | Termasuk Minimal-Pair | Sumber Utama |
| :--- | :--- | :---: | :---: | :--- |
| `TKP-PP` | Pelayanan Publik | 14 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md`, `09_PLAYBOOK_*` |
| `TKP-JK` | Jejaring Kerja | 12 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/03_JEJARING_KERJA.md`, `09_PLAYBOOK_*` |
| `TKP-SB` | Sosial Budaya | 12 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/04_SOSIAL_BUDAYA.md`, `09_PLAYBOOK_*` |
| `TKP-TIK` | TIK | 11 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/05_TIK_TEKNOLOGI_INFORMASI.md`, `09_PLAYBOOK_*` |
| `TKP-PRO` | Profesionalisme | 14 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/06_PROFESIONALISME.md`, `09_PLAYBOOK_*` |
| `TKP-AR` | Anti-Radikalisme | 12 | 2 pasang (4 soal) | `tkp_skd_cpns_fandiap/07_ANTI_RADIKALISME.md`, `09_PLAYBOOK_*` |
| **Total TKP** | | **75** | **12 pasang (24 soal)** | |

---

## Papan Status & Dependency Graph

```text
Fase 0 (Fondasi)      : SKD-01 ──▶ SKD-02 ──▶ SKD-03
                                      │          │
Fase 1 (TWK 75 soal)  :               ├──▶ SKD-04 (28) ─┐
                                      ├──▶ SKD-05 (26) ─┤
                                      ├──▶ SKD-06 (21) ─┤
                                      │                 ├──▶ SKD-10 (Blind-Solver & Fact-Check) ──▶ SKD-11 (Spot-Check & Freeze v1.0)
Fase 2 (TKP 75 soal)  :               ├──▶ SKD-07 (26) ─┤                                                   │
                                      ├──▶ SKD-08 (23) ─┤                                                   ▼
                                      └──▶ SKD-09 (26) ─┘                                    SKD-12 (Quiz Engine) ──▶ SKD-13 (Skill Pack) ──▶ SKD-14 (E2E)
```

| ID | Fase | Judul Tiket | Prioritas | Ukuran | Depends On | Status |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: |
| `SKD-01` | 0 | Spesifikasi Skema Data Kanonik & Rubrik Penulisan Soal | P0 | S | — | `[x] DONE` |
| `SKD-02` | 0 | Ekstraktor *Seed Manifest* & Sanitasi `[Catatan Verifikasi]` | P0 | M | `SKD-01` | `[x] DONE` |
| `SKD-03` | 0 | Linter & Validator Otomatis Bank Soal (`validate_bank.py`) | P0 | M | `SKD-01` | `[x] DONE` |
| `SKD-04` | 1 | Bank Soal TWK Batch 1: Nasionalisme (14) & Integritas (14) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-05` | 1 | Bank Soal TWK Batch 2: Bela Negara (14) & Bahasa Indonesia + EYD V (12) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-06` | 1 | Bank Soal TWK Batch 3: Pilar Negara (21) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-07` | 2 | Bank Soal TKP Batch 1: Pelayanan Publik (14) & Jejaring Kerja (12) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-08` | 2 | Bank Soal TKP Batch 2: Sosial Budaya (12) & TIK (11) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-09` | 2 | Bank Soal TKP Batch 3: Profesionalisme (14) & Anti-Radikalisme (12) | P0 | M | `SKD-02`, `SKD-03` | `[x] DONE` |
| `SKD-10` | 3 | Audit *Blind-Solver*, Fact-Check Primer TWK, & Resolusi Ambiguitas | P0 | L | `SKD-04`..`SKD-09` | `[x] DONE` |
| `SKD-11` | 3 | Paket *Human Spot-Check* (15%) & Pembekuan Bank Soal `v1.0` | P0 | S | `SKD-10` | `[x] DONE` |
| `SKD-12` | 4 | Implementasi Quiz Engine Deterministik (`quiz_engine.py` + `pytest`) | P0 | L | `SKD-11` | `[x] DONE` |
| `SKD-13` | 4 | Pembuatan Paket Agent Skill `skd-twk-tkp-drill` (`SKILL.md` + Pop-up Mode) | P0 | M | `SKD-12` | `[x] DONE` |
| `SKD-14` | 5 | Uji End-to-End Semua Mode, Eval Trigger, & Dokumentasi Rilis | P0 | S | `SKD-13` | `[x] DONE` |

> Catatan paralelisme: setelah Fase 0 selesai, batch TWK (`SKD-04`–`SKD-06`) dan batch TKP (`SKD-07`–`SKD-09`) independen satu sama lain dan bisa dieksekusi paralel per batch.
>
> Catatan realisasi MVP v1.0 (2026-12-29): jumlah baris matriks aktual pada `twk_skd_cpns_berasn/01_`–`06_` adalah **134 baris** (130 unik setelah deduplikasi) berbanding estimasi awal **135**; `data/spot_check_sample.md` (22 soal: 11 TWK + 11 TKP) siap untuk *human spot-check* user (`spot_check_status: pending_user_review`).

---

## Detail Tiket

### Fase 0 — Fondasi & Blueprint

#### `SKD-01` — Spesifikasi Skema Data Kanonik & Rubrik Penulisan Soal
- **Priority:** P0 · **Size:** S · **Depends on:** — · **Status:** `[x] DONE`
- **Deliverables:**
  - `docs/SCHEMA_AND_RUBRIC.md`
  - `schema/question_twk.schema.json`
  - `schema/question_tkp.schema.json`
- **Scope:**
  - Tetapkan struktur field wajib untuk TWK & TKP: `id`, `domain`, `subskill`, `item_type` (`cat_5opt` / `minimal_pair`), `pair_id`, `pair_variable` (variabel yang digeser pada minimal-pair), `difficulty`, `stem`, `options` (objek A–E), `scoring` (TWK: `correct_key`; TKP: `scores` A–E bernilai tepat `1..5` + `score_tags` alasan psikometris), `discriminator_axis`, `decision_tree_node`, `trap_tags`, `rule_confidence` (`HARD_RULE` / `HEURISTIK_PEMATERI`), `grounding` (`source_files`, `citations`, `primary_ref`), dan `rationale` (`key_reason`, `option_analysis` per huruf A–E, `mnemonic`).
  - Kunci rubrik anti-bias: rasio panjang opsi, aturan "minimal 2–3 opsi positif" untuk soal HOTS, rubrik gradasi TKP 5-4-3-2-1, pola penulisan soal EYD V/KBBI VI gaya `berASN`, dan aturan `bahasa-indonesia-plain` (kalimat aktif, ≤25 kata/kalimat pada pembahasan, anti *list-echo*).
- **Acceptance Criteria:**
  - [ ] Kedua JSON Schema valid (JSON Schema Draft 2020-12 atau kompatibel validator Python).
  - [ ] `docs/SCHEMA_AND_RUBRIC.md` memuat minimal 1 contoh item TWK penuh dan 1 contoh item TKP penuh yang valid terhadap schema.
  - [ ] Rubrik gradasi TKP 5-4-3-2-1 dan batas anti *length-bias* tertulis eksplisit & dapat diuji otomatis.

#### `SKD-02` — Ekstraktor *Seed Manifest* & Sanitasi Korpus
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-01` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/extract_seeds.py`
  - `tests/test_extract_seeds.py`
  - `data/seeds_twk.json` (134 baris matriks aktual [130 unik] vs estimasi awal 135 + 18 minimal-pair + 10 drill → teralokasi 75 slot MVP)
  - `data/seeds_tkp.json` (112 pola + 18 minimal-pair + 10 drill → teralokasi 75 slot MVP)
- **Scope:**
  - Parse tabel `## 3. Matriks...`, tabel minimal-pair, dan mini-drill dari seluruh modul `twk_skd_cpns_berasn/01_`–`08_` dan `tkp_skd_cpns_fandiap/02_`–`09_`.
  - Parse seluruh blok `[Catatan Verifikasi]` dari `00_INDEX_DAN_METODOLOGI.md` & `00_INDEX_DAN_AUDIT_KANAL.md` ke daftar `verification_alerts` agar item terkait otomatis ditandai wajib verifikasi primer (mis. tahun Diponegoro 1825–1830, Linggarjati, PPKI vs PKI, sukuisme).
  - Buat pemetaan seleksi MVP tepat **75 seed TWK** (termasuk 4–5 slot EYD V/KBBI VI berpola `berASN` dan 12 pasang minimal-pair) + **75 seed TKP** (termasuk 12 pasang minimal-pair), bebas duplikasi lintas modul.
- **Acceptance Criteria:**
  - [ ] `python3 src/extract_seeds.py` berjalan bersih dengan exit code 0 dan deterministik.
  - [ ] Total seed terekstrak cocok dengan korpus (135 TWK + 112 TKP kasus matriks + minimal-pair + mini-drill).
  - [ ] Alokasi MVP menghasilkan tepat 75 slot TWK dan 75 slot TKP sesuai tabel distribusi di atas, dengan 0 duplikat ID dan semua `[Catatan Verifikasi]` ter-flag.
  - [ ] `pytest -q tests/test_extract_seeds.py` lulus 100%.

#### `SKD-03` — Linter & Validator Otomatis Bank Soal
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-01` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/validate_bank.py`
  - `tests/test_validate_bank.py`
- **Scope:**
  - Validasi struktural: schema wajib, keunikan `id` & kemiripan `stem` (deteksi duplikat), tepat 5 opsi A–E unik non-kosong, TKP memiliki permutasi tepat `{1, 2, 3, 4, 5}`.
  - Validasi psikometris:
    - Distribusi huruf kunci/Poin 5 pada A–E seimbang (`12%–28%` per batch, `16%–24%` pada agregat 75 soal).
    - *Length-bias check*: opsi benar (TWK) / Poin 5 (TKP) tidak boleh menjadi opsi terpanjang pada >30% soal dalam satu domain; rasio panjang opsi terpanjang vs terpendek pada satu soal ditandai warning bila >2,2x.
    - Integritas *Minimal-Pair*: setiap `pair_id` harus muncul tepat 2 kali dengan `correct_key` / opsi Poin 5 atau konsep pembeda yang berubah sesuai `pair_variable`.
  - Validasi grounding & bahasa:
    - Semua `source_files` eksis di `twk_skd_cpns_berasn/` atau `tkp_skd_cpns_fandiap/`.
    - Semua sitasi `[Part #X | MM:SS]` / `[VXXX | Tahun | MM:SS]` terverifikasi ada di file sumber terkait (kecuali soal EYD V yang bertag `primary_ref: EYD-V/KBBI-VI`).
    - Cek pola terlarang `bahasa-indonesia-plain` (kalimat pembahasan >25 kata, kata terlarang seperti `vs`, `info`, `terkait`, singkatan `mis.`).
  - Mendukung `--strict` (exit code non-zero pada error) dan `--report` (ringkasan metrik).
- **Acceptance Criteria:**
  - [ ] Unit test mencakup kasus lolos dan kasus gagal untuk setiap aturan (skor TKP duplikat, *length-bias*, pasangan minimal-pair pincang, sitasi palsu, kalimat >25 kata).
  - [ ] `pytest -q tests/test_validate_bank.py` lulus 100%.

---

### Fase 1 — Konstruksi Bank Soal TWK (75 Soal)

#### `SKD-04` — Bank Soal TWK Batch 1: Nasionalisme (14) & Integritas (14)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/twk_01_nasionalisme.json` (14 soal, 3 pasang minimal-pair)
  - `bank_soal/twk_02_integritas.json` (14 soal, 3 pasang minimal-pair)
- **Scope:**
  - Nasionalisme: Tangga 4 Sikap Kebangsaan (Patriotisme vs Bela Negara vs Nasionalisme vs Cinta Tanah Air), 4 Paham Penyimpang, Nasionalisme tradisional vs integral, wawasan kebangsaan vs nusantara, sejarah pergerakan/diplomasi (bersih dari slip `[Catatan Verifikasi]`).
  - Integritas: 9 Nilai Integritas KPK dengan uji syarat perlu (`Berani`, `Adil`, `Sederhana`, `Jujur`, `Tanggung Jawab`, `Mandiri`, `Disiplin`, `Peduli`, `Kerja Keras`), konflik kepentingan & gratifikasi, analisis ide pokok tokoh.
- **Acceptance Criteria:**
  - [ ] Tepat 28 soal (14 + 14), termasuk 6 pasang (12 soal) *minimal-pair* valid.
  - [ ] `python3 src/validate_bank.py bank_soal/twk_01_nasionalisme.json bank_soal/twk_02_integritas.json --strict` → 0 error.

#### `SKD-05` — Bank Soal TWK Batch 2: Bela Negara (14) & Bahasa Indonesia + EYD V (12)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/twk_03_bela_negara.json` (14 soal, 2 pasang minimal-pair)
  - `bank_soal/twk_04_bahasa_indonesia.json` (12 soal, 1 pasang minimal-pair)
- **Scope:**
  - Bela Negara: 5 Nilai Dasar Bela Negara (termasuk pembeda Kesadaran Berbangsa vs Rela Berkorban vs Kemampuan Awal), ancaman militer/nirmiliter, bela negara lewat profesi vs kewajiban warga umum.
  - Bahasa Indonesia: 7–8 soal dari korpus `06_BAHASA_INDONESIA.md` (kalimat efektif, ide pokok/paragraf deduktif-induktif, simpulan logis, kohesi/koherensi) + **4–5 soal EYD V / tanda baca / kata baku-serapan** yang dirancang dengan **pola penalaran konteks HOTS mirip `berASN`** (bukan sekadar tanya ejaan tunggal tanpa konteks).
- **Acceptance Criteria:**
  - [ ] Tepat 26 soal (14 + 12), termasuk 3 pasang (6 soal) *minimal-pair* valid.
  - [ ] 4–5 soal EYD V / KBBI VI terverifikasi terhadap kaidah EYD V resmi dan memiliki `primary_ref` eksplisit.
  - [ ] `python3 src/validate_bank.py bank_soal/twk_03_bela_negara.json bank_soal/twk_04_bahasa_indonesia.json --strict` → 0 error.

#### `SKD-06` — Bank Soal TWK Batch 3: Pilar Negara (21)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/twk_05_pilar_negara.json` (21 soal, 3 pasang minimal-pair)
- **Scope:**
  - Distribusi internal seimbang: Pancasila (7 soal: Sila 1–5, kontras Sila 2 vs 3 vs 5, ideologi terbuka/3 dimensi), UUD NRI 1945 & Kelembagaan Negara (8 soal: Pembukaan & 4 Pokok Pikiran, MK vs MA vs KY, MPR/DPR/DPD/Presiden, Pasal 27–34), NKRI & Otonomi Daerah (3 soal), Bhinneka Tunggal Ika (3 soal).
  - Seluruh nomor pasal & isi ayat UUD 1945 wajib dicek akurat terhadap naskah konstitusi hasil amandemen IV.
- **Acceptance Criteria:**
  - [ ] Tepat 21 soal, termasuk 3 pasang (6 soal) *minimal-pair* valid.
  - [ ] Agregat seluruh 75 soal TWK (`twk_01`–`twk_05`) lolos `validate_bank.py --strict` dengan distribusi kunci A–E seimbang (`16%–24%`) dan *length-bias* ≤30%.

---

### Fase 2 — Konstruksi Bank Soal TKP (75 Soal)

#### `SKD-07` — Bank Soal TKP Batch 1: Pelayanan Publik (14) & Jejaring Kerja (12)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_01_pelayanan_publik.json` (14 soal, 2 pasang minimal-pair)
  - `bank_soal/tkp_02_jejaring_kerja.json` (12 soal, 2 pasang minimal-pair)
- **Scope:**
  - Pelayanan Publik: verifikasi data/aturan sebelum koreksi, kelompok rentan vs keadilan antrean, loket tutup/gangguan sistem (kepastian vs robot SOP vs "bak pahlawan"), komplain emosional, batas tupoksi.
  - Jejaring Kerja: urgensi besok pagi vs perbaikan sistem, peran pemimpin vs pelaksana vs rekan sejajar (anti dominasi sejawat), kolaborasi lintas unit, memberdayakan rekan agar mandiri.
  - Setiap soal wajib memiliki gradasi skor `{5, 4, 3, 2, 1}` berdasar rubrik `SKD-01` dan analisis eksplisit pembeda Poin 5 vs Poin 4.
- **Acceptance Criteria:**
  - [ ] Tepat 26 soal (14 + 12), termasuk 4 pasang (8 soal) *minimal-pair* valid.
  - [ ] `python3 src/validate_bank.py bank_soal/tkp_01_pelayanan_publik.json bank_soal/tkp_02_jejaring_kerja.json --strict` → 0 error.

#### `SKD-08` — Bank Soal TKP Batch 2: Sosial Budaya (12) & TIK (11)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_03_sosial_budaya.json` (12 soal, 2 pasang minimal-pair)
  - `bank_soal/tkp_04_tik.json` (11 soal, 2 pasang minimal-pair)
- **Scope:**
  - Sosial Budaya: adaptasi lingkungan/adat baru dengan batas aturan/etika, keberagaman agama/suku/bahasa di kantor & masyarakat, komunikasi langsung vs grup, peran pendatang baru vs mediator.
  - TIK: adaptasi sistem/aplikasi baru di kantor, literasi & keamanan data/privasi, menghadapi rekan senior yang gagap teknologi (memberdayakan bukan mengerjakan), pemanfaatan TIK untuk efisiensi layanan publik.
- **Acceptance Criteria:**
  - [ ] Tepat 23 soal (12 + 11), termasuk 4 pasang (8 soal) *minimal-pair* valid.
  - [ ] `python3 src/validate_bank.py bank_soal/tkp_03_sosial_budaya.json bank_soal/tkp_04_tik.json --strict` → 0 error.

#### `SKD-09` — Bank Soal TKP Batch 3: Profesionalisme (14) & Anti-Radikalisme (12)
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-02`, `SKD-03` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_05_profesionalisme.json` (14 soal, 2 pasang minimal-pair)
  - `bank_soal/tkp_06_anti_radikalisme.json` (12 soal, 2 pasang minimal-pair)
- **Scope:**
  - Profesionalisme: konflik kantor vs pribadi (sama-sama mendesak vs pribadi lebih mendesak), konflik kantor vs masyarakat (*win-win*), hierarki kualitas kerja (`Hasil berkualitas → Integritas → Kreatif-Inovatif → Kerja keras`), tekanan tenggat, batas kewenangan & akuntabilitas.
  - Anti-Radikalisme: eskalasi bertahap (dialog personal vs lapor resmi/PPK/atasan tergantung indikasi & skala), hoaks/ujaran intoleran di grup kerja/warga, netralitas ASN, pencegahan paham eksklusif di instansi.
- **Acceptance Criteria:**
  - [ ] Tepat 26 soal (14 + 12), termasuk 4 pasang (8 soal) *minimal-pair* valid.
  - [ ] Agregat seluruh 75 soal TKP (`tkp_01`–`tkp_06`) lolos `validate_bank.py --strict` dengan distribusi Poin 5 pada A–E seimbang (`16%–24%`) dan *length-bias* ≤30%.

---

### Fase 3 — Quality Assurance & Kalibrasi Bank Soal

#### `SKD-10` — Audit *Blind-Solver*, Fact-Check Primer TWK, & Resolusi Ambiguitas
- **Priority:** P0 · **Size:** L · **Depends on:** `SKD-04`..`SKD-09` · **Status:** `[x] DONE`
- **Deliverables:**
  - `data/qa_blind_solver_report.md`
  - Revisi langsung pada file `bank_soal/*.json` yang ter-flag
- **Scope:**
  - Jalankan subagent independen sebagai *Blind-Solver* (hanya menerima `stem` + 5 opsi A–E, tanpa kunci/skor/pembahasan) pada seluruh 150 soal (diparalelkan per batch).
  - Untuk setiap mismatch:
    - **TWK:** bedah apakah distraktor terlalu benar/ambigu atau ada celah logika di `stem`; revisi hingga hanya 1 jawaban definitif.
    - **TKP:** bedah khusus kasus di mana *Blind-Solver* memilih opsi Poin 4 alih-alih Poin 5 — pastikan pembedanya objektif di *Decision Tree* `09_PLAYBOOK_*` (bukan preferensi gaya kalimat); perjelas sinyal cerita bila perlu.
  - Fact-check primer khusus TWK: cek seluruh pasal/ayat UUD 1945, tanggal/tokoh sejarah, dan aturan EYD V/KBBI VI.
- **Acceptance Criteria:**
  - [ ] 150/150 soal telah diaudit oleh *Blind-Solver* dan tercatat di `data/qa_blind_solver_report.md`.
  - [ ] 100% temuan ambiguitas/fakta keliru selesai diperbaiki dan lolos re-audit.
  - [ ] `python3 src/validate_bank.py bank_soal/*.json --strict` → 0 error.

#### `SKD-11` — Paket *Human Spot-Check* & Pembekuan Bank Soal `v1.0`
- **Priority:** P0 · **Size:** S · **Depends on:** `SKD-10` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_release_bank.py`
  - `data/spot_check_sample.md` (22 soal paling tipis: 11 TWK + 11 TKP, siap untuk *human spot-check* user; `spot_check_status: pending_user_review`)
  - `bank_soal/bank_twk_v1.json` (gabungan 75 soal terverifikasi)
  - `bank_soal/bank_tkp_v1.json` (gabungan 75 soal terverifikasi)
  - `bank_soal/manifest_v1.json` (checksum, statistik distribusi kunci, *length-bias*, cakupan sumbu & minimal-pair)
- **Scope:**
  - Pilih ~15% soal paling menantang (termasuk soal yang sempat ter-flag di `SKD-10` dan pasangan minimal-pair tipis) untuk *spot-check* cepat oleh user.
  - Terapkan koreksi user (jika ada), lalu kompilasi & bekukan rilis `v1.0` sebagai sumber tunggal yang dikonsumsi `quiz_engine.py`.
- **Acceptance Criteria:**
  - [ ] User menyetujui hasil *spot-check* (atau revisinya sudah diterapkan).
  - [ ] `bank_twk_v1.json` = 75 soal, `bank_tkp_v1.json` = 75 soal, `manifest_v1.json` ter-generate dan lulus `validate_bank.py --strict`.

---

### Fase 4 — Engine & Agent Skill `skd-twk-tkp-drill`

#### `SKD-12` — Implementasi Quiz Engine Deterministik (`quiz_engine.py` + `pytest`)
- **Priority:** P0 · **Size:** L · **Depends on:** `SKD-11` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/quiz_engine.py` (nantinya di-deploy/sinkronkan ke `~/.gemini/config/skills/skd-twk-tkp-drill/scripts/quiz_engine.py`)
  - `tests/test_quiz_engine.py`
- **Scope:**
  - State SQLite persisten di `~/.local/state/skd-twk-tkp-drill/state.sqlite` + dukungan `references/question_overrides.json`.
  - CLI subcommands:
    - `start --mode <twk|tkp|mix|minimal-pair|cat-timed|weak-axis> [--domain twk|tkp|mix] [--target N] [--subskill KODE] [--full]`
    - `next`, `record --id <ID> --chosen <A-E> [--used-probe] [--latency-sec N]`
    - `lookup --id <ID> [--chosen <A-E>]` (tarik pembahasan + potongan *Decision Tree* & modul `.md` korpus langsung)
    - `search "<query>"` (pencarian cepat lokal di modul TWK/TKP `.md`)
    - `status`, `history`, `stats` (akurasi per pilar/aspek + *top 3 trap_tags* terlemah + simulasi skor CAT), `reset`
  - **SRS adaptif domain-aware:**
    - TWK: benar tanpa probe → `1, 3, 7, 16, 35` hari; salah / pakai probe → `10 menit`.
    - TKP: **Poin 5** tanpa probe → `1, 3, 7, 16, 35` hari; **Poin 4** → ulang cepat (`1 hari` / prioritas review berikutnya) + tandai *near-miss* dan tampilkan sumbu pembeda 5 vs 4; **Poin 1–3** atau pakai probe → `10 menit` + bedah nilai mati.
  - **Minimal-Pair Mode:** mengeluarkan soal A dan soal B dari `pair_id` yang sama secara berurutan, lalu menyajikan perbandingan variabel pembeda di akhir pasangan.
  - **CAT-Timed Mode:** `allow_probe: false`, batas *triage* 45 detik/soal, output proyeksi skor CAT BKN (TWK ambang batas `65/150`, TKP ambang batas `166/225`).
- **Acceptance Criteria:**
  - [ ] Seluruh subcommand CLI berjalan deterministik dengan output JSON rapi.
  - [ ] Unit test (`pytest -q tests/test_quiz_engine.py`) mencakup rotasi seimbang, SRS TWK biner, SRS TKP 3-tingkat (5 vs 4 vs 1–3), urutan *minimal-pair*, perhitungan CAT-timed, `lookup` korpus lokal, dan `question_overrides.json`.

#### `SKD-13` — Pembuatan Paket Agent Skill `skd-twk-tkp-drill`
- **Priority:** P0 · **Size:** M · **Depends on:** `SKD-12` · **Status:** `[x] DONE`
- **Deliverables:**
  - `~/.gemini/config/skills/skd-twk-tkp-drill/SKILL.md` (<200 baris)
  - `~/.gemini/config/skills/skd-twk-tkp-drill/references/pedagogi-skd.md`
  - `~/.gemini/config/skills/skd-twk-tkp-drill/references/format-pembahasan.md`
  - `~/.gemini/config/skills/skd-twk-tkp-drill/references/question_overrides.json`
  - `~/.gemini/config/skills/skd-twk-tkp-drill/scripts/quiz_engine.py`
  - `~/.gemini/config/skills/skd-twk-tkp-drill/data/` (salinan/sinkronisasi `bank_twk_v1.json`, `bank_tkp_v1.json`, dan referensi korpus `.md`)
- **Scope:**
  - **Mode Picker Pop-up (wajib):** jika user memanggil skill tanpa menyebut mode/domain (mis. `"latihan skd"`, `"drill skd"`, `"quiz skd"`), langkah 0 **wajib memanggil `ask_question`** menanyakan pilihan mode:
    1. `Campuran TWK + TKP (Recommended)`
    2. `Khusus TWK (5 Pilar)`
    3. `Khusus TKP (6 Aspek, Skor 1–5)`
    4. `Minimal-Pair (Latih Opsi Kembar)`
    5. `Simulasi CAT Berwaktu (45 detik/soal, tanpa probe)`
    6. `Fokus Kelemahan (Weak-Axis Drill)`
  - Jika user sudah eksplisit menyebut mode/domain (mis. `"drill tkp"`, `"latihan twk pilar negara"`, `"simulasi cat skd"`), lewati pop-up mode dan langsung `start`.
  - Kontrak pembahasan patuh `bahasa-indonesia-plain` (`compact` vs `full`), anti *list-echo*, dan khusus TKP menampilkan **Poin yang didapat (`1–5`) + Pembeda Poin 5 vs Poin 4**.
  - Socratic probe selektif: hanya untuk TWK salah (jika `allow_probe: true`) dan TKP Poin 1–3; **khusus TKP Poin 4 langsung dibedah tanpa probe** (karena user sudah di jalur benar, hanya selisih 1 sumbu).
- **Acceptance Criteria:**
  - [ ] Struktur direktori skill valid sesuai standar Antigravity & `skill-creator`.
  - [ ] `SKILL.md` ringkas (<200 baris), frontmatter YAML valid, deskripsi trigger jelas dan **tidak bentrok** dengan `skb-socratic-quiz`.
  - [ ] Jalur pop-up pilih mode saat tanpa argumen tertulis eksplisit di Langkah 0 `SKILL.md`.

---

### Fase 5 — Verifikasi End-to-End & Rilis

#### `SKD-14` — Uji End-to-End Skill, Eval Trigger, & Dokumentasi Rilis
- **Priority:** P0 · **Size:** S · **Depends on:** `SKD-13` · **Status:** `[x] DONE`
- **Deliverables:**
  - Laporan hasil uji di `data/e2e_verification_report.md`
  - Pembaruan `~/vault/01-Projects/botSKD/` (`index.md`, `changelog.md`, `session-log.md`)
- **Scope:**
  - Uji skenario trigger:
    - `"latihan skd"` → muncul pop-up pilih mode dulu.
    - `"drill tkp"` → langsung soal TKP tanpa pop-up mode.
    - `"latihan skb"` → tetap memicu `skb-socratic-quiz`, bukan `skd-twk-tkp-drill`.
  - Uji alur sesi nyata: 3 soal TWK, 3 soal TKP (skenario Poin 5, Poin 4, dan Poin ≤3), 1 pasang *Minimal-Pair*, 3 soal *CAT-Timed*, dan perintah `"berhenti"` / `"statistik"`.
  - Jalankan seluruh suite `pytest -q` di repo `botSKD`.
- **Acceptance Criteria:**
  - [ ] Seluruh skenario uji lulus tanpa error runtime maupun kebocoran kunci/opsi.
  - [ ] `pytest -q` lulus 100%.
  - [ ] Vault `botSKD` terbarui lengkap sesuai `vault-logging.md`.
