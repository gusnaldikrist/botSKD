# Tickets — Integrasi Bank Soal & Materi TKP `berASN` ke `botSKD` (`v2.1`)

> Proyek: `botSKD` (`~/dev/botSKD`) · Vault hub: `~/vault/01-Projects/botSKD/index.md`
> Rujukan MVP `v1.0`: `docs/TICKETS.md` (`SKD-01`–`SKD-14`, `[x] DONE`, 150 soal)
> Rujukan Web `v1.1`/`v2.0`: `docs/TICKETS_WEB.md` (`WEB-01`–`WEB-10`, `[x] DONE`)
> Rujukan Integrasi TWK `v2.0`: `docs/TICKETS_INTEGRASI_TWK_V2.md` (`DG-01`–`DG-13`, `[x] DONE`, 559 soal)
> Sumber Ekstraksi Baru: `bank_soal_dan_materi_tkp_berasn/` (sesi `ses_d3b8c1071ffe9uIfCjyfH0mEtW`, 9 video, 57 kartu soal unik + 3 file panduan)
> Tanggal dibuat: 2026-12-30 · Target rilis: **Bank Soal `v2.1` (`616` soal: 484 TWK + 132 TKP) + Skill `skd-twk-tkp-drill` + Web PWA `v2.2`**

---

## 1. Ringkasan Audit & Keputusan Kontrak Integrasi

Hasil audit langsung terhadap `bank_soal_dan_materi_tkp_berasn/` dibandingkan basis kode `botSKD v2.0`:

1. **Zero Duplikat dengan `v1.0`:** Seluruh **57 kartu soal TKP `berASN`** memiliki **0 overlap tinggi** (`similarity >= 0,65`) dengan 75 soal TKP `Fandi AP` (`v1.0`) — 100% *knowledge* baru. Satu PR tanpa opsi/skor di `04_SOSIAL_BUDAYA.md` tetap diabaikan dari bank CAT.
2. **Keamanan State User (559 ID `v2.0` Immutable):** Seluruh 484 ID TWK (`TWK-*-001..021`, `101..321`) dan 75 ID TKP `v1.0` (`TKP-*-001..014`) **dilarang diubah** agar progres SQLite skill dan `localStorage` user web tidak rusak.
3. **Skema ID & Prefix Sumber Baru:**
   - Seluruh soal TKP baru memakai blok ID **`101+`** per aspek (`TKP-PP-101..103`, `TKP-JK-101`, `TKP-SB-101..114`, `TKP-TIK-101..110`, `TKP-PRO-101..117`, `TKP-AR-101..112`) — valid terhadap regex `^TKP-(PP|JK|SB|TIK|PRO|AR)-\d{3}$`.
   - `seed_id` memakai prefix **`BA-`** (misalnya `"BA-TKP-SB-001"`) agar terbedakan tegas dari `TKP-MAT-*` (`Fandi AP`) dan `DG-*` (`Dhedi R Ghazali`).
4. **Penanganan 40 Soal Gradasi Penuh vs. 17 Soal `Parsial Audio`:**
   - **40 soal Gradasi Penuh** memiliki permutasi skor `5–4–3–2–1` terverifikasi layar/audio (0 cacat permutasi).
   - **17 soal `Parsial Audio`** (`9` TIK + `8` Profesionalisme) memiliki teks soal lengkap, 5 opsi lengkap, kunci Poin 5 terverifikasi, serta `Catatan Opsi Lain` pemateri, tetapi skor `4–3–2–1` tidak disebut eksplisit di video.
   - **Desain Modular (Fleksibel):** 17 soal ini diisolasi pada tiket tersendiri (**`TB-05`** → `tkp_ba_04b_tik_calibrated.json` & `tkp_ba_05b_profesionalisme_calibrated.json`) dengan kalibrasi skor `4–3–2–1` berbasis *Rubrik Gradasi TKP* (`docs/SCHEMA_AND_RUBRIC.md` §3.4) + `09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`, ditandai `rule_confidence: "HEURISTIK_PEMATERI"`, dan wajib lolos *Blind-Solver* + *Gradation Audit* 100%. *(Jika suatu saat user ingin mode konservatif 40 soal saja, cukup tidak menyertakan 2 file `*_calibrated.json`.)*
5. **Celah Psikometris & Teknis Wajib Dibereskan dalam Pipeline:**
   - **Distribusi Poin 5 mentah timpang:** 57 soal (`A:7 [12,3%], B:15 [26,3%], C:10, D:14, E:11`); 40 soal penuh (`A:3 [7,5%], B:12 [30,0%]`) → wajib *re-shuffle* deterministik opsi A–E di `TB-02`.
   - **Length-bias mentah tinggi:** opsi Poin 5 terpanjang mencapai **35,1% (20/57)** dan **40,0% (16/40)** (melampaui batas keras `30%`), plus **6 soal** punya rasio panjang opsi `> 2,2x` → wajib diseimbangkan panjang redaksinya saat kurasi (`TB-03`–`TB-05`) tanpa mengubah substansi dilema.
   - **Inkonsistensi teks sumber `TKP-SB-004`:** stem menyebut `"pemotong rumput"`, sedangkan opsi A–E menyebut `"tangga"` → wajib diseragamkan di `TB-03` dan dicatat di laporan QA.
   - **Perbaikan Klasifikasi Sumber 3 Kanal (`v2.0` → `v2.1`):** Saat ini `_item_source()` di `src/quiz_engine.py` dan `getItemSource()` / `getSourceBadgeLabel()` di `web/js/engine.js` & `web/js/app.js` hanya mengenal `dhedi` vs `berasn` (dan melabeli seluruh TKP sebagai `"Fandi AP"`!). Pada `TB-08` & `TB-09`, sistem sumber diperluas bersih menjadi **3 kanal nyata**: `berasn` (TWK + TKP), `fandiap` (TKP), dan `dhedi` (TWK).

---

## 2. Alokasi Eksak 57 Soal TKP `berASN`

