# Tickets — Integrasi Bank Soal TWK Dhedi R Ghazali ke `botSKD` (`v2.0`)

> Proyek: `botSKD` (`~/dev/botSKD`) · Vault hub: `~/vault/01-Projects/botSKD/index.md`
> Rujukan MVP `v1.0`: `docs/TICKETS.md` (`SKD-01`–`SKD-14`, `[x] DONE`)
> Rujukan Web `v1.1`/`v2.0`: `docs/TICKETS_WEB.md` (`WEB-01`–`WEB-10`, `[x] DONE`)
> Sumber Ekstraksi: `bank_soal_twk_dhedi_ghazali/` (sesi `ses_d3b8c1071ffe9uIfCjyfH0mEtW`, 429 soal unik dari 63 video)
> Tanggal dibuat: 2026-12-30 · Target rilis: **Bank Soal `v2.0` + Sinkronisasi Skill `skd-twk-tkp-drill` + Web `botskd.pages.dev`**

---

## 1. Ringkasan Keputusan & Kontrak Integrasi

1. **Single Source of Truth:** Seluruh soal tetap bermuara di `bank_soal/*.json` dan dikompilasi ke `bank_soal/bank_twk_v1.json`, `bank_soal/bank_tkp_v1.json`, serta `bank_soal/manifest_v1.json` (`version: "2.0"`). Nama file bundel `*_v1.json` dipertahankan agar jalur aset CLI, skill, dan cache PWA web tidak pecah saat transisi, sementara perubahan konten diidentifikasi otomatis lewat SHA-256 & `bank_hash`.
2. **Keamanan State User (ID `v1.0` Immutable):** Seluruh 150 ID soal `v1.0` (`TWK-*-001..021` dan `TKP-*-001..014`) **dilarang diubah atau ditimpa** agar riwayat SQLite (`~/.local/state/skd-twk-tkp-drill/state.sqlite`) dan `localStorage` (`botskd_state_v1`) pengguna tetap utuh.
3. **Skema Penomoran & Pemetaan Subskill Baru:**
   - Seluruh soal baru dipetakan ke 5 kode subskill kanonik (`TWK-NAS`, `TWK-INT`, `TWK-BEL`, `TWK-PIL`, `TWK-BIN`).
   - Penomoran ID baru dimulai dari blok **`101`** per subskill (`TWK-NAS-101..170`, `TWK-INT-101..136`, `TWK-BEL-101..151`, `TWK-PIL-101..321`, `TWK-BIN-101..131`) — tetap valid terhadap regex `^TWK-(NAS|INT|BEL|PIL|BIN)-\d{3}$` sekaligus langsung membedakan paket `v1.0` (`berASN`) vs paket `v2.0` (`Dhedi R Ghazali`).
   - Field `seed_id` diisi kode asal kartu Markdown dengan prefix `DG-` (misalnya `"DG-TWK-PAN-011"`).
4. **Cakupan Data & Karantina:**
   - **409 soal `Verbatim Layar`** (378 bersih + 31 dengan `Catatan Verifikasi`) masuk pipeline integrasi `v2.0` → total bank soal menjadi **559 soal** (**484 TWK** + **75 TKP**).
   - **20 soal `Rekonstruksi Parsial Transkrip`** (13 di antaranya memiliki opsi tidak terbaca/terpotong) **dikarantina** ke `data/dhedi_quarantine_20.json` dan **tidak dimasukkan** ke bank soal CAT sampai teks opsi terverifikasi utuh.
5. **Standar Kualitas Wajib Sama Ketat dengan `v1.0`:**
   - Seluruh 409 soal wajib melalui pembersihan typo OCR, penyeimbangan posisi huruf kunci A–E (`16%–24%` agregat, `12%–28%` per batch), pengendalian *length-bias* (`<= 30%`), penulisan ulang pembahasan bergaya `bahasa-indonesia-plain` (0 placeholder, kalimat aktif S–P–O, `<= 25` kata/kalimat, tanpa token terlarang, anti *list-echo*), serta audit *Blind-Solver* & *fact-check* primer.
6. **Koreksi Fakta Korpus Ditemukan saat Audit:**
   - Pada `bank_soal_twk_dhedi_ghazali/01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md` baris 29, ringkasan `Pokok Pikiran Pembukaan (1–4)` tertukar (`PP 1 = Sila 1; PP 3 = Sila 3`). Wajib diperbaiki pada `DG-01` menjadi urutan baku Pembukaan UUD NRI Tahun 1945: **PP 1 = Persatuan (Sila 3), PP 2 = Keadilan Sosial (Sila 5), PP 3 = Kedaulatan Rakyat (Sila 4), PP 4 = Ketuhanan & Kemanusiaan (Sila 1 & 2)**.

---

## 2. Alokasi Eksak 409 Soal `Verbatim Layar` (Paket `Dhedi R Ghazali`)

| File Sumber (`bank_soal_twk_dhedi_ghazali/`) | Subskill Kanonik | Total Ekstrak | Karantina (Parsial) | Target Integrasi (`Verbatim`) | Termasuk `Catatan Verifikasi` | File Batch Target (`bank_soal/`) | Rentang ID Baru |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `02_BANK_SOAL_NASIONALISME.md` | `TWK-NAS` | 72 | 2 | **70** | 4 | `twk_dg_01_nasionalisme.json` | `TWK-NAS-101`–`170` |
| `03_BANK_SOAL_INTEGRITAS.md` | `TWK-INT` | 37 | 1 | **36** | 2 | `twk_dg_02_integritas.json` | `TWK-INT-101`–`136` |
| `04_BANK_SOAL_BELA_NEGARA.md` | `TWK-BEL` | 51 | 0 | **51** | 6 | `twk_dg_03_bela_negara.json` | `TWK-BEL-101`–`151` |
| `06_BANK_SOAL_BAHASA_INDONESIA.md` | `TWK-BIN` | 37 | 6 | **31** | 1 | `twk_dg_04_bahasa_indonesia.json` | `TWK-BIN-101`–`131` |
| `05_BANK_SOAL_PILAR_NEGARA/05a_pancasila.md` | `TWK-PIL` | 106 | 5 | **101** | 12 | `twk_dg_05a_pancasila.json` | `TWK-PIL-101`–`201` |
| `05_BANK_SOAL_PILAR_NEGARA/05b_uud_1945.md` | `TWK-PIL` | 99 | 5 | **94** | 5 | `twk_dg_05b_uud_1945.json` | `TWK-PIL-202`–`295` |
| `05_BANK_SOAL_PILAR_NEGARA/05c_nkri_dan_bti.md` | `TWK-PIL` | 27 | 1 | **26** | 1 | `twk_dg_05c_nkri_bti.json` | `TWK-PIL-296`–`321` |
| **Total Paket Dhedi R Ghazali** | **5 Pilar** | **429** | **20** | **409** | **31** | **7 file batch `twk_dg_*`** | — |
| **Total Bank Soal Gabungan (`v2.0`)** | **TWK + TKP** | — | — | **559** *(484 TWK + 75 TKP)* | — | `bank_twk_v1.json` + `bank_tkp_v1.json` | — |