| File Sumber (`bank_soal_dan_materi_tkp_berasn/`) | Aspek Kanonik | Total | Gradasi Penuh | `Parsial Audio` (Kalibrasi) | File Batch Target (`bank_soal/`) | Rentang ID Baru | Tiket |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: |
| `02_PELAYANAN_PUBLIK.md` | `TKP-PP` | 3 | 3 | 0 | `tkp_ba_01_pelayanan_publik.json` | `TKP-PP-101`–`103` | `TB-03` |
| `03_JEJARING_KERJA.md` | `TKP-JK` | 1 | 1 | 0 | `tkp_ba_02_jejaring_kerja.json` | `TKP-JK-101` | `TB-03` |
| `04_SOSIAL_BUDAYA.md` | `TKP-SB` | 14 | 14 | 0 | `tkp_ba_03_sosial_budaya.json` | `TKP-SB-101`–`114` | `TB-03` |
| `05_TIK_TEKNOLOGI_INFORMASI.md` (Penuh) | `TKP-TIK` | 1 | 1 | 0 | `tkp_ba_04a_tik_full.json` | `TKP-TIK-101` | `TB-04` |
| `06_PROFESIONALISME.md` (Penuh) | `TKP-PRO` | 9 | 9 | 0 | `tkp_ba_05a_profesionalisme_full.json` | `TKP-PRO-101`–`109` | `TB-04` |
| `07_ANTI_RADIKALISME.md` | `TKP-AR` | 12 | 12 | 0 | `tkp_ba_06_anti_radikalisme.json` | `TKP-AR-101`–`112` | `TB-04` |
| `05_TIK_TEKNOLOGI_INFORMASI.md` (Parsial) | `TKP-TIK` | 9 | 0 | 9 | `tkp_ba_04b_tik_calibrated.json` | `TKP-TIK-102`–`110` | `TB-05` |
| `06_PROFESIONALISME.md` (Parsial) | `TKP-PRO` | 8 | 0 | 8 | `tkp_ba_05b_profesionalisme_calibrated.json` | `TKP-PRO-110`–`117` | `TB-05` |
| **Total Paket TKP `berASN`** | **6 Aspek** | **57** | **40** | **17** | **8 file batch `tkp_ba_*`** | — | — |
| **Total Bank Soal Gabungan (`v2.1`)** | **TWK + TKP** | **616** | — | — | `bank_twk_v1.json` (484) + `bank_tkp_v1.json` (132) | — | — |

---

## 3. Papan Status & Dependency Graph

```text
Fase 0 (Fondasi)       : TB-01 (Skema & Validator TKP) ──▶ TB-02 (Importer & Rebalancer TKP)
                                                                   │
Fase 1 (Kurasi &       :                                           ├──▶ TB-03 (PP 3 + JK 1 + SB 14 = 18 penuh) ───────┐
 Pembahasan 3 Batch    :                                           ├──▶ TB-04 (AR 12 + PRO 9 + TIK 1 = 22 penuh) ──────┼──▶ TB-06 (Blind-Solver & Gradation Audit)
 — Bisa Paralel)       :                                           └──▶ TB-05 (TIK 9 + PRO 8 = 17 kalibrasi parsial) ──┘            │
                                                                                                                                    ▼
                                                                                                                          TB-07 (Freeze Bank v2.1 — 616 soal)
                                                                                                                                    │
Fase 3 (Skill & Web    :                                                                                                            ├──▶ TB-08 (CLI 3-Sumber & Skill Sync) ─┐
 — Bisa Paralel)       :                                                                                                            └──▶ TB-09 (Web 3-Sumber & PWA v2.2) ───┼──▶ TB-10 (E2E, Parity, & Vault)
```

| ID | Fase | Judul Tiket | Prioritas | Ukuran | Depends On | Status |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: |
| `TB-01` | 0 | Pembaruan Skema TKP & Validator Multi-Sumber (`question_tkp.schema.json`, `validate_bank.py`) | P0 | S | — | `[x] DONE` |
| `TB-02` | 0 | Skrip Importer TKP `berASN` → Draft JSON & Penyeimbang Kunci Poin 5 (`import_berasn_tkp.py`) | P0 | M | `TB-01` | `[x] DONE` |
| `TB-03` | 1 | Kurasi & Pembahasan Batch 1 (Penuh): Pelayanan Publik (`3`), Jejaring Kerja (`1`), Sosial Budaya (`14`) | P0 | M | `TB-02` | `[x] DONE` |
| `TB-04` | 1 | Kurasi & Pembahasan Batch 2 (Penuh): Anti-Radikalisme (`12`), Profesionalisme (`9`), TIK (`1`) | P0 | M | `TB-02` | `[x] DONE` |
| `TB-05` | 1 | Kurasi & Kalibrasi Gradasi `4–3–2–1` Batch 3 (`Parsial Audio`): TIK (`9`) & Profesionalisme (`8`) | P0 | M | `TB-02` | `[x] DONE` |
| `TB-06` | 2 | Audit *Blind-Solver* & Audit Gradasi `5–4–3–2–1` Seluruh `57` Soal Baru | P0 | M | `TB-03`..`TB-05` | `[x] DONE` |
| `TB-07` | 2 | Pembaruan `build_release_bank.py` Multi-Batch TKP & Pembekuan Bank Soal `v2.1` (`616` soal) | P0 | S | `TB-06` | `[x] DONE` |
| `TB-08` | 3 | Integrasi Multi-Korpus TKP, Klasifikasi 3 Sumber (`quiz_engine.py`), & Sinkronisasi Skill | P0 | M | `TB-07` | `[x] DONE` |
| `TB-09` | 3 | Integrasi Web Simulasi (`web/`, Filter & Badge 3 Sumber, `build_web_assets.py`, PWA `v2.2`) | P0 | M | `TB-07` | `[x] DONE` |
| `TB-10` | 4 | Uji Regresi Penuh, *Golden Parity* JS↔Python, E2E Playwright, & Dokumentasi/Vault | P0 | M | `TB-08`, `TB-09` | `[x] DONE` |

> **Catatan paralelisme delegasi:**
> - Setelah `TB-02` selesai, **`TB-03`, `TB-04`, dan `TB-05`** menulis ke file output yang saling terpisah (0 konflik file) sehingga bisa didelegasikan paralel ke 3 agent sekaligus.
> - Setelah `TB-07` selesai, **`TB-08`** (CLI/Skill) dan **`TB-09`** (Web) dapat berjalan paralel.

---

## 4. Detail Tiket

### Fase 0 — Fondasi Skema, Validator, & Importer

#### `TB-01` — Pembaruan Skema TKP & Validator Multi-Sumber
- **Priority:** P0 · **Size:** S · **Depends on:** — · **Status:** `[x] DONE`
- **Deliverables:**
  - `schema/question_tkp.schema.json`
  - `src/validate_bank.py`
  - `tests/test_validate_bank.py`
  - `docs/SCHEMA_AND_RUBRIC.md`
- **Scope:**
  - Perluas regex sitasi TKP pada `schema/question_tkp.schema.json` dan `TKP_CITATION_RE` di `src/validate_bank.py` agar menerima dua format kanonik:
    1. Format `Fandi AP`: `^\[V\d{3} \| \d{4} \| \d{2}:\d{2}\]$`
    2. Format `berASN` TKP: `^\[PART #[A-Za-z0-9-]+ \| \d{2}:\d{2}[–-]\d{2}:\d{2}\]$` (contoh: `"[PART #9 | 04:53–07:10]"`, `"[PART #2021-CV | 17:30–21:03]"`, `"[PART #2021-AR1 | 01:24–03:35]"`).
  - Pastikan `extract_md_citations()` pada `src/validate_bank.py` menangkap sitasi ber-backtick pada baris `- **Sumber:** \`[PART #...]\`` maupun sitasi inline di `bank_soal_dan_materi_tkp_berasn/*.md`.
  - Tambahkan deteksi placeholder TKP pada `validate_bank.py` (tolak sebagai ERROR bila muncul `"Tidak terverifikasi"`, `"Pemateri tidak menyebutkan skor"`, atau `score_tags` kosong/placeholder).
  - Catat aturan file batch `tkp_ba_*`, blok ID TKP `101+`, prefix `BA-`, dan sitasi multi-sumber TKP di `docs/SCHEMA_AND_RUBRIC.md`.
- **Acceptance Criteria:**
  - [x] `pytest -q tests/test_validate_bank.py` lulus 100%, mencakup test sitasi TKP `berASN` valid/invalid dan penolakan placeholder TKP.
  - [x] Validasi ulang seluruh 559 soal `v2.0` (`validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict`) tetap `0 error / 0 warning`.

#### `TB-02` — Skrip Importer TKP `berASN` → Draft JSON & Penyeimbang Kunci Poin 5
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-01` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/import_berasn_tkp.py` (Python 3.12 stdlib-only)
  - `tests/test_import_berasn_tkp.py`
  - 8 file draft `data/berasn_tkp_draft_*.json` (sesuai tabel alokasi Bagian 2, total 57 soal)
  - `data/berasn_tkp_import_report.json` (ringkasan metrik, 17 soal `Parsial Audio`, 6 soal rasio panjang `> 2,2x`, flag `TKP-SB-004`, dan cek overlap stem terhadap `v1.0`)
- **Scope:**
  - Parse tepat 57 kartu berpola `^### \[(TKP-[A-Z]+-\d+)\]` dari `bank_soal_dan_materi_tkp_berasn/02_..07_*.md`; abaikan bagian PR latihan mandiri tanpa opsi di `04_SOSIAL_BUDAYA.md`.
  - Untuk 40 kartu Gradasi Penuh: ekstrak teks 5 opsi dan permutasi skor `{1..5}` dari tabel `| Skor | Opsi | Ringkasan / Teks Opsi | Alasan Pembobotan |`.
  - Untuk 17 kartu `Parsial Audio`: ekstrak teks 5 opsi dari daftar `- **A.**`..`- **E.**`, ekstrak huruf Poin 5 dari tabel, serta simpan `Catatan Opsi Lain` pada field sementara `_raw_other_options_note` di draft JSON untuk bahan kalibrasi `TB-05`.
  - Tetapkan ID blok `101+` sesuai tabel Bagian 2 (`TKP-TIK-101` untuk yang penuh, `TKP-TIK-102..110` untuk parsial; `TKP-PRO-101..109` untuk yang penuh, `TKP-PRO-110..117` untuk parsial) dan `seed_id: "BA-<ID_LAMA>"`.
  - Lakukan **permutasi deterministik posisi opsi A–E** (menggeser teks opsi dan skornya secara sinkron) sehingga distribusi huruf Poin 5 pada total 57 soal maupun pada subset 40 soal penuh berada dalam rentang **`18%–22%` per huruf** (mengatasi bias mentah `A:3 / B:12`).
- **Acceptance Criteria:**
  - [x] `python3 src/import_berasn_tkp.py` berjalan deterministik (stdlib-only, exit code 0) menghasilkan tepat **57 soal draft** (`40` penuh + `17` parsial).
  - [x] Distribusi huruf Poin 5 pada total 57 soal dan pada subset 40 soal penuh keduanya berada di rentang `16%–24%`.
  - [x] `pytest -q tests/test_import_berasn_tkp.py` lulus 100%.

---

### Fase 1 — Kurasi, Kalibrasi Gradasi, & Pembahasan Gaya `botSKD` (Paralel 3 Batch)

> **Wajib untuk `TB-03`, `TB-04`, dan `TB-05`:** Gunakan **Master Prompt Penyesuaian Pembahasan TKP** pada **Bagian 5.1**. Pastikan tidak ada field sementara (`_*`), setiap soal memiliki permutasi skor tepat `{1,2,3,4,5}`, `score_tags` `snake_case` informatif (bukan generic), `point_5_vs_4_diff` non-null `>= 20` karakter, panjang kalimat `<= 25` kata, 0 token terlarang, rasio panjang opsi `<= 2,2x`, dan *length-bias* Poin 5 agregat `<= 30%`.

#### `TB-03` — Batch 1 (Gradasi Penuh): Pelayanan Publik (`3`), Jejaring Kerja (`1`), & Sosial Budaya (`14`)
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_ba_01_pelayanan_publik.json` (`TKP-PP-101`–`103`, 3 soal)
  - `bank_soal/tkp_ba_02_jejaring_kerja.json` (`TKP-JK-101`, 1 soal)
  - `bank_soal/tkp_ba_03_sosial_budaya.json` (`TKP-SB-101`–`114`, 14 soal)
- **Scope:**
  - Pertahankan 100% pemetaan skor `5–4–3–2–1` dari video (termasuk `TKP-SB-003` yang mengikuti frame `C5, B4, D3, E2, A1` sebelum permutasi `TB-02`, dan `TKP-PP-003` *Employer Branding*).
  - **Perbaikan wajib `TKP-SB-004` (`TKP-SB-104`):** seragamkan inkonsistensi teks sumber (`"pemotong rumput"` di stem vs `"tangga"` di opsi) menjadi satu benda yang konsisten (`"pemotong rumput"`) tanpa mengubah substansi dilema maupun gradasi skor.
  - Seimbangkan panjang teks opsi yang terlalu timpang (`> 2,2x`) atau terlalu panjang pada Poin 5 agar bebas *length-bias*.
  - Tulis ulang `rationale.*` dan lengkapi metadata (`discriminator_axis`, `decision_tree_node`, `trap_tags`, `score_tags`, `primary_ref` merujuk UU ASN No. 20 Tahun 2023 & BerAKHLAK) sesuai gaya `botSKD`.
- **Acceptance Criteria:**
  - [x] Tepat **18 soal** valid.
  - [x] `python3 src/validate_bank.py bank_soal/tkp_01_pelayanan_publik.json bank_soal/tkp_02_jejaring_kerja.json bank_soal/tkp_03_sosial_budaya.json bank_soal/tkp_ba_01_pelayanan_publik.json bank_soal/tkp_ba_02_jejaring_kerja.json bank_soal/tkp_ba_03_sosial_budaya.json --strict --report` → **0 error / 0 warning**.

#### `TB-04` — Batch 2 (Gradasi Penuh): Anti-Radikalisme (`12`), Profesionalisme (`9`), & TIK (`1`)
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_ba_04a_tik_full.json` (`TKP-TIK-101`, 1 soal)
  - `bank_soal/tkp_ba_05a_profesionalisme_full.json` (`TKP-PRO-101`–`109`, 9 soal)
  - `bank_soal/tkp_ba_06_anti_radikalisme.json` (`TKP-AR-101`–`112`, 12 soal)