---

## 3. Papan Status & Dependency Graph

```text
Fase 0 (Fondasi)       : DG-01 (Skema & Validator) ──▶ DG-02 (Parser, OCR & Rebalancer)
                                                               │
Fase 1 (Kurasi &       :                                       ├──▶ DG-03 (TWK-NAS: 70) ───────────┐
 Pembahasan 5 Batch    :                                       ├──▶ DG-04 (TWK-INT: 36 + BIN: 31) ──┤
 — Bisa Paralel)       :                                       ├──▶ DG-05 (TWK-BEL: 51 + NKRI: 26) ─┼──▶ DG-08 (Blind-Solver & Fact-Check)
                                                               ├──▶ DG-06 (Pancasila: 101) ─────────┤            │
                                                               └──▶ DG-07 (UUD 1945: 94) ───────────┘            ▼
                                                                                                       DG-09 (Freeze Bank v2.0)
                                                                                                            │
Fase 3 (Skill & Web    :                                                                                    ├──▶ DG-10 (Engine CLI & Skill) ─┐
 — Bisa Paralel)       :                                                                                    └──▶ DG-11 (Web & PWA v2.1) ─────┼──▶ DG-12 (E2E & Parity) ──▶ DG-13 (Docs & Vault)
```

| ID | Fase | Judul Tiket | Prioritas | Ukuran | Depends On | Status |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: |
| `DG-01` | 0 | Pembaruan Skema TWK, Validator Multi-Sumber, & Koreksi Korpus Sumber | P0 | S | — | `[x] DONE` |
| `DG-02` | 0 | Skrip Importer Markdown → Draft JSON, Pembersih OCR, & Penyeimbang Kunci (`import_dhedi_twk.py`) | P0 | M | `DG-01` | `[x] DONE` |
| `DG-03` | 1 | Kurasi & Penyesuaian Pembahasan Batch 1: Nasionalisme (`70` soal) | P0 | L | `DG-02` | `[x] DONE` |
| `DG-04` | 1 | Kurasi & Penyesuaian Pembahasan Batch 2: Integritas (`36`) & Bahasa Indonesia (`31`) | P0 | L | `DG-02` | `[x] DONE` |
| `DG-05` | 1 | Kurasi & Penyesuaian Pembahasan Batch 3: Bela Negara (`51`) & NKRI/BTI (`26`) | P0 | L | `DG-02` | `[x] DONE` |
| `DG-06` | 1 | Kurasi & Penyesuaian Pembahasan Batch 4: Pilar Negara — Pancasila (`101` soal) | P0 | XL | `DG-02` | `[x] DONE` |
| `DG-07` | 1 | Kurasi & Penyesuaian Pembahasan Batch 5: Pilar Negara — UUD 1945 (`94` soal) | P0 | XL | `DG-02` | `[x] DONE` |
| `DG-08` | 2 | Audit *Blind-Solver* & Fact-Check Primer (31 Verifikasi + Pasal/Sejarah + Re-Audit) | P0 | L | `DG-03`..`DG-07` | `[x] DONE` |
| `DG-09` | 2 | Pembaruan `build_release_bank.py` Multi-Batch & Pembekuan Bank Soal `v2.0` (`559` soal) | P0 | M | `DG-08` | `[x] DONE` |
| `DG-10` | 3 | Integrasi Multi-Korpus `quiz_engine.py` & Sinkronisasi Paket Skill `skd-twk-tkp-drill` | P0 | M | `DG-09` | `[x] DONE` |
| `DG-11` | 3 | Integrasi Web Simulasi (`web/`, `build_web_assets.py`, Hapus Hardcode `150`, PWA `v2.1`) | P0 | M | `DG-09` | `[x] DONE` |
| `DG-12` | 4 | Uji Regresi Penuh, *Golden Parity* JS↔Python, Budget Payload, & E2E Playwright | P0 | M | `DG-10`, `DG-11` | `[x] DONE` |
| `DG-13` | 4 | Pembaruan `README.md`, Vault Logging, & Checklist Persetujuan Commit/Deploy | P1 | S | `DG-12` | `[x] DONE` |

> **Catatan paralelisme delegasi:**
> - Setelah `DG-02` selesai, seluruh 5 tiket Fase 1 (`DG-03`–`DG-07`) **100% independen** dan bisa didelegasikan paralel ke hingga 5 agent/sesi berbeda (pakai Prompt Delegasi di **Bagian 5**).
> - Setelah `DG-09` selesai, `DG-10` (Skill/CLI) dan `DG-11` (Web) bisa berjalan paralel.

---

## 4. Detail Tiket

### Fase 0 — Fondasi Skema, Koreksi Korpus, & Parser