- **Scope:**
  - Pertahankan 100% pemetaan skor `5–4–3–2–1` terverifikasi layar/audio.
  - Petakan `discriminator_axis` & `decision_tree_node` ke `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md` (Klaster 4 TIK, Klaster 5 Profesionalisme, Klaster 6 Anti-Radikalisme) + nilai BerAKHLAK dari `bank_soal_dan_materi_tkp_berasn/01_PANDUAN_CORE_VALUES_DAN_STRATEGI_TKP.md`.
  - Seimbangkan panjang opsi (`<= 2,2x` dan *length-bias* Poin 5 `<= 30%`) dan tulis ulang seluruh pembahasan sesuai Bagian 5.1.
- **Acceptance Criteria:**
  - [x] Tepat **22 soal** valid.
  - [x] `python3 src/validate_bank.py bank_soal/tkp_04_tik.json bank_soal/tkp_05_profesionalisme.json bank_soal/tkp_06_anti_radikalisme.json bank_soal/tkp_ba_04a_tik_full.json bank_soal/tkp_ba_05a_profesionalisme_full.json bank_soal/tkp_ba_06_anti_radikalisme.json --strict --report` → **0 error / 0 warning**.

#### `TB-05` — Batch 3 (`Parsial Audio` Kalibrasi): TIK (`9`) & Profesionalisme (`8`)
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-02` · **Status:** `[x] DONE`
- **Deliverables:**
  - `bank_soal/tkp_ba_04b_tik_calibrated.json` (`TKP-TIK-102`–`110`, 9 soal)
  - `bank_soal/tkp_ba_05b_profesionalisme_calibrated.json` (`TKP-PRO-110`–`117`, 8 soal)
- **Scope:**
  - **Kunci Poin 5 adalah harga mati** — wajib persis mengikuti opsi Poin 5 terverifikasi dari video (`PART #2023`, `PART #2021-TIK`, `PART #2021-PRO`).
  - Kalibrasi urutan skor **4, 3, 2, dan 1** untuk 4 opsi lainnya dengan menggabungkan:
    1. `Catatan Opsi Lain` eksplisit pemateri di file Markdown sumber,
    2. *Rubrik Gradasi TKP 5–4–3–2–1* pada `docs/SCHEMA_AND_RUBRIC.md` §3.4 (Poin 4 = positif kurang 1 unsur; Poin 3 = netral/pasif/kaku; Poin 2 = defensif/mengelak/bersyarat; Poin 1 = nilai mati/menolak perubahan/melanggar integritas),
    3. Pohon keputusan Klaster 4 & 5 pada `09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`.
  - Set `rule_confidence: "HEURISTIK_PEMATERI"` pada seluruh 17 soal ini agar transparan bahwa gradasi `4–1` merupakan hasil kalibrasi rubrik.
  - Lengkapi `rationale.*` (termasuk `point_5_vs_4_diff` yang tajam), `score_tags`, dan kontrol *length-bias* (`<= 30%`, rasio `<= 2,2x`).
- **Acceptance Criteria:**
  - [x] Tepat **17 soal** valid; seluruh 17 kunci Poin 5 cocok 100% dengan tabel log `00_INDEX_DAN_LOG_EKSTRAKSI.md` (setelah memperhitungkan permutasi huruf `TB-02`).
  - [x] `python3 src/validate_bank.py bank_soal/tkp_ba_04b_tik_calibrated.json bank_soal/tkp_ba_05b_profesionalisme_calibrated.json --strict --report` → **0 error / 0 warning**.

---

### Fase 2 — QA *Blind-Solver* + Audit Gradasi & Freeze Bank Soal `v2.1`

#### `TB-06` — Audit *Blind-Solver* & Audit Gradasi `5–4–3–2–1` (`57` soal baru)
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-03`–`TB-05` · **Status:** `[x] DONE`
- **Deliverables:**
  - `data/qa_blind_solver_tkp_berasn_report.md`
  - Revisi langsung pada `bank_soal/tkp_ba_*.json` jika ditemukan ambiguitas
- **Scope:**
  - Jalankan *Blind-Solver* independen (hanya menerima `id`, `subskill`, `stem`, dan `options` A–E tanpa skor/pembahasan) pada seluruh 57 soal baru untuk memprediksi minimal **Poin 5, Poin 4, dan Poin 1**.
  - Audit ketat 100% terhadap:
    1. Seluruh **17 soal kalibrasi `Parsial Audio`** (`TB-05`) — pastikan urutan `4 > 3 > 2 > 1` masuk akal secara psikometris dan tidak ada *tie* ambigu antara Poin 5 vs Poin 4.
    2. `TKP-SB-103` (hasil verifikasi frame `TKP-SB-003`), `TKP-SB-104` (perbaikan `pemotong rumput` dari `TKP-SB-004`), dan `TKP-PP-103` (*Employer Branding*).
    3. Setiap soal yang mengalami *mismatch* Poin 5 atau inversi Poin 4 vs Poin 1–2 pada *Blind-Solver*.
  - Periksa agregat seluruh 132 soal TKP (`tkp_01..06_*.json` + `tkp_ba_*.json`): distribusi Poin 5 `16%–24%` dan *length-bias* `<= 30%`.
- **Acceptance Criteria:**
  - [x] Laporan `data/qa_blind_solver_tkp_berasn_report.md` mencatat hasil 57/57 soal, resolusi semua temuan, dan status akhir `0` mismatch tak terselesaikan.
  - [x] `python3 src/validate_bank.py bank_soal/tkp_0*.json bank_soal/tkp_ba_*.json --strict --report` → **0 error / 0 warning**.

#### `TB-07` — Pembaruan `build_release_bank.py` Multi-Batch TKP & Pembekuan Bank Soal `v2.1`
- **Priority:** P0 · **Size:** S · **Depends on:** `TB-06` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_release_bank.py`
  - `bank_soal/bank_tkp_v1.json` (terkompilasi **132** soal TKP: 75 `Fandi AP` v1.0 di depan + 57 `berASN` v2.1)
  - `bank_soal/manifest_v1.json` (`version: "2.1"`, SHA-256 baru `bank_tkp_v1.json`, `total_items: 616`, `domain_counts: {TWK: 484, TKP: 132}`, `source_counts` lengkap 4 paket)
  - `data/spot_check_sample_tkp_v21.md` (12–15 sampel menantang dari 57 soal baru, memprioritaskan soal kalibrasi `Parsial Audio` + `TKP-SB-104`)
- **Scope:**
  - Perbarui `_load_batch_files()` di `src/build_release_bank.py` agar membaca `tkp_0[1-6]_*.json` (wajib 75 item) + opsional `tkp_ba_*.json` secara terurut deterministik.
  - Perbarui struktur `source_counts` di `manifest_v1.json`:
    ```json
    "source_counts": {
      "berasn_v1": 75,
      "dhedi_ghazali_v2": 409,
      "fandiap_v1": 75,
      "berasn_tkp_v21": 57
    }
    ```
  - Pastikan SHA-256 `bank_twk_v1.json` (`7b4b5bcb...`) dan 75 soal pertama `bank_tkp_v1.json` tidak berubah 1 byte pun.
- **Acceptance Criteria:**
  - [x] `python3 src/build_release_bank.py` sukses (exit code 0) dan `validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict --report` lulus **0 error / 0 warning** (`616` soal).
  - [x] SHA-256 `bank_twk_v1.json` tetap identik dengan `v2.0`.

---

### Fase 3 — Integrasi Engine CLI, Skill `skd-twk-tkp-drill`, & Web Simulasi

#### `TB-08` — Integrasi Multi-Korpus TKP, Klasifikasi 3 Sumber (`quiz_engine.py`), & Sinkronisasi Skill
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-07` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/quiz_engine.py` + `tests/test_quiz_engine.py`
  - Sinkronisasi ke `~/.gemini/config/skills/skd-twk-tkp-drill/` (`scripts/quiz_engine.py`, `data/bank_tkp_v1.json`, `data/manifest_v1.json`, `data/bank_soal_dan_materi_tkp_berasn/`, `SKILL.md`, `README.md`)
- **Scope:**
  - Perbarui `CORPUS_FOLDERS` di `src/quiz_engine.py`:
    ```python
    CORPUS_FOLDERS: dict[str, tuple[str, ...]] = {
        "twk": ("twk_skd_cpns_berasn", "bank_soal_twk_dhedi_ghazali"),
        "tkp": ("tkp_skd_cpns_fandiap", "bank_soal_dan_materi_tkp_berasn"),
    }
    ```
  - Perbaiki `_item_source(item)` & pilihan `--source` pada `start`/`next` menjadi **`all | berasn | fandiap | dhedi`**:
    - `seed_id` berawalan `DG-` atau `source_files` di `bank_soal_twk_dhedi_ghazali/` → `"dhedi"`
    - `seed_id` berawalan `BA-` atau `source_files` di `bank_soal_dan_materi_tkp_berasn/` atau `twk_skd_cpns_berasn/` → `"berasn"`
    - `source_files` di `tkp_skd_cpns_fandiap/` (atau fallback TKP v1) → `"fandiap"`
  - Verifikasi kompatibilitas SQLite state lama (`~/.local/state/skd-twk-tkp-drill/state.sqlite`) tanpa reset dan verifikasi `search --domain tkp "BerAKHLAK"` / `"Employer Branding"` menemukan kutipan dari `bank_soal_dan_materi_tkp_berasn/`.
  - Sinkronkan paket skill ke `~/.gemini/config/skills/skd-twk-tkp-drill/` (SHA-256 100% identik) dan perbarui angka jumlah soal di `SKILL.md` & `README.md` (`559` → `616` soal: `484` TWK + `132` TKP).
- **Acceptance Criteria:**
  - [x] `quiz_engine.py start --mode tkp --source berasn` mengembalikan `eligible_count: 57`; `--mode tkp --source fandiap` mengembalikan `eligible_count: 75`; `--mode mix --source berasn` menggabungkan 75 TWK + 57 TKP (`132` soal).
  - [x] `pytest -q tests/test_quiz_engine.py` lulus 100% dan checksum artefak repo vs direktori skill cocok 100%.

#### `TB-09` — Integrasi Web Simulasi (`web/`, Filter & Badge 3 Sumber, & PWA `v2.2`)
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-07` · **Status:** `[x] DONE`
- **Deliverables:**
  - `src/build_web_assets.py` + `tests/test_build_web_assets.py`
  - `web/js/engine.js` (`VALID_SOURCES` & `getItemSource` parity 100% dengan `quiz_engine.py`)
  - `web/index.html`, `web/js/app.js`, `web/manifest.webmanifest`, `web/sw.js` (`botskd-v2.2`)
- **Scope:**
  - Perbarui `VALID_SOURCES = Object.freeze(["all", "berasn", "fandiap", "dhedi"])` dan `getItemSource(item)` di `web/js/engine.js` identik dengan aturan `TB-08`.
  - Perbaiki `SOURCE_SHORT_LABELS` dan `getSourceBadgeLabel(item)` di `web/js/app.js`:
    - `dhedi` → `"Dhedi R Ghazali"`
    - `berasn` → `"berASN"` (berlaku untuk TWK `berASN` maupun TKP `berASN` — memperbaiki bug label `"Fandi AP"` pada TKP baru!)
    - `fandiap` → `"Fandi AP"`
  - Perbarui dropdown `#source-filter` di `web/index.html` & sinkronisasi dinamis `syncStartFormControls()` di `web/js/app.js` (nonaktifkan/sembunyikan sumber yang `0` soal untuk mode aktif — mis. saat mode `Khusus TKP`, opsi `Dhedi R Ghazali` dinonaktifkan dengan keterangan `(0 soal)`, sementara `berASN` dan `Fandi AP` aktif!).
  - Jalankan `python3 src/build_web_assets.py` (`web_meta.json`: `version: "2.1"`, `total_items: 616`, `domain_counts: {TWK: 484, TKP: 132}`) dan bump cache shell di `web/sw.js` ke `botskd-v2.2`.
  - Perbarui `<meta name="description">` di `web/index.html` dan `web/manifest.webmanifest` (`559` → `616` soal).