#### `DG-01` — Pembaruan Skema TWK, Validator Multi-Sumber, & Koreksi Korpus Sumber
- **Priority:** P0 · **Size:** S · **Depends on:** — · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal_twk_dhedi_ghazali/01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md` (koreksi tabel Pokok Pikiran 1–4)
  - `schema/question_twk.schema.json`
  - `src/validate_bank.py`
  - `tests/test_validate_bank.py`
  - `docs/SCHEMA_AND_RUBRIC.md`
- **Scope:**
  - Perbaiki tabel `Pokok Pikiran Pembukaan (1–4)` di `01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md` (PP 1 = Persatuan/Sila 3, PP 2 = Keadilan Sosial/Sila 5, PP 3 = Kedaulatan Rakyat/Sila 4, PP 4 = Ketuhanan & Kemanusiaan/Sila 1 & 2).
  - Perluas pola `grounding.citations` pada `schema/question_twk.schema.json` dan `TWK_CITATION_RE` di `src/validate_bank.py` agar menerima dua format kanonik:
    1. Format `berASN`: `^\[Part #\d+ \| \d{2}:\d{2}\]$`
    2. Format `Dhedi R Ghazali`: `^\[[^\[\]|]+ \| \d{2,3}:\d{2}[–-]\d{2,3}:\d{2}\]$` (contoh: `"[FOKUS TWK #50 | 28:33–32:06]"` atau `"[SOAL INI PERNAH KELUAR, TWK CPNS NASIONALISME | 01:12–03:40]"`).
  - Pastikan `extract_md_citations()` pada `src/validate_bank.py` dapat memverifikasi sitasi format Dhedi secara verbatim di `bank_soal_twk_dhedi_ghazali/**/*.md` (termasuk menangani backtick di baris `- **Sumber:** \`[...]\``).
  - Tambahkan deteksi otomatis pada `validate_bank.py` agar **menolak (ERROR)** placeholder pembahasan sisa transkrip (misalnya pola `"Tidak dibahas eksplisit oleh pemateri"`, `"direenshot"`, `"soal nomor"`, `"Bos"` di `rationale.*`).
  - Dokumentasikan konvensi ID blok `101+` dan sitasi multi-sumber di `docs/SCHEMA_AND_RUBRIC.md`.
- **Acceptance Criteria:**
  - [x] `pytest -q tests/test_validate_bank.py` lulus 100%, termasuk test baru untuk sitasi Dhedi valid/tidak valid dan penolakan placeholder `rationale`.
  - [x] Validasi ulang seluruh 150 soal `v1.0` (`python3 src/validate_bank.py bank_soal/twk_0*.json bank_soal/tkp_0*.json --strict`) tetap `0 error / 0 warning`.

#### `DG-02` — Skrip Importer Markdown → Draft JSON, Pembersih OCR, & Penyeimbang Kunci
- **Priority:** P0 · **Size:** M · **Depends on:** `DG-01` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/import_dhedi_twk.py` (Python 3.12 stdlib-only)
  - `tests/test_import_dhedi_twk.py`
  - `data/dhedi_draft_01_nasionalisme.json` .. `data/dhedi_draft_05c_nkri_bti.json` (7 file, total 409 soal)
  - `data/dhedi_quarantine_20.json` (20 soal `Rekonstruksi Parsial` + alasan karantina)
- **Scope:**
  - Parse seluruh 7 file bank soal Markdown di `bank_soal_twk_dhedi_ghazali/` secara deterministik.
  - Pisahkan tepat 20 soal berstatus `Rekonstruksi Parsial Transkrip` ke `data/dhedi_quarantine_20.json`; proses 409 soal `Verbatim Layar` ke 7 file draft JSON.
  - Terapkan pemetaan subskill kanonik dan ID baru (`101+`), simpan ID asli di `seed_id` (`DG-<ID_LAMA>`), dan isi `grounding.source_files` + `grounding.citations` verbatim.
  - Terapkan kamus pembersih typo OCR aman (mis. `sesame` → `sesama`, `menganggu` → `mengganggu`, `pegerakan` → `pergerakan`, `mewujud- tujuan` → `mewujudkan tujuan`, `Bhineka` → `Bhinneka`, artefak `". He"` di akhir opsi) serta tandai kartu yang masih mencurigakan dengan field sementara `_needs_ocr_check` di file draft (`data/`), sebelum dibuang pada output final `bank_soal/`.
  - Lakukan **penyeimbangan kunci A–E deterministik** (rotasi/permutasi posisi opsi A–E yang aman — kecuali soal bertipe urutan khusus yang merujuk huruf opsi lain) sehingga setiap batch punya distribusi kunci tepat dalam rentang `18%–22%` per huruf.
  - Deteksi kemiripan `stem` (`SequenceMatcher >= 0.78`) terhadap 75 soal `v1.0` maupun sesama 409 soal baru dan laporkan di ringkasan stdout.
- **Acceptance Criteria:**
  - [x] `python3 src/import_dhedi_twk.py` berjalan deterministik (stdlib-only, exit code 0) menghasilkan tepat **409 soal draft** + **20 soal karantina**.
  - [x] Distribusi kunci A–E di setiap file draft berada dalam rentang `16%–24%`.
  - [x] `pytest -q tests/test_import_dhedi_twk.py` lulus 100%.

---

### Fase 1 — Kurasi & Penulisan Ulang Pembahasan Gaya `botSKD` (Paralel 5 Batch)

> **Wajib untuk seluruh tiket `DG-03` s.d. `DG-07`:** Delegasi agent WAJIB memakai **Master Prompt Penyesuaian Pembahasan** pada **Bagian 5.1** dokumen ini. Setiap file output di `bank_soal/twk_dg_*.json` harus lulus `python3 src/validate_bank.py <file> --strict --report` dengan **0 error / 0 warning** (termasuk `length-bias <= 30%`, `key balance 12%–28%`, `<= 25 kata/kalimat`, 0 token terlarang, 0 placeholder).

#### `DG-03` — Kurasi & Penyesuaian Pembahasan Batch 1: Nasionalisme (`70` soal)
- **Priority:** P0 · **Size:** L · **Depends on:** `DG-02` · **Status:** `[x] DONE`
- **Deliverables:** `bank_soal/twk_dg_01_nasionalisme.json` (`TWK-NAS-101`–`170`)
- **Scope:**
  - Bersihkan sisa typo OCR pada `stem` & `options` tanpa mengubah substansi soal pemateri; samakan panjang opsi yang terlalu jomplang agar rasio panjang `<= 2.2x` dan *length-bias* kunci `<= 30%`.
  - Tulis ulang `rationale.key_reason`, `rationale.option_analysis[A..E]`, dan `rationale.mnemonic` sesuai gaya `bahasa-indonesia-plain` (`botSKD`).
  - Lengkapi `topic_tag`, `difficulty`, `discriminator_axis`, `decision_tree_node` (rujuk Klaster 1 / Sumbu 1–5 `08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`), `trap_tags`, `rule_confidence`, dan `grounding.primary_ref`.
  - Beri perhatian khusus pada 4 kartu ber-`Catatan Verifikasi` dan cek akurasi fakta sejarah pergerakan/diplomasi.
- **Acceptance Criteria:**
  - [x] Tepat 70 soal valid (`TWK-NAS-101`–`170`), 0 field sementara (`_*`).
  - [x] `python3 src/validate_bank.py bank_soal/twk_01_nasionalisme.json bank_soal/twk_dg_01_nasionalisme.json --strict --report` → **0 error / 0 warning**.

#### `DG-04` — Kurasi & Penyesuaian Pembahasan Batch 2: Integritas (`36`) & Bahasa Indonesia (`31`)
- **Priority:** P0 · **Size:** L · **Depends on:** `DG-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/twk_dg_02_integritas.json` (`TWK-INT-101`–`136`, 36 soal)
  - `bank_soal/twk_dg_04_bahasa_indonesia.json` (`TWK-BIN-101`–`131`, 31 soal)
- **Scope:**
  - Integritas (36): pastikan pemetaan 9 Nilai Integritas KPK (Inti: jujur, disiplin, tanggung jawab; Etos kerja: mandiri, kerja keras, sederhana; Sikap: berani, peduli, adil) selaras dengan syarat perlu di `08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md` (Klaster 2). Verifikasi 2 kartu ber-`Catatan Verifikasi`.
  - Bahasa Indonesia (31): jaga keutuhan teks paragraf/kalimat efektif/ejaan pada `stem` dan `options` (**jangan** secara tidak sengaja membetulkan kesalahan ejaan/kalimat tidak efektif yang justru sedang diuji oleh soal!). Rujuk kaidah EYD V / KBBI VI resmi di `primary_ref`. Verifikasi 1 kartu ber-`Catatan Verifikasi`.
- **Acceptance Criteria:**
  - [x] Tepat 36 soal `TWK-INT` + 31 soal `TWK-BIN` valid.
  - [x] `python3 src/validate_bank.py bank_soal/twk_02_integritas.json bank_soal/twk_dg_02_integritas.json bank_soal/twk_04_bahasa_indonesia.json bank_soal/twk_dg_04_bahasa_indonesia.json --strict --report` → **0 error / 0 warning**.

#### `DG-05` — Kurasi & Penyesuaian Pembahasan Batch 3: Bela Negara (`51`) & NKRI/BTI (`26`)
- **Priority:** P0 · **Size:** L · **Depends on:** `DG-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/twk_dg_03_bela_negara.json` (`TWK-BEL-101`–`151`, 51 soal)
  - `bank_soal/twk_dg_05c_nkri_bti.json` (`TWK-PIL-296`–`321`, 26 soal)
- **Scope:**
  - Bela Negara (51): selaraskan pembeda 5 Nilai Dasar Bela Negara, ATHG, ancaman militer vs nirmiliter, Sishankamrata, dan UU No. 3/2002 jo. UU No. 23/2019 (Klaster 3). Verifikasi 6 kartu ber-`Catatan Verifikasi`.
  - NKRI & Bhinneka Tunggal Ika (26): beri prefix `topic_tag` yang jelas (`NKRI: ...` atau `Bhinneka Tunggal Ika: ...`) karena masuk subskill `TWK-PIL`. Verifikasi 1 kartu ber-`Catatan Verifikasi`.
- **Acceptance Criteria:**
  - [x] Tepat 51 soal `TWK-BEL` + 26 soal `TWK-PIL` (NKRI/BTI) valid.
  - [x] `python3 src/validate_bank.py bank_soal/twk_03_bela_negara.json bank_soal/twk_dg_03_bela_negara.json bank_soal/twk_dg_05c_nkri_bti.json --strict --report` → **0 error / 0 warning**.

#### `DG-06` — Kurasi & Penyesuaian Pembahasan Batch 4: Pilar Negara — Pancasila (`101` soal)
- **Priority:** P0 · **Size:** XL · **Depends on:** `DG-02` · **Status:** `[x] DONE`
- **Deliverables:** `bank_soal/twk_dg_05a_pancasila.json` (`TWK-PIL-101`–`201`, 101 soal)
- **Scope:**
  - Kurasi 101 soal Pancasila (pengamalan Sila 1–5, kedudukan Dasar Negara vs Ideologi vs Pandangan Hidup, sejarah BPUPKI/PPKI/Piagam Jakarta, Tap MPR No. I/MPR/2003).
  - Gunakan `topic_tag` berawalan `"Pancasila — ..."` (mis. `"Pancasila — Pengamalan Sila 2"`, `"Pancasila — Dasar Negara"`).
  - Verifikasi ketat 12 kartu ber-`Catatan Verifikasi` dan pastikan soal bernarasi multi-sila / identifikasi pernyataan 1–5 memiliki analisis eliminasi konkret per nomor/opsi.
- **Acceptance Criteria:**
  - [x] Tepat 101 soal valid (`TWK-PIL-101`–`201`).
  - [x] `python3 src/validate_bank.py bank_soal/twk_dg_05a_pancasila.json --strict --report` → **0 error / 0 warning**.

#### `DG-07` — Kurasi & Penyesuaian Pembahasan Batch 5: Pilar Negara — UUD 1945 (`94` soal)
- **Priority:** P0 · **Size:** XL · **Depends on:** `DG-02` · **Status:** `[x] DONE`
- **Deliverables:** `bank_soal/twk_dg_05b_uud_1945.json` (`TWK-PIL-202`–`295`, 94 soal)
- **Scope:**
  - Kurasi 94 soal UUD NRI Tahun 1945 (Pembukaan & 4 Pokok Pikiran, pasal-pasal pasca Amandemen I–IV, kewenangan MPR/DPR/DPD/Presiden/MA/MK/KY/BPK, grasi/rehabilitasi vs amnesti/abolisi).
  - **Cek OCR nomor pasal secara wajib:** saat audit ditemukan typo OCR seperti `"Pasal 248 UUD NRI Tahun 1945"` (seharusnya `Pasal 24B` tentang Komisi Yudisial!). Periksa seluruh nomor pasal berhuruf (`22E`, `23E`, `24A`, `24B`, `24C`, `28A`–`28J`, `36A`–`36C`) terhadap naskah resmi UUD NRI Tahun 1945.
  - Gunakan `topic_tag` berawalan `"UUD 1945 — ..."`. Verifikasi 5 kartu ber-`Catatan Verifikasi`.
- **Acceptance Criteria:**
  - [x] Tepat 94 soal valid (`TWK-PIL-202`–`295`), bebas typo OCR nomor pasal (`248` → `24B`, dst.).
  - [x] `python3 src/validate_bank.py bank_soal/twk_dg_05b_uud_1945.json --strict --report` → **0 error / 0 warning**.

---

### Fase 2 — QA *Blind-Solver*, Fact-Check Primer, & Freeze Rilis `v2.0`

#### `DG-08` — Audit *Blind-Solver* & Fact-Check Primer (`409` soal baru)
- **Priority:** P0 · **Size:** L · **Depends on:** `DG-03`–`DG-07` · **Status:** `[x] DONE`
- **Deliverables:**
  - `data/qa_blind_solver_dhedi_report.md`
  - Revisi langsung pada file `bank_soal/twk_dg_*.json` yang ditemukan bermasalah
- **Scope:**
  - Jalankan *Blind-Solver* (subagent independen yang hanya melihat `id`, `stem`, dan `options` tanpa `scoring`/`rationale`) pada seluruh 409 soal baru (dipecah per batch ~50–70 soal agar akurat).
  - Lakukan *fact-check* primer 100% atas:
    1. Seluruh **31 soal** asal `Catatan Verifikasi` (kunci inferensi).
    2. Seluruh soal yang menyebut nomor pasal UUD 1945, tahun/tokoh sejarah, atau undang-undang.
    3. Seluruh soal yang mengalami *mismatch* atau *low/medium confidence* pada *Blind-Solver*.
  - Perbaiki setiap soal yang ambigu/keliru lalu re-audit *blind* hingga **0 mismatch tak terselesaikan**.
- **Acceptance Criteria:**
  - [x] `data/qa_blind_solver_dhedi_report.md` memuat ringkasan hasil audit 409/409 soal, daftar temuan + resolusi, dan status akhir lolos.
  - [x] Validasi gabungan seluruh 484 TWK + 75 TKP (`validate_bank.py --strict --report`) → **0 error / 0 warning**, distribusi kunci TWK agregat `16%–24%`, *length-bias* `<= 30%`.

#### `DG-09` — Pembaruan `build_release_bank.py` Multi-Batch & Pembekuan Bank Soal `v2.0`
- **Priority:** P0 · **Size:** M · **Depends on:** `DG-08` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_release_bank.py` (diperbarui mendukung multi-batch dinamis)
  - `bank_soal/bank_twk_v1.json` (terkompilasi **484** soal TWK: 75 `v1.0` + 409 `Dhedi`)
  - `bank_soal/bank_tkp_v1.json` (tetap **75** soal TKP, checksum tidak berubah)
  - `bank_soal/manifest_v1.json` (`version: "2.0"`, SHA-256 & metrik baru, `source_counts`)
  - `data/spot_check_sample_v2.md` (~10% sampel menantang dari 409 soal baru untuk review user)
- **Scope:**
  - Perbarui `_load_batch_files()` di `src/build_release_bank.py` agar memuat `twk_0[1-5]_*.json` + `twk_dg_*.json` (tanpa hardcode `len == 75`), tetap mempertahankan urutan deterministik (75 soal `v1.0` di depan, disusul 409 soal `v2.0`).
  - Tambahkan ringkasan `source_counts` (`berasn_v1: 75`, `dhedi_ghazali_v2: 409`) di `manifest_v1.json`.
  - Pastikan `bank_tkp_v1.json` dan 75 ID pertama `bank_twk_v1.json` identik 100% dengan `v1.0`.
- **Acceptance Criteria:**
  - [x] `python3 src/build_release_bank.py` berjalan bersih (exit code 0) dan `validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict --report` lulus **0 error / 0 warning**.
  - [x] Seluruh 150 ID `v1.0` tetap ada dan tidak berubah strukturnya.

---

### Fase 3 — Integrasi Engine CLI, Agent Skill, & Web Simulasi

#### `DG-10` — Integrasi Multi-Korpus `quiz_engine.py` & Sinkronisasi Skill `skd-twk-tkp-drill`
- **Priority:** P0 · **Size:** M · **Depends on:** `DG-09` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/quiz_engine.py` + `tests/test_quiz_engine.py`
  - Sinkronisasi ke `~/.gemini/config/skills/skd-twk-tkp-drill/` (`scripts/quiz_engine.py`, `data/bank_twk_v1.json`, `data/manifest_v1.json`, `data/bank_soal_twk_dhedi_ghazali/`, `SKILL.md`, `README.md`)
- **Scope:**
  - Perbarui `CORPUS_FOLDERS` di `src/quiz_engine.py` agar domain `twk` memindai **kedua** folder korpus: `("twk_skd_cpns_berasn", "bank_soal_twk_dhedi_ghazali")` (termasuk subfolder `05_BANK_SOAL_PILAR_NEGARA/` secara rekursif saat perintah `search` dan `lookup`).
  - Tambahkan flag opsional `--source <all|berasn|dhedi>` pada subcommand `start` dan `next` (default `all`) berdasarkan `seed_id` (`DG-*` vs lainnya) / `grounding.source_files` agar pengguna bisa fokus drill soal Dhedi bila diinginkan.
  - Verifikasi mode `mix` tetap bergantian seimbang `TWK ↔ TKP` meski jumlah TWK 484 vs TKP 75, dan verifikasi kompatibilitas SQLite state lama (migrasi mulus tanpa reset).
  - Sinkronkan semua file ke `~/.gemini/config/skills/skd-twk-tkp-drill/` dengan verifikasi SHA-256 100%, serta perbarui deskripsi jumlah soal di `SKILL.md` dan `README.md` skill (`150` → `559`).
- **Acceptance Criteria:**
  - [x] `quiz_engine.py search --domain twk "Staatsfundamentalnorm"` menemukan hasil dari `bank_soal_twk_dhedi_ghazali/`.
  - [x] `quiz_engine.py start --mode twk --source dhedi` dan `--mode mix` berjalan normal tanpa kebocoran kunci.
  - [x] `pytest -q tests/test_quiz_engine.py` lulus 100% dan checksum artefak repo vs direktori skill identik 100%.

#### `DG-11` — Integrasi Web Simulasi (`web/`, `build_web_assets.py`, & PWA `v2.1`)
- **Priority:** P0 · **Size:** M · **Depends on:** `DG-09` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_web_assets.py` + `tests/test_build_web_assets.py`
  - `web/js/engine.js` (parity flag `source` opsional jika ditambahkan di `DG-10`)
  - `web/index.html`, `web/js/app.js`, `web/css/styles.css`, `web/sw.js` (`botskd-v2.1`)
- **Scope:**
  - Jalankan `python3 src/build_web_assets.py` dan tambahkan `source_counts` di `web_meta.json`.
  - Hapus angka hardcode `150` di `web/index.html` (`<meta name="description">`, placeholder `#stat-seen`) agar seluruh metrik dinamis dari `web_meta.json` / `app.bank.length`.
  - Tambahkan badge sumber ringan di kartu pembahasan (`berASN` vs `Dhedi R Ghazali`) dan (opsional) pemilih sumber pada panel filter lipat di Beranda tanpa menambah tinggi beranda *above-the-fold* di mobile (`375×812`).
  - Bump nama cache shell Service Worker di `web/sw.js` ke `botskd-v2.1` (cache data otomatis diperbarui melalui `bank_hash` baru).
  - Pastikan progres `localStorage` lama (`botskd_state_v1`) terload mulus tanpa error.
- **Acceptance Criteria:**
  - [x] `python3 src/build_web_assets.py --check` keluar dengan exit code `0`; `web_meta.json` melaporkan `total_items: 559` (`TWK: 484`, `TKP: 75`).
  - [x] Ukuran payload `web/data/bank_twk_v1.json` terukur dan halaman beranda HP `375×812` tetap zero-scroll (6 kartu mode + tombol `Mulai latihan` di atas lipatan).

---

### Fase 4 — Verifikasi E2E, Dokumentasi, & Persiapan Rilis

#### `DG-12` — Uji Regresi Penuh, *Golden Parity*, & E2E Playwright
- **Priority:** P0 · **Size:** M · **Depends on:** `DG-10`, `DG-11` · **Status:** `[x] DONE`
- **Deliverables:**
  - `tests/test_web_engine.mjs` (diperbarui mencakup soal `DG-*` & filter `source`)
  - `data/v2_integration_e2e_report.md`
- **Scope:**
  - Jalankan seluruh gerbang verifikasi otomatis:
    1. `python3 src/validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict --report`
    2. `pytest -q` (seluruh unit test Python)
    3. `python3 src/build_web_assets.py --check`
    4. `node --test tests/test_web_engine.mjs` (*golden parity* JS vs Python 0 selisih)
  - Jalankan E2E Playwright Chromium (`1280×800` & `375×812`, Light & Dark): mulai sesi TWK/Mix/Weak-Axis/Minimal-Pair, cek soal baru `TWK-*-101+` tampil bersih tanpa artefak OCR/placeholder, cek migrasi `localStorage` dari state `v1.0`, cek offline PWA, dan pastikan **0 console error / 0 horizontal scroll**.
- **Acceptance Criteria:**
  - [x] Semua perintah validasi & test lulus 100% tanpa regresi.
  - [x] Laporan `data/v2_integration_e2e_report.md` mencatat seluruh metrik sebelum/sesudah (ukuran file, waktu muat, hasil Playwright).

#### `DG-13` — Pembaruan Dokumentasi, Vault Logging, & Checklist Rilis
- **Priority:** P1 · **Size:** S · **Depends on:** `DG-12` · **Status:** `[x] DONE`
- **Deliverables:**
  - `README.md` (perbarui jumlah soal `150` → `559` dan sumber materi)
  - `~/vault/01-Projects/botSKD/index.md`, `decisions.md`, `session-log.md`, `changelog.md`
- **Scope:**
  - Mutakhirkan status semua tiket `DG-01`–`DG-13` di dokumen ini.
  - Catat ADR rilis `v2.0` di `decisions.md` dan log sesi di `session-log.md` + `changelog.md`.
  - **Jangan commit, push, atau deploy Cloudflare Pages** sebelum mendapat persetujuan eksplisit user; siapkan ringkasan `git status` & daftar langkah rilis (push `gusnaldikrist/botSKD`, push repo publik `gusnaldikrist/skd-twk-tkp-drill`, dan `wrangler pages deploy web --project-name botskd --branch main`).
- **Acceptance Criteria:**
  - [x] Seluruh dokumentasi repo & vault sinkron dengan angka aktual `v2.0`.
  - [x] Working tree bersih dari file sementara tak diinginkan dan siap di-review user untuk persetujuan commit/deploy *(commit, push, dan `wrangler pages deploy` ditahan menunggu persetujuan eksplisit user)*.

---

## 5. Prompt Delegasi Siap Pakai

### 5.1 Master Prompt Penyesuaian Pembahasan Soal (Wajib Disertakan pada `DG-03`–`DG-07`)

Salin blok prompt berikut secara utuh ke dalam instruksi setiap agent yang mengerjakan kurasi & penulisan ulang pembahasan soal:

````markdown
## KONTEKS & TUGAS PENYESUAIAN PEMBAHASAN (`botSKD` v2.0)

Kamu bertugas mengonversi dan menyunting draft soal TWK hasil ekstraksi playlist Dhedi R Ghazali menjadi objek JSON kanonik `botSKD` yang **100% selaras** dengan gaya pembahasan `bank_soal/twk_01..05_*.json` (`v1.0`), `docs/SCHEMA_AND_RUBRIC.md`, dan `references/format-pembahasan.md`.

### A. Aturan Keras Gaya Pembahasan (`bahasa-indonesia-plain` + Rubrik `botSKD`)

1. **Dilarang keras menyalin gaya lisan transkrip atau placeholder.**
   - Hapus total kalimat seperti `"Tidak dibahas eksplisit oleh pemateri..."`, `"Nah, jawaban paling tepat itu adalah D, Bos"`, `"silakan direenshot"`, `"Kita lanjut soal nomor..."`, atau penggalan kalimat terpotong.
   - Setiap dari kelima opsi (`option_analysis.A` sampai `E`) **WAJIB** memiliki analisis operasional yang utuh, faktual, dan spesifik.
2. **Kalimat Aktif S–P–O & Satu Ide per Kalimat:**
   - Tulis dengan pola Subjek–Predikat–Objek yang lugas (contoh: `"Opsi ini menolak diskriminasi..."`, `"Pasal 24C memberi MK kewenangan..."`).
   - Pecah kalimat bertingkat panjang menjadi dua kalimat pendek.
3. **Batas Keras Panjang Kalimat (`<= 25` kata/kalimat):**
   - Setiap kalimat pada `rationale.key_reason`, `rationale.option_analysis[A..E]`, dan `rationale.mnemonic` **tidak boleh melebihi 25 kata** (target ideal **12–20 kata/kalimat**).
4. **Anti *List-Echo*:**
   - Jangan menggugurkan opsi hanya dengan menulis *"Opsi ini tidak sesuai kata kunci di atas"* atau *"X termasuk daftar Y"*.
   - Jelaskan **makna operasional** tindakan/konsep pada opsi tersebut, lalu sebutkan **alasan konkret** mengapa opsi itu tepat atau gugur terhadap variabel kunci pada `stem`.
5. **Daftar Token & Singkatan Terlarang di seluruh `rationale.*` (WAJIB 0 kemunculan):**
   - `vs` (ganti: `dibandingkan` atau `melawan`)
   - `info` (ganti: `informasi`)
   - `terkait` (ganti: `tentang`, `mengenai`, atau `soal`)
   - `mis.` (ganti: `misalnya`)
   - `yang mana`, `yaitu adalah`, `yg`, `dgn`, `utk`, `dll`, `dsb`
6. **Struktur Exact Tiap Field `rationale`:**
   - `key_reason`: 1–2 kalimat aktif S–P–O yang mengunci inti jawaban benar dan menghubungkannya ke variabel soal.
   - `option_analysis.A..E`: masing-masing 1–2 kalimat aktif S–P–O. Opsi benar diawali penegasan tepat (`"Opsi ini tepat karena..."` / `"Opsi ini benar karena..."`); opsi pengecoh menjelaskan konsep/tindakan opsi lalu alasan gugurnya (`"Opsi ini keliru karena..."` / `"Opsi ini masuk ranah Sila X karena..."` / `"Opsi ini gugur karena..."`).
   - `mnemonic`: tepat 1 kalimat jembatan keledai yang ringkas, padat, mudah diingat (`<= 25` kata, tanpa token terlarang).
   - `point_5_vs_4_diff`: selalu `null` (khusus TWK).

### B. Aturan Sunting Teks Soal, Opsi, & Metadata Pedagogi

1. **Pembersihan OCR Tanpa Mengubah Substansi:**
   - Perbaiki typo OCR yang jelas (`sesame` → `sesama`, `menganggu` → `mengganggu`, `pegerakan` → `pergerakan`, `Pasal 248` → `Pasal 24B`, artefak spasi/tanda baca).
   - **Pengecualian `TWK-BIN`:** Jangan pernah memperbaiki kesalahan ejaan/kalimat tidak efektif yang justru menjadi objek pengujian pada soal Bahasa Indonesia.
2. **Anti Length-Bias & Rasio Panjang Opsi:**
   - Jaga rasio panjang opsi terpanjang dibagi terpendek pada satu soal idealnya `<= 2,2x` (maksimal tanpa warning validator).
   - Pastikan secara agregat dalam satu batch, opsi kunci benar yang menjadi opsi terpanjang **tidak melebihi 30%**.
   - Pertahankan distribusi huruf kunci A–E seimbang dalam rentang **12%–28%** per batch.
3. **Pengisian Metadata Pedagogi (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`):**
   - `discriminator_axis`: tulis sumbu/klaster pembeda secara spesifik tanpa kata `vs` jika muncul di rationale (di `discriminator_axis` boleh ringkas, misalnya `"Klaster 4 Q3 (Persatuan dibandingkan Kemanusiaan)"` atau `"Klaster 5 Q2 (Kewenangan MA dibandingkan MK)"`).
   - `decision_tree_node`: simpul pohon keputusan (mis. `"Klaster 1 Q3"`, `"Klaster 2 Q2"`, `"Klaster 3 Q1"`, `"Klaster 4 Q3"`, `"Klaster 5 Q1"`, `"Klaster 6 Q2"`).
   - `trap_tags`: minimal 1 tag `snake_case` yang akurat (mis. `konteks_sila_melenceng`, `hierarki_sikap_kebangsaan`, `kualitas_positif_tanpa_syarat`, `salah_level_konsep`, `tail_clause_poison`, `absolutisme_bermoral`, `separuh_syarat_pelaku`, `dampak_turunan`, `tukar_kewenangan_lembaga`, `salah_pasal_uud`, `kalimat_tidak_efektif`).
   - `rule_confidence`: `"HARD_RULE"` untuk pasal UUD, UU, fakta sejarah, kaidah EYD V/KBBI VI, dan butir resmi Pancasila; `"HEURISTIK_PEMATERI"` untuk pembeda tafsir konteks/hierarki sikap.
   - `grounding.primary_ref`: sebutkan rujukan hukum/konsep primer yang akurat (mis. `"Tap MPR No. I/MPR/2003 (Butir Sila ke-2 dan ke-3)"`, `"UUD NRI Tahun 1945 Pasal 24C ayat (1)"`, `"UU No. 23 Tahun 2019 tentang PSDN"`, `"EYD-V/KBBI-VI: Kalimat Efektif"`).
   - `grounding.source_files` & `grounding.citations`: pertahankan path relatif file sumber `bank_soal_twk_dhedi_ghazali/...` dan sitasi verbatim `[Episode | MM:SS–MM:SS]` persis seperti aslinya (jangan diubah formatnya).
   - Buang semua key sementara berawalan `_` (seperti `_needs_ocr_check`) sebelum menyimpan file final; patuhi ketat `additionalProperties: false` (tepat 18 properti tingkat atas).

### C. Contoh Transformasi Nyata (*Before → After* Gold-Standard)

**BEFORE (Kartu Markdown Mentah `TWK-NAS-001` di `02_BANK_SOAL_NASIONALISME.md`):**
- Opsi D mengandung typo OCR: `Tidak melakukan diskriminasi terhadap sesame warga negara`
- Pembahasan mentah:
  - Alasan Opsi Benar: `"Nah, ini jawaban paling tepat itu adalah D, . Kenapa? Ya, karena diskriminasi itu ya itu sila kedua terhadap sesama warga negara. Jadi, diskriminasi itu bisa berdasarkan suku, bisa berdasarkan agama, bisa berdasarkan daerah, bisa berdasarkan antar g"`
  - Eliminasi A, B, C, E: `"Tidak dibahas eksplisit oleh pemateri dalam transkrip; opsi tidak selaras dengan kata kunci pembahasan di atas."`

**AFTER (Objek JSON Final `TWK-NAS-101` — 100% Lolos `validate_bank.py --strict`):**
```json
{
  "id": "TWK-NAS-101",
  "domain": "TWK",
  "subskill": "TWK-NAS",
  "topic_tag": "Dimensi Realitas Nilai Persatuan dan Kemanusiaan",
  "item_type": "cat_5opt",
  "pair_id": null,
  "pair_variable": null,
  "difficulty": "medium",
  "stem": "Berikut ini yang merupakan dimensi realitas nilai persatuan sekaligus kemanusiaan di dalam Pancasila adalah...",
  "options": {
    "A": "Menumbuhkan rasa cinta tanah air melalui pengenalan sejarah perjuangan bangsa.",
    "B": "Menumbuhkan sikap tenggang rasa dan tepa selira dalam pergaulan sehari-hari.",
    "C": "Menjaga moral dan etika yang baik dalam pergaulan di lingkungan masyarakat.",
    "D": "Tidak melakukan diskriminasi terhadap sesama warga negara atas dasar perbedaan.",
    "E": "Menghindarkan diri dari sikap primordialisme dan etnosentrisme yang memecah belah."
  },
  "scoring": {
    "correct_key": "D"
  },
  "discriminator_axis": "Klaster 4 Q3 (Irisan Nilai Kemanusiaan Sila 2 dan Persatuan Sila 3)",
  "decision_tree_node": "Klaster 4 Q3",
  "trap_tags": [
    "konteks_sila_melenceng",
    "separuh_syarat_pelaku"
  ],
  "rule_confidence": "HARD_RULE",
  "grounding": {
    "source_files": [
      "bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"
    ],
    "citations": [
      "[FOKUS TWK #50 | 28:33–32:06]"
    ],
    "primary_ref": "Tap MPR No. I/MPR/2003 (Pengamalan Pancasila Sila ke-2 dan Sila ke-3)"
  },
  "rationale": {
    "key_reason": "Tindakan menolak diskriminasi antarsesama warga negara memadukan pengakuan kesetaraan martabat manusia dengan semangat menjaga persatuan bangsa. Sikap tersebut mewujudkan nilai kemanusiaan sila kedua sekaligus persatuan sila ketiga.",
    "option_analysis": {
      "A": "Opsi ini hanya menonjolkan rasa cinta tanah air pada lingkup persatuan bangsa. Kalimat tersebut belum memuat unsur perlindungan martabat kemanusiaan.",
      "B": "Opsi ini berfokus pada empati dan tenggang rasa antarpribadi yang merujuk sila kedua. Pernyataan tersebut belum menyentuh aspek keutuhan warga negara.",
      "C": "Opsi ini menekankan etika pergaulan sosial yang terlalu umum bagi kedua nilai. Tindakan tersebut belum mengikat dimensi persatuan kebangsaan.",
      "D": "Opsi ini tepat karena menolak diskriminasi menjaga hak setara manusia sekaligus merawat keutuhan warga lintas suku dan agama. Kedua nilai Pancasila hadir utuh.",
      "E": "Opsi ini mencegah sikap kedaerahan sempit yang mengancam persatuan pada sila ketiga. Namun, pilihan ini tidak secara langsung menegaskan kesetaraan derajat manusia."
    },
    "mnemonic": "Tolak diskriminasi sesama warga menggabungkan kesetaraan Sila 2 dan keutuhan Sila 3.",
    "point_5_vs_4_diff": null
  },
  "seed_id": "DG-TWK-NAS-001"
}
```
````

---

### 5.2 Template Prompt Delegasi per Tiket (Siap Copy-Paste ke Agent Delegasi)

Gunakan templat berikut saat mendelegasikan masing-masing tiket (ganti placeholder `{{...}}` sesuai tiket target):

````markdown
Kamu adalah agent eksekutor di repositori `~/dev/botSKD`.
Baca terlebih dahulu:
1. `~/dev/botSKD/AGENTS.md`
2. `~/dev/botSKD/docs/TICKETS_INTEGRASI_TWK_V2.md` (fokus pada tiket `{{TICKET_ID}}` dan **Bagian 5.1 Master Prompt Penyesuaian Pembahasan**)
3. `~/dev/botSKD/docs/SCHEMA_AND_RUBRIC.md`
4. Contoh gaya bank soal kanonik di `~/dev/botSKD/bank_soal/twk_01_nasionalisme.json` dan `~/dev/botSKD/bank_soal/twk_05_pilar_negara.json` (baca 3–5 item saja sebagai referensi gaya).

Tugasmu adalah mengeksekusi tiket **`{{TICKET_ID}}`** sampai tuntas:
- **Input:** `{{INPUT_PATH}}`
- **Deliverable:** `{{OUTPUT_PATH}}` (rentang ID: `{{ID_RANGE}}`, jumlah eksak: `{{ITEM_COUNT}}` soal)
- **Aturan Wajib:**
  - Terapkan 100% aturan pada **Bagian 5.1 Master Prompt Penyesuaian Pembahasan** (kalimat aktif S–P–O, `<= 25` kata/kalimat, 0 token terlarang, 0 placeholder, anti *list-echo*, bersih dari typo OCR & slip fakta).
  - Jangan mengubah 150 soal `v1.0` (`bank_soal/twk_01..05_*.json` dan `tkp_01..06_*.json`).
  - Jangan melakukan `git commit` atau `git push`.

**Verifikasi Wajib Sebelum Melapor Selesai:**
1. Jalankan:
   ```bash
   python3 src/validate_bank.py {{VALIDATION_TARGETS}} --strict --report
   ```
   Pastikan hasil **0 error / 0 warning** (termasuk distribusi kunci, *length-bias*, panjang kalimat, token terlarang, dan validitas sitasi).
2. Laporkan ringkasan hasil: jumlah soal terkonversi, daftar koreksi OCR/fakta penting (terutama kartu ber-`Catatan Verifikasi`), dan output ringkas `validate_bank.py --strict --report`.
````

---

## 6. Definition of Done (DoD) Rilis `botSKD v2.0`

- [x] `bank_soal/bank_twk_v1.json` (**484** soal) + `bank_soal/bank_tkp_v1.json` (**75** soal) + `bank_soal/manifest_v1.json` (`version: "2.0"`) lulus `validate_bank.py --strict --report` dengan **0 error / 0 warning**.
- [x] Audit *Blind-Solver* + *fact-check* primer 409 soal baru selesai (`0` mismatch tak terselesaikan) dan terdokumentasi di `data/qa_blind_solver_dhedi_report.md`.
- [x] Seluruh 150 ID `v1.0` tidak berubah (kompatibel 100% dengan SQLite state skill dan `localStorage` user web).
- [x] `pytest -q`, `python3 src/build_web_assets.py --check`, `node --test tests/test_web_engine.mjs` (*golden parity*), dan E2E Playwright (desktop & mobile) lulus 100%.
- [x] Paket skill `~/.gemini/config/skills/skd-twk-tkp-drill/` tersinkron SHA-256 100% dan `SKILL.md` / `README.md` terbarui.
- [x] Vault (`index.md`, `decisions.md`, `session-log.md`, `changelog.md`) diperbarui dan siap menunggu persetujuan eksplisit user untuk commit, push, serta deploy ke `https://botskd.pages.dev` *(belum dieksekusi sampai ada persetujuan user)*.