- **Acceptance Criteria:**
  - [x] `python3 src/build_web_assets.py --check` keluar dengan exit code `0`.
  - [x] Badge pembahasan pada `TKP-SB-101` tampil `"berASN"`, pada `TKP-SB-001` tampil `"Fandi AP"`, dan pada `TWK-NAS-101` tampil `"Dhedi R Ghazali"`.
  - [x] Beranda mobile `375×812` tetap zero-scroll (6 kartu mode + tombol `Mulai latihan` *above the fold*).

---

### Fase 4 — Verifikasi Penuh, Dokumentasi, & Persiapan Rilis

#### `TB-10` — Uji Regresi Penuh, *Golden Parity*, E2E Playwright, & Vault Logging
- **Priority:** P0 · **Size:** M · **Depends on:** `TB-08`, `TB-09` · **Status:** `[x] DONE`
- **Deliverables:**
  - `tests/test_web_engine.mjs` (tambah parity test untuk `--source fandiap` & `--source berasn` lintas TWK+TKP serta soal `TKP-*-101+`)
  - `data/v21_tkp_integration_e2e_report.md`
  - `README.md` (`616` soal + folder `bank_soal_dan_materi_tkp_berasn/`)
  - `~/vault/01-Projects/botSKD/{index,decisions,session-log,changelog}.md`
- **Scope:**
  - Jalankan seluruh gerbang QA:
    1. `python3 src/validate_bank.py bank_soal/bank_twk_v1.json bank_soal/bank_tkp_v1.json --strict --report`
    2. `pytest -q`
    3. `python3 src/build_web_assets.py --check`
    4. `node --test tests/test_web_engine.mjs` (*golden parity* 0 selisih)
  - Jalankan E2E Playwright Chromium (`1280×800` & `375×812`, Light & Dark): uji mode `Khusus TKP` dengan filter `berASN` & `Fandi AP`, pastikan urutan tombol opsi selalu `A–E` (tidak membocorkan Poin 5 di atas), cek blok `Pembeda Poin 5 vs 4` tampil rapi tanpa `snake_case` mentah di UI, cek migrasi `localStorage` dari state `v2.0`, cek offline PWA, `0` console error, `0` horizontal scroll.
  - Perbarui status tiket `TB-01`–`TB-10` di dokumen ini, `README.md`, dan vault. **Jangan `git commit`, `git push`, atau `wrangler pages deploy`** sebelum persetujuan eksplisit user.
- **Acceptance Criteria:**
  - [x] Seluruh test & validasi lulus 100% tanpa regresi.
  - [x] Laporan `data/v21_tkp_integration_e2e_report.md` dan log vault terbarui lengkap.

---

## 5. Prompt Delegasi Siap Pakai

### 5.1 Master Prompt Penyesuaian Pembahasan & Gradasi TKP (Wajib untuk `TB-03`–`TB-05`)

Salin seluruh blok berikut ke instruksi agent yang mengerjakan kurasi & penulisan ulang soal TKP:

````markdown
## KONTEKS & TUGAS PENYESUAIAN PEMBAHASAN TKP (`botSKD` v2.1)

Kamu bertugas mengonversi dan menyunting draft soal TKP hasil ekstraksi playlist `berASN` menjadi objek JSON kanonik `botSKD` yang **100% selaras** dengan gaya pembahasan `bank_soal/tkp_01..06_*.json` (`v1.0`), `docs/SCHEMA_AND_RUBRIC.md`, dan `references/format-pembahasan.md`.

### A. Aturan Keras Gaya Pembahasan TKP (`bahasa-indonesia-plain` + Rubrik `botSKD`)

1. **Dilarang keras menyisakan teks placeholder atau bahasa ringkasan mentah.**
   - Hapus total teks seperti `"Tidak terverifikasi"`, `"Pemateri tidak menyebutkan skor..."`, frasa telegrafis tanpa subjek/predikat (`"Menolak karena pekerjaan; tidak mencari jalan tengah."`), atau gaya lisan video.
   - Setiap dari kelima opsi (`option_analysis.A` sampai `E`) **WAJIB** berupa 1–2 kalimat utuh yang operasional dan spesifik.
2. **Kalimat Aktif S–P–O & Satu Ide per Kalimat:**
   - Gunakan subjek langsung (`"Anda..."` atau `"Opsi ini meraih poin X karena Anda..."`) dengan kata kerja aktif.
   - Pecah kalimat panjang menjadi dua kalimat pendek.
3. **Batas Keras Panjang Kalimat (`<= 25` kata/kalimat):**
   - Setiap kalimat pada `rationale.key_reason`, `rationale.option_analysis[A..E]`, `rationale.mnemonic`, dan `rationale.point_5_vs_4_diff` **tidak boleh melebihi 25 kata** (target ideal **12–20 kata/kalimat**).
4. **Anti *List-Echo*:**
   - Jangan menggugurkan opsi hanya dengan menulis *"Opsi ini tidak sesuai kisi-kisi"*. Jelaskan perilaku nyata pada opsi tersebut serta dampak langsungnya bagi layanan, rekan kerja, atau warga.
5. **Daftar Token & Singkatan Terlarang di seluruh `rationale.*` (WAJIB 0 kemunculan):**
   - `vs` (ganti: `dibandingkan` atau `melawan` — **perhatian:** bahkan di dalam teks `point_5_vs_4_diff`, jangan tulis kata `vs`!)
   - `info` (ganti: `informasi`)
   - `terkait` (ganti: `tentang`, `mengenai`, atau `soal`)
   - `mis.` (ganti: `misalnya`)
   - `yang mana`, `yaitu adalah`, `yg`, `dgn`, `utk`, `dll`, `dsb`
6. **Struktur Exact Field `rationale` Khusus TKP:**
   - `key_reason`: 1–2 kalimat aktif S–P–O yang menjelaskan prinsip perilaku optimal pada dilema soal (selaras BerAKHLAK & UU ASN No. 20 Tahun 2023).
   - `option_analysis.A..E`: masing-masing diawali format kanonik `"Opsi ini meraih poin <1–5> karena..."`, diikuti 1 kalimat penjelasan dampak/kekurangannya. Skor di teks **wajib cocok 100%** dengan `scoring.scores[huruf]`.
   - `point_5_vs_4_diff`: **WAJIB non-null (`>= 20` karakter)**, 1–2 kalimat aktif S–P–O yang menunjuk **tepat 1 unsur penentu** mengapa opsi Poin 5 mengungguli opsi Poin 4 (rujuk simpul Klaster/Sumbu dari `09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`, tanpa kata `vs`).
   - `mnemonic`: tepat 1 kalimat jembatan keledai padat (`<= 25` kata, tanpa token terlarang).

### B. Aturan Khusus Skor, `score_tags`, Panjang Opsi, & Metadata TKP

1. **Permutasi Skor & `score_tags`:**
   - `scoring.scores` wajib berisi permutasi tepat `{1, 2, 3, 4, 5}` pada kunci `A..E`.
   - `scoring.score_tags` wajib berisi label `snake_case` ringkas 2–5 kata yang memotret perilaku opsi (contoh: `"musyawarah_seluruh_warga"`, `"tanya_tokoh_parsial"`, `"ikut_tokoh_tanpa_warga"`, `"sepihak_tanpa_diskusi"`, `"nilai_mati_tolak_beragam"`).
2. **Aturan Khusus 17 Soal `Parsial Audio` (`TB-05`):**
   - Kunci **Poin 5 HARAM diubah** dari hasil verifikasi video.
   - Gradasi **4, 3, 2, 1** ditetapkan ketat mengikuti *Rubrik Gradasi TKP* (`docs/SCHEMA_AND_RUBRIC.md` §3.4) + `Catatan Opsi Lain` pemateri:
     - **Poin 4:** positif/ramah tetapi kehilangan 1 unsur kunci (mis. tanpa inisiatif TIK, tanpa verifikasi, atau hanya untuk diri sendiri).
     - **Poin 3:** netral/pasif/kaku (*robot SOP* atau menyerahkan ke pihak lain secara sopan).
     - **Poin 2:** defensif, menunda bersyarat, atau menolak halus.
     - **Poin 1:** *nilai mati* (melanggar integritas/aturan, memalsukan data, diskriminatif, atau lari dari tanggung jawab).
   - Wajib set `rule_confidence: "HEURISTIK_PEMATERI"`.
3. **Kontrol Anti Length-Bias & Rasio Panjang Opsi:**
   - Rasio panjang opsi terpanjang dibagi terpendek pada satu soal wajib `<= 2,2x` (target `1,0x–1,7x`).
   - Secara agregat dalam batch/domain, opsi Poin 5 yang menjadi opsi terpanjang **tidak boleh melebihi 30%**.
   - Seimbangkan redaksi opsi yang terlalu pendek (mis. 4–6 kata) agar setara secara struktur tanpa mengubah makna atau gradasi skor.
4. **Metadata Pedagogi & Kebersihan Skema:**
   - `discriminator_axis` & `decision_tree_node`: petakan ke 5 Sumbu & 6 Klaster di `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`.
   - `trap_tags`: minimal 1 tag `snake_case` akurat (mis. `parsial_tanpa_musyawarah`, `simpati_kosong`, `robot_sop`, `bak_pahlawan`, `tanpa_solusi_teknologi`, `nilai_mati_diskriminasi`).
   - `grounding.source_files` & `grounding.citations`: pertahankan file `bank_soal_dan_materi_tkp_berasn/...` dan sitasi verbatim `[PART #... | MM:SS–MM:SS]`.
   - `grounding.primary_ref`: rujuk kerangka aktif `"UU ASN No. 20 Tahun 2023; BerAKHLAK (<Nilai Utama>)"`.
   - Buang semua field sementara (`_*`) sebelum menyimpan file final; wajib tepat **18 properti tingkat atas** (`additionalProperties: false`).

### C. Contoh Transformasi Nyata (*Before → After* Gold-Standard TKP)

**BEFORE (Kartu Markdown `TKP-SB-001` di `04_SOSIAL_BUDAYA.md`):**
- Skor tabel mentah: `B=5, E=4, A=3, C=2, D=1`
- Alasan mentah (telegrafis, tanpa subjek aktif, tanpa `point_5_vs_4_diff` & `score_tags`):
  - `B (5)`: `"Musyawarah dengan warga sehingga keputusan disepakati bersama; tanggap dan harmonis."`
  - `D (1)`: `"Menolak karena perbedaan agama; tidak menghargai keberagaman."`

**AFTER (Objek JSON Final `TKP-SB-101` — 100% Lolos `validate_bank.py --strict`):**
```json
{
  "id": "TKP-SB-101",
  "domain": "TKP",
  "subskill": "TKP-SB",
  "topic_tag": "Musyawarah Kegiatan Keagamaan di Lingkungan Majemuk",
  "item_type": "cat_5opt",
  "pair_id": null,
  "pair_variable": null,
  "difficulty": "medium",
  "stem": "Di lingkungan tempat tinggal Anda muncul usulan mengadakan acara pengajian bagi bapak-bapak untuk mengakrabkan warga sekaligus mempererat silaturahmi. Sebagai ketua RT di lingkungan yang beragam, tindakan manakah yang paling tepat Anda lakukan?",
  "options": {
    "A": "Langsung menyetujui usulan kegiatan tersebut karena disampaikan oleh tokoh penting yang sangat dihormati di lingkungan RT.",
    "B": "Mengajak seluruh warga berdiskusi melalui forum musyawarah RT agar rencana kegiatan dapat disepakati bersama secara inklusif.",
    "C": "Menyetujui usulan kegiatan tersebut secara sepihak karena tujuannya baik meskipun Anda belum meminta pendapat warga lain.",
    "D": "Menolak mentah-mentah usulan kegiatan pengajian tersebut dengan alasan tidak seluruh warga di lingkungan RT beragama Islam.",
    "E": "Menanyakan pendapat kepada beberapa tokoh atau perwakilan warga tertentu lalu langsung menyetujui jika mereka sepakat."
  },
  "scoring": {
    "scores": {
      "A": 3,
      "B": 5,
      "C": 2,
      "D": 1,
      "E": 4
    },
    "score_tags": {
      "A": "patuh_tokoh_tanpa_musyawarah",
      "B": "musyawarah_inklusif_seluruh_warga",
      "C": "setuju_sepihak_abaikan_warga",
      "D": "nilai_mati_tolak_keberagaman",
      "E": "konsultasi_terbatas_beberapa_tokoh"
    }
  },
  "discriminator_axis": "Sumbu 3 (Inklusi Lintas Golongan dan Musyawarah)",
  "decision_tree_node": "Klaster 3 Q1",
  "trap_tags": [
    "konsultasi_parsial",
    "keputusan_sepihak",
    "nilai_mati_intoleransi"
  ],
  "rule_confidence": "HARD_RULE",
  "grounding": {
    "source_files": [
      "bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"
    ],
    "citations": [
      "[PART #9 | 04:53–07:10]"
    ],
    "primary_ref": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Harmonis)"
  },
  "rationale": {
    "key_reason": "Pengurus lingkungan wajib mengelola kegiatan warga secara terbuka dan menghargai keberagaman. Musyawarah menyeluruh memastikan semua warga merasa dihormati dan terlibat dalam keputusan bersama.",
    "option_analysis": {
      "A": "Opsi ini meraih poin 3 karena Anda sekadar mengikuti pengaruh tokoh tertentu tanpa forum terbuka. Keputusan tersebut mengabaikan suara warga lain.",
      "B": "Opsi ini meraih poin 5 karena Anda membuka ruang musyawarah bagi seluruh warga RT. Langkah inklusif ini menjaga kerukunan sekaligus menghasilkan kesepakatan sah.",
      "C": "Opsi ini meraih poin 2 karena Anda mengambil keputusan sepihak meski niat kegiatan baik. Sikap tertutup berisiko memicu kecemburuan di lingkungan majemuk.",
      "D": "Opsi ini meraih poin 1 karena Anda menolak aspirasi warga atas dasar perbedaan agama. Penolakan mentah merusak toleransi dan semangat persatuan lingkungan.",
      "E": "Opsi ini meraih poin 4 karena Anda berupaya meminta pertimbangan pihak lain sebelum memutuskan. Namun, konsultasi terbatas pada segelintir tokoh belum mewakili seluruh warga."
    },
    "mnemonic": "Ajak semua warga bermusyawarah agar kegiatan lingkungan rukun dan disepakati bersama.",
    "point_5_vs_4_diff": "Mengacu Klaster 3 Q1, opsi B meraih Poin 5 karena melibatkan seluruh warga dalam musyawarah terbuka. Opsi E turun ke Poin 4 karena hanya bertanya kepada beberapa tokoh."
  },
  "seed_id": "BA-TKP-SB-001"
}
```
````

---

### 5.2 Template Prompt Delegasi Eksekusi per Tiket (Siap Copy-Paste)

````markdown
Kamu adalah agent eksekutor di repositori `~/dev/botSKD`.
Baca terlebih dahulu:
1. `~/dev/botSKD/AGENTS.md`
2. `~/dev/botSKD/docs/TICKETS_INTEGRASI_TKP_BERASN_V21.md` (fokus pada tiket `{{TICKET_ID}}` dan **Bagian 5.1 Master Prompt Penyesuaian Pembahasan TKP**)
3. `~/dev/botSKD/docs/SCHEMA_AND_RUBRIC.md`
4. Contoh gaya bank soal TKP kanonik di `~/dev/botSKD/bank_soal/tkp_03_sosial_budaya.json` dan `~/dev/botSKD/bank_soal/tkp_05_profesionalisme.json` (baca 3–4 item sebagai referensi).

Tugasmu adalah mengeksekusi tiket **`{{TICKET_ID}}`** sampai tuntas:
- **Input:** `{{INPUT_PATH}}`
- **Deliverable:** `{{OUTPUT_PATH}}` (rentang ID: `{{ID_RANGE}}`, jumlah eksak: `{{ITEM_COUNT}}` soal)
- **Aturan Wajib:**
  - Terapkan 100% aturan pada **Bagian 5.1 Master Prompt Penyesuaian Pembahasan TKP** (kalimat aktif S–P–O, `<= 25` kata/kalimat, 0 token terlarang, 0 placeholder, `point_5_vs_4_diff` non-null tanpa kata `vs`, permutasi skor `{1..5}`, rasio panjang opsi `<= 2,2x`, *length-bias* Poin 5 `<= 30%`).
  - Jangan mengubah 559 soal `v2.0` (`bank_soal/twk_*.json`, `tkp_01..06_*.json`).
  - Jangan melakukan `git commit`, `git push`, atau `wrangler pages deploy`.

**Verifikasi Wajib Sebelum Melapor Selesai:**
1. Jalankan perintah validasi/test yang sesuai tiket:
   ```bash
   {{VERIFICATION_CMD}}
   ```
   Pastikan hasil **0 error / 0 warning** dan semua unit test lulus 100%.
2. Laporkan ringkasan hasil: jumlah soal terkonversi, catatan khusus (mis. perbaikan `TKP-SB-004` atau kalibrasi gradasi `Parsial Audio`), dan ringkasan output verifikasi.
````

---

## 6. Definition of Done (DoD) Rilis `botSKD v2.1`

- [x] `bank_soal/bank_twk_v1.json` (**484** soal, SHA-256 tidak berubah) + `bank_soal/bank_tkp_v1.json` (**132** soal: 75 `Fandi AP` + 57 `berASN`) + `bank_soal/manifest_v1.json` (`version: "2.1"`) lulus `validate_bank.py --strict --report` dengan **0 error / 0 warning**.
- [x] Audit *Blind-Solver* & *Gradation Audit* 57 soal baru selesai (`0` mismatch tak terselesaikan) dan terdokumentasi di `data/qa_blind_solver_tkp_berasn_report.md`.
- [x] Seluruh 559 ID `v2.0` tetap *immutable* (100% kompatibel dengan SQLite skill & `localStorage` web).
- [x] Sistem sumber 3 kanal (`berasn`, `fandiap`, `dhedi`) sinkron 100% antara `quiz_engine.py` dan `web/js/engine.js` + `web/js/app.js` (termasuk perbaikan badge `"berASN"` pada TKP baru).
- [x] `pytest -q`, `python3 src/build_web_assets.py --check`, `node --test tests/test_web_engine.mjs` (*golden parity*), dan E2E Playwright lulus 100%.
- [x] Paket skill `~/.gemini/config/skills/skd-twk-tkp-drill/` tersinkron SHA-256 100%, `README.md` & vault terbarui, siap menunggu persetujuan eksplisit user untuk commit, push, dan deploy.
