# Skema Soal & Rubrik Anti-Bias `botSKD` MVP v1.0

Dokumen ini menetapkan kontrak skema JSON dan rubrik penulisan soal terkalibrasi untuk bank soal SKD CPNS (`TWK` dan `TKP`) pada proyek `botSKD`.

---

## 1. Kontrak File Bank Soal (`bank_soal/*.json`)

1. Setiap file batch (`bank_soal/twk_01_*.json` hingga `bank_soal/tkp_06_*.json`, `bank_soal/twk_dg_*.json` untuk paket `v2.0`, serta `bank_soal/tkp_ba_*.json` untuk paket TKP `berASN` `v2.1`) dan file rilis terkompilasi (`bank_soal/bank_twk_v1.json`, `bank_soal/bank_tkp_v1.json`) berformat **array JSON** (`list[dict]`) berisi objek soal.
2. Encoding wajib **UTF-8**, `indent=2`, dan `ensure_ascii=False`.
3. File metadata rilis (`bank_soal/manifest_v1.json`) berbentuk objek JSON dan dilewati secara aman oleh validator bila dipanggil lewat glob `bank_soal/*.json`.

---

## 2. Spesifikasi Skema Soal (`schema/question_twk.schema.json` & `schema/question_tkp.schema.json`)

Kedua skema memakai standar **JSON Schema Draft 2020-12** (`https://json-schema.org/draft/2020-12/schema`). Setiap objek soal wajib memiliki tepat **18 properti tingkat atas** dengan `additionalProperties: false` di tingkat akar maupun seluruh objek bersarang (`options`, `scoring`, `scores`, `score_tags`, `grounding`, `rationale`, `option_analysis`).

### 2.1 Tabel Field Wajib (18 Field)

| No | Field | Tipe & Batasan | Nilai / Regex TWK | Nilai / Regex TKP |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `id` | `string`, pattern unik | `^TWK-(NAS\|INT\|BEL\|PIL\|BIN)-\d{3}$` | `^TKP-(PP\|JK\|SB\|TIK\|PRO\|AR)-\d{3}$` |
| 2 | `domain` | `string`, enum | `"TWK"` | `"TKP"` |
| 3 | `subskill` | `string`, enum | `"TWK-NAS"`, `"TWK-INT"`, `"TWK-BEL"`, `"TWK-PIL"`, `"TWK-BIN"` | `"TKP-PP"`, `"TKP-JK"`, `"TKP-SB"`, `"TKP-TIK"`, `"TKP-PRO"`, `"TKP-AR"` |
| 4 | `topic_tag` | `string` (`minLength: 1`) | Label subtopik, misalnya `"Nasionalisme"`, `"UUD-1945"`, `"EYD-V"` | Label subtopik, misalnya `"Verifikasi Data"`, `"Kelompok Rentan"` |
| 5 | `item_type` | `string`, enum | `"cat_5opt"` \| `"minimal_pair"` | `"cat_5opt"` \| `"minimal_pair"` |
| 6 | `pair_id` | `string \| null` | `null` jika `cat_5opt`; `^MP-TWK-(NAS\|INT\|BEL\|PIL\|BIN)-\d{2}$` jika `minimal_pair` | `null` jika `cat_5opt`; `^MP-TKP-(PP\|JK\|SB\|TIK\|PRO\|AR)-\d{2}$` jika `minimal_pair` |
| 7 | `pair_variable` | `string \| null` | `null` jika `cat_5opt`; string non-kosong pembeda pasangan jika `minimal_pair` | `null` jika `cat_5opt`; string non-kosong pembeda pasangan jika `minimal_pair` |
| 8 | `difficulty` | `string`, enum | `"medium"` \| `"hard"` | `"medium"` \| `"hard"` |
| 9 | `stem` | `string` (`minLength: 40`) | Vinyet kontekstual HOTS + pertanyaan tegas | Vinyet skenario kerja/layanan publik + pertanyaan tindakan |
| 10 | `options` | `object`, tepat kunci `A..E` | Tiap nilai `string` (`minLength: 5`), saling unik (`TWK-BIN` *case-sensitive* setelah normalisasi spasi; subskill lain *case-insensitive*) | Tiap nilai `string` (`minLength: 5`), saling unik (*case-insensitive*) |
| 11 | `scoring` | `object` (`additionalProperties: false`) | `{"correct_key": "A".."E"}` | `{"scores": {"A".."E": 1..5}, "score_tags": {"A".."E": str}}` dengan nilai `scores` berupa permutasi tepat `{1, 2, 3, 4, 5}` |
| 12 | `discriminator_axis` | `string` (`minLength: 5`) | Sumbu pembeda/klaster dari `08_PLAYBOOK_*` atau kaidah EYD V | Sumbu pembeda/klaster dari `09_PLAYBOOK_*` |
| 13 | `decision_tree_node` | `string` (`minLength: 3`) | Simpul pohon keputusan (misalnya `"Klaster 1 Q3"`, `"EYD-V: Tanda Baca"`) | Simpul pohon keputusan (misalnya `"Klaster 1 Q2"`, `"Klaster 6 Q1"`) |
| 14 | `trap_tags` | `array[string]` (`minItems: 1`) | Tag pola pengecoh (misalnya `"tail_clause_poison"`, `"absolutisme_bermoral"`) | Tag pola pengecoh (misalnya `"simpati_kosong"`, `"robot_sop"`, `"bak_pahlawan"`) |
| 15 | `rule_confidence` | `string`, enum | `"HARD_RULE"` \| `"HEURISTIK_PEMATERI"` | `"HARD_RULE"` \| `"HEURISTIK_PEMATERI"` |
| 16 | `grounding` | `object` (`additionalProperties: false`) | `source_files`, `citations`, `primary_ref` (lihat §2.3) | `source_files`, `citations`, `primary_ref` (lihat §2.3) |
| 17 | `rationale` | `object` (`additionalProperties: false`) | `key_reason`, `option_analysis` (`A..E`), `mnemonic`, `point_5_vs_4_diff` (`string \| null`) | `key_reason`, `option_analysis` (`A..E`), `mnemonic`, `point_5_vs_4_diff` (`string`, `minLength: 20`, wajib non-null) |
| 18 | `seed_id` | `string \| null` (wajib ada di `required`) | ID seed dari `data/seeds_twk.json`, `"DG-<ID_ASAL>"` (paket `Dhedi R Ghazali`), `"EYD-V-NEW-NN"`, atau `null` | ID seed dari `data/seeds_tkp.json`, `"BA-<ID_ASAL>"` (paket TKP `berASN` `v2.1`, misalnya `"BA-TKP-SB-001"`), atau `null` |

### 2.2 Aturan `if/then/else` Minimal-Pair

Kedua skema memberlakukan syarat bi-implikasi (*iff*) pada level objek:
- Jika `item_type == "minimal_pair"`, maka `pair_id` **wajib** berupa string sesuai pola `MP-<DOMAIN>-<SUB>-NN` dan `pair_variable` **wajib** berupa string non-kosong.
- Jika `item_type == "cat_5opt"`, maka `pair_id` dan `pair_variable` **wajib** bernilai `null`.
- Setiap `pair_id` harus muncul **tepat 2 kali** dalam bank soal dengan `domain`, `subskill`, dan `pair_variable` yang sama, tingkat kemiripan `stem` `< 0.96`, serta jawaban pemenang (`correct_key` TWK atau kunci Poin 5 TKP) yang berbeda atau teks jawaban pemenangnya bergeser sesuai `pair_variable`.

### 2.3 Konvensi ID, Sumber, dan Format Sitasi

1. **Konvensi ID Soal:**
   - TWK: `TWK-<SUB>-NNN` dengan `<SUB>` ∈ `{NAS, INT, BEL, PIL, BIN}`. Paket `v1.0` (`berASN`) memakai blok `001`–`021`; paket `v2.0` (`Dhedi R Ghazali`) memakai blok **`101+`** per subskill (`TWK-NAS-101..170`, `TWK-INT-101..136`, `TWK-BEL-101..151`, `TWK-PIL-101..321`, `TWK-BIN-101..131`) dengan `seed_id` berawalan `"DG-"` (misalnya `"DG-TWK-PAN-011"`).
   - TKP: `TKP-<SUB>-NNN` dengan `<SUB>` ∈ `{PP, JK, SB, TIK, PRO, AR}` dan `NNN` tiga digit. Paket `v1.0` (`Fandi AP`) memakai blok `001`–`014`; paket TKP `berASN` `v2.1` memakai blok **`101+`** per aspek (`TKP-PP-101..103`, `TKP-JK-101`, `TKP-SB-101..114`, `TKP-TIK-101..110`, `TKP-PRO-101..117`, `TKP-AR-101..112`) dengan `seed_id` berawalan `"BA-"` (misalnya `"BA-TKP-SB-001"`). Batch paket ini disimpan pada file `bank_soal/tkp_ba_*.json` (8 file: `tkp_ba_01_pelayanan_publik.json` hingga `tkp_ba_06_anti_radikalisme.json`, termasuk dua file kalibrasi `*_calibrated.json`).
   - Minimal-Pair: `MP-TWK-<SUB>-NN` atau `MP-TKP-<SUB>-NN` (`01`–`03`).
2. **`grounding.source_files`:**
   - Array non-kosong berisi path relatif dari akar repositori (misalnya `"twk_skd_cpns_berasn/02_NASIONALISME.md"`, `"bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"`, atau `"tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md"`). Setiap file wajib ada di disk.
3. **`grounding.citations`:**
   - Format kanonik TWK mendukung dua format sumber:
     - `berASN` (`v1.0`): `^\[Part #\d+ \| \d{2}:\d{2}\]$` (contoh: `"[Part #1 | 03:18]"`).
     - `Dhedi R Ghazali` (`v2.0`): `^\[[^\[\]|]+ \| \d{2,3}:\d{2}[–-]\d{2,3}:\d{2}\]$` (contoh: `"[FOKUS TWK #50 | 28:33–32:06]"` atau `"[Judul Episode | 104:08–173:28]"`).
     - Keduanya wajib ditulis tanpa backtick pembungkus dan tanpa escape `\|` pada JSON (pada Markdown sumber Dhedi, baris ``- **Sumber:** `[...]` `` serta sitasi majemuk dipisahkan `;` diekstrak otomatis oleh `extract_md_citations()`).
   - Format kanonik TKP mendukung dua format sumber:
     - `Fandi AP` (`v1.0`): `^\[V\d{3} \| \d{4} \| \d{2}:\d{2}\]$` (contoh: `"[V003 | 2026 | 21:03]"`).
     - `berASN` (`v2.1`): `^\[PART #[A-Za-z0-9-]+ \| \d{2}:\d{2}[–-]\d{2}:\d{2}\]$` (contoh: `"[PART #9 | 04:53–07:10]"`, `"[PART #2021-CV | 17:30–21:03]"`, `"[PART #2021-AR1 | 01:24–03:35]"`; dash en `–` maupun hipen `-` diterima).
     - Keduanya wajib ditulis tanpa backtick pembungkus dan tanpa escape `\|` pada JSON. Pada Markdown sumber `bank_soal_dan_materi_tkp_berasn/*.md`, sitasi ber-backtick pada baris ``- **Sumber:** `[PART #...]` `` maupun sitasi inline diekstrak otomatis oleh `extract_md_citations()`.
   - Setiap sitasi harus ditemukan secara verbatim (setelah normalisasi `\|` → `|` dan pemisahan tanda `;` dalam kurung siku) pada minimal satu file di `grounding.source_files`.
   - Pengecualian khusus **EYD V / KBBI VI** pada `TWK-BIN`: jika `grounding.primary_ref` diawali `"EYD-V/KBBI-VI"`, maka `citations` boleh berupa array kosong `[]` (atau merujuk `[Part #13 | 16:07]` sebagai catatan celah korpus), sementara `source_files` tetap wajib menyertakan `"twk_skd_cpns_berasn/06_BAHASA_INDONESIA.md"` atau `"twk_skd_cpns_berasn/08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md"`.
4. **`grounding.primary_ref`:**
   - Untuk soal berbasis korpus/regulasi: rujukan ringkas hukum atau konsep utama (misalnya `"UUD NRI 1945 Pasal 33 ayat (3)"`, `"UU ASN No. 20 Tahun 2023; BerAKHLAK"`).
   - Untuk soal EYD V / KBBI VI: **wajib** diawali `"EYD-V/KBBI-VI"` diikuti kaidah resmi yang diuji (misalnya `"EYD-V/KBBI-VI: Tanda Koma Sebelum Konjungsi Pertentangan dan Huruf Miring Istilah Asing"`).

---

## 3. Rubrik Anti-Bias, Konstruksi HOTS, & Gradasi TKP

### 3.1 Aturan Opsi Positif HOTS (TWK)

1. Hindari opsi pengecoh yang bersifat karikatur jahat atau jelas-jelas tidak bermoral.
2. Minimal **2 hingga 3 opsi pengecoh** pada setiap soal TWK harus terdengar positif, logis, atau mulia secara permukaan, lalu gugur secara tepat karena melanggar salah satu pola dari `08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`:
   - *Tail-Clause Poison*: klausa awal benar, tetapi klausa akhir membatalkan nilai inti.
   - *Absolutisme Bermoral*: kata ekstrem seperti `menolak semua`, `tanpa batas`, atau `mutlak`.
   - *Separuh Syarat Pelaku*: hanya menyebut masyarakat atau pemerintah saat soal menuntut keduanya.
   - *Salah Level Abstraksi / Tingkat Konsep*: menjawab contoh harian saat diminta prinsip kenegaraan, atau menukar fungsi dengan tujuan.
   - *Dampak Turunan*: menonjolkan efek samping (pajak, ekspor) alih-alih tujuan utama (*telos*).
   - *Kualitas Positif Tanpa Syarat Perlu*: memasang nilai `Berani` tanpa bahaya, `Adil` tanpa kewenangan memutus, atau `Sederhana` tanpa pembanding biaya.
3. Seluruh soal TWK wajib bersih dari slip `[Catatan Verifikasi]` (gunakan `PPKI` bukan `PKI`, `sukuisme`, `Pasal 33` memiliki 5 ayat, `>50%` dari 38 provinsi = minimal 20 provinsi, `PP No. 66/1951`, `UU No. 3/2002 jo. UU No. 23/2019`, Perang Diponegoro `1825–1830`, `Pasal 28E(1)` `"Setiap orang"`, `Asian Games 2018`, `Perpres No. 7/2021` tanggal `28 Maret 2021`, serta pemisahan tegas `Linggarjati` dari peristiwa `10 November 1945`).

### 3.2 Aturan Anti Length-Bias

1. **Batas Domain & Batch:** Opsi jawaban benar (TWK) atau opsi Poin 5 (TKP) **tidak boleh** menjadi opsi dengan jumlah karakter terpanjang (baik terpanjang tunggal maupun seri terpanjang) pada **lebih dari 30%** soal dalam satu domain (`>= 10` soal) maupun per file batch (`>= 10` soal).
2. **Batas Rasio per Soal:** Pada satu soal, rasio `panjang_opsi_terpanjang / panjang_opsi_terpendek` tidak boleh melebihi **2,2x** (`> 2.2` memicu **WARNING** di validator; pertahankan idealnya di kisaran `1,0x–1,6x`).

### 3.3 Aturan Keseimbangan Kunci A–E

1. **Tingkat Batch (`>= 10` soal):** Distribusi huruf kunci benar (TWK) atau huruf Poin 5 (TKP) untuk masing-masing A, B, C, D, dan E wajib berada dalam rentang **12%–28%**.
2. **Tingkat Agregat Domain (`>= 75` soal):** Distribusi masing-masing huruf A–E wajib berada dalam rentang **16%–24%** (misalnya `12` hingga `18` soal per huruf pada `75` soal `v1.0`, target ideal `20,0%` per huruf).

### 3.4 Rubrik Gradasi TKP (Skala 5–4–3–2–1)

Seluruh soal TKP mengikuti kerangka aktif **6 aspek / 45 soal / skor maksimal 225 / UU ASN No. 20 Tahun 2023 / BerAKHLAK** (bukan format lama 5 aspek / 35 soal / UU No. 5 Tahun 2014).

| Skor | Kelas Perilaku | Kriteria Operasional |
| :---: | :--- | :--- |
| **5** | **Optimal** | Solutif, proaktif, verifikatif (cek data sumber/aturan dulu), menjaga akuntabilitas serta batas tupoksi/kewenangan, dan memuat tindakan nyata sekarang (*aksi*, bukan sekadar *niat*). |
| **4** | **Baik tetapi kurang 1 unsur** | Positif dan ramah, tetapi kehilangan tepat satu sumbu penentu: langsung memperbaiki tanpa verifikasi data sumber, berempati tanpa solusi tuntas (*simpati kosong*), patuh pasif tanpa kesadaran nilai, melampaui tupoksi (*bak pahlawan*), berfokus pada diri sendiri saja, atau masih berupa rencana/menunggu. |
| **3** | **Netral / Pasif / Minimalis** | Menjalankan prosedur secara kaku tanpa jalan keluar (*robot SOP*), menunda dengan alasan standar, atau menyerahkan warga ke pihak lain dengan sopan tanpa mengawal (*pingpong halus*). |
| **2** | **Lemah / Mengelak** | Bersikap defensif, menyalahkan pemohon/rekan, mengutamakan kenyamanan pribadi, atau menggantungkan tindakan pada syarat (*"jika diminta"*, *"apabila sempat"*). |
| **1** | **Nilai Mati / Kontraproduktif** | Melanggar hukum/prosedur/netralitas ASN, bersikap diskriminatif, membalas emosi warga dengan kasar, memakai jalur kenalan/nepotisme, menggunakan perangkat lunak ilegal, atau membiarkan pelanggaran/paham radikal nyata. |

Setiap soal TKP **wajib** mengisi `rationale.point_5_vs_4_diff` secara eksplisit (minimal 20 karakter) yang menunjuk langsung unsur pembeda antara opsi Poin 5 dan opsi Poin 4.

### 3.5 Pola Soal HOTS EYD V / KBBI VI ala `berASN` (`TWK-BIN`)

Untuk 4–5 soal EYD V / KBBI VI di `TWK-BIN`:
1. **Dilarang** membuat soal hafalan kering (misalnya *"Penulisan kata baku dari X adalah..."*).
2. **Wajib** menyematkan kaidah EYD V (penggunaan tanda koma/titik koma/tanda pisah, huruf kapital/miring, kata depan dan imbuhan, atau kata serapan/baku KBBI VI) ke dalam **konteks paragraf kebijakan publik, memo dinas, atau naskah tata kelola ASN**.
3. Pengujian harus menuntut penalaran konteks: memilih kalimat/perbaikan yang menjaga ketepatan makna hukum/kelembagaan atau mengidentifikasi perubahan tanda baca yang menggeser maksud kalimat resmi, selaras dengan gaya penalaran teks `berASN` (`Part #1` dan `Part #13`).

---

## 4. Aturan `bahasa-indonesia-plain` pada `rationale.*`

Seluruh teks pembahasan di `rationale.key_reason`, `rationale.option_analysis[A..E]`, `rationale.mnemonic`, dan `rationale.point_5_vs_4_diff` wajib memenuhi aturan berikut:

1. **Kalimat Aktif & Satu Ide per Kalimat:** Gunakan pola Subjek–Predikat–Objek (misalnya *"Petugas memeriksa data sumber"*, bukan *"Data sumber diperiksa oleh petugas"*). Pecah kalimat majemuk bertingkat yang panjang menjadi kalimat terpisah.
2. **Batas Maksimal 25 Kata per Kalimat:** Setiap kalimat tidak boleh melebihi **25 kata** (idealnya 12–20 kata).
3. **Anti *List-Echo*:** Jangan pernah menggugurkan opsi hanya dengan menulis *"Opsi ini termasuk daftar Y"*. Jelaskan apa makna operasional tindakan di opsi tersebut dan mengapa hal itu bertentangan dengan variabel kunci pada `stem`.
4. **Token & Singkatan Terlarang:** Dilarang menggunakan kata atau singkatan berikut di seluruh field `rationale.*`:
   - `vs` sebagai kata berdiri sendiri (ganti dengan `dibandingkan` atau `melawan`),
   - `info` (ganti dengan `informasi`),
   - `terkait` (ganti dengan `tentang`, `mengenai`, atau `soal`),
   - `mis.` (ganti dengan `misalnya`),
   - `yang mana`, `yaitu adalah`, `yg`, `dgn`, `utk`, `dll`, dan `dsb`.
5. **Larangan Placeholder & Sisa Transkrip (`RATIONALE_PLACEHOLDER` ERROR):** Dilarang keras menyisakan frasa placeholder atau ungkapan lisan transkrip di seluruh `rationale.*`, yaitu `tidak dibahas eksplisit`, `direenshot`/`screenshot`, `soal nomor`, `bos` (kata berdiri sendiri), `dalam transkrip`/`oleh pemateri`, `kata kunci pembahasan di atas`, serta `kita lanjut`/`next soal`. Validator (`src/validate_bank.py`) menolak kemunculan pola tersebut sebagai **ERROR** `RATIONALE_PLACEHOLDER`.
6. **Larangan Placeholder TKP (`TKP_PLACEHOLDER` ERROR):** Seluruh soal TKP dilarang memuat frasa `"Tidak terverifikasi"` atau `"Pemateri tidak menyebutkan skor"` di field mana pun. Setiap nilai `scoring.score_tags[A..E]` wajib berupa label `snake_case` informatif yang non-kosong dan bukan placeholder (`placeholder`, `todo`, `tbd`, `n/a`, `-`, `kosong`). Pelanggaran ditolak sebagai **ERROR** `TKP_PLACEHOLDER`.

---

## 5. Contoh Item JSON Valid

### 5.1 Contoh Item TWK Lengkap (`cat_5opt`)

```json
{
  "id": "TWK-NAS-001",
  "domain": "TWK",
  "subskill": "TWK-NAS",
  "topic_tag": "Identitas Nasional dan Bahasa Persatuan",
  "item_type": "cat_5opt",
  "pair_id": null,
  "pair_variable": null,
  "difficulty": "medium",
  "stem": "Sejumlah putusan dan dokumen resmi di lingkungan lembaga peradilan masih sering memakai istilah hukum berbahasa asing sehingga publik awam kesulitan memahami maknanya. Dalam kerangka penguatan nasionalisme melalui identitas bahasa Indonesia, pendekatan manakah yang paling tepat dilakukan lembaga tersebut?",
  "options": {
    "A": "Mengutamakan bahasa Indonesia dalam persidangan umum, namun tetap mengadaptasi istilah hukum asing pada seluruh amar putusan resmi.",
    "B": "Mengembangkan padanan terminologi hukum berbahasa Indonesia untuk memperkuat identitas nasional dan pemahaman publik.",
    "C": "Mengikuti praktik penggunaan istilah hukum internasional secara seragam agar putusan pengadilan mudah diakui lembaga luar negeri.",
    "D": "Membatasi penggunaan seluruh istilah hukum serapan asing secara mutlak tanpa pengecualian dalam berbagai dokumen hukum nasional.",
    "E": "Menyerahkan penyusunan kamus hukum berbahasa daerah kepada tiap pengadilan negeri sesuai kearifan wilayah hukum setempat."
  },
  "scoring": {
    "correct_key": "B"
  },
  "discriminator_axis": "Sumbu 4 (Keutuhan Klausa & Moderasi)",
  "decision_tree_node": "Klaster 1 Q3",
  "trap_tags": [
    "tail_clause_poison",
    "absolutisme_bermoral",
    "dampak_turunan"
  ],
  "rule_confidence": "HARD_RULE",
  "grounding": {
    "source_files": [
      "twk_skd_cpns_berasn/02_NASIONALISME.md",
      "twk_skd_cpns_berasn/08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md"
    ],
    "citations": [
      "[Part #1 | 03:18]",
      "[Part #1 | 04:04]"
    ],
    "primary_ref": "Sumpah Pemuda; UU No. 24 Tahun 2009 tentang Bendera, Bahasa, dan Lambang Negara serta Lagu Kebangsaan"
  },
  "rationale": {
    "key_reason": "Lembaga peradilan perlu membangun padanan hukum berbahasa Indonesia agar warga memahami putusan sekaligus merawat identitas nasional. Langkah ini memperkuat bahasa persatuan tanpa bersikap ekstrem.",
    "option_analysis": {
      "A": "Opsi ini gugur karena klausa akhirnya tetap mempertahankan istilah asing dalam amar putusan resmi. Pengutamaan bahasa Indonesia batal oleh pengecualian tersebut.",
      "B": "Opsi ini tepat karena menjawab masalah keterpahaman publik sekaligus memperkuat fungsi bahasa Indonesia sebagai identitas nasional. Langkah penyusunan padanan bersifat konstruktif dan inklusif.",
      "C": "Opsi ini keliru karena mendahulukan pengakuan lembaga luar negeri daripada kemandirian hukum nasional. Tujuan penguatan identitas bahasa persatuan tidak tercapai.",
      "D": "Opsi ini jatuh ke jebakan absolutisme karena menolak seluruh istilah serapan secara mutlak. Bahasa Indonesia tetap dapat menyerap istilah asing secara terukur.",
      "E": "Opsi ini kurang tepat karena mendorong istilah daerah menggantikan standar bahasa nasional di pengadilan. Pendekatan tersebut berisiko memecah keseragaman pemahaman hukum warga."
    },
    "mnemonic": "Bangun padanan istilah sendiri; buang klausa pengkhianat, sikap mutlak, dan kiblat asing.",
    "point_5_vs_4_diff": null
  },
  "seed_id": "TWK-SEED-02-001"
}
```

### 5.2 Contoh Item TKP Lengkap (`cat_5opt`)

```json
{
  "id": "TKP-PP-001",
  "domain": "TKP",
  "subskill": "TKP-PP",
  "topic_tag": "Verifikasi Data dan Akuntabilitas Layanan",
  "item_type": "cat_5opt",
  "pair_id": null,
  "pair_variable": null,
  "difficulty": "medium",
  "stem": "Anda bertugas sebagai staf loket pelayanan kependudukan saat antrean pemohon sedang ramai. Seorang warga datang dengan nada kecewa sambil menunjukkan surat keterangannya yang ditolak instansi lain karena petugas sebelumnya salah mengetik data identitas. Warga tersebut meminta suratnya segera diperbaiki saat itu juga. Tindakan manakah yang paling tepat Anda lakukan?",
  "options": {
    "A": "Meminta maaf dengan ramah kepada warga tersebut lalu langsung mencetak ulang surat keterangan sesuai data lisan yang disampaikan warga.",
    "B": "Menjelaskan bahwa pemohon seharusnya memeriksa hasil ketikan sebelum meninggalkan loket layanan pada kunjungan yang sebelumnya.",
    "C": "Meminta maaf atas ketidaknyamanan, memeriksa berkas data sumber terlebih dahulu, lalu memperbaiki surat sesuai ketentuan resmi.",
    "D": "Menolak keluhan warga dengan nada kesal karena kesalahan dokumen di luar loket tidak lagi menjadi tanggung jawab petugas jaga.",
    "E": "Menyarankan warga untuk mengambil nomor antrean baru dan mengajukan permohonan koreksi berkas ke bagian verifikasi di lantai dua."
  },
  "scoring": {
    "scores": {
      "A": 4,
      "B": 2,
      "C": 5,
      "D": 1,
      "E": 3
    },
    "score_tags": {
      "A": "cepat_tanpa_verifikasi",
      "B": "defensif_menyalahkan",
      "C": "verifikatif_solutif_akuntabel",
      "D": "nilai_mati_lepas_tangan",
      "E": "robot_sop_pingpong_halus"
    }
  },
  "discriminator_axis": "Sumbu 5 (Win-Win, Verifikasi & Pencegahan)",
  "decision_tree_node": "Klaster 1 Q2",
  "trap_tags": [
    "tanpa_verifikasi_data",
    "robot_sop",
    "defensif"
  ],
  "rule_confidence": "HARD_RULE",
  "grounding": {
    "source_files": [
      "tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md",
      "tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md"
    ],
    "citations": [
      "[V003 | 2026 | 21:03]",
      "[V003 | 2026 | 22:06]"
    ],
    "primary_ref": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Berorientasi Pelayanan & Akuntabel)"
  },
  "rationale": {
    "key_reason": "Petugas wajib menjaga empati sekaligus akuntabilitas data sebelum menerbitkan dokumen resmi. Pemeriksaan data sumber mencegah kesalahan berulang tanpa membuat warga bolak-balik.",
    "option_analysis": {
      "A": "Opsi ini bernilai 4 karena sudah meminta maaf dan bertindak cepat. Namun, petugas langsung mencetak ulang tanpa mengecek bukti data sumber.",
      "B": "Opsi ini bernilai 2 karena petugas bersikap defensif dan menyalahkan pemohon. Sikap ini tidak memperbaiki surat yang keliru.",
      "C": "Opsi ini bernilai 5 karena menggabungkan empati, verifikasi berkas sumber, dan perbaikan tuntas. Petugas memenuhi kebutuhan warga sambil menjaga ketertiban data.",
      "D": "Opsi ini bernilai 1 karena petugas membalas dengan nada kesal dan menolak tanggung jawab. Perilaku tersebut merusak martabat pelayanan publik.",
      "E": "Opsi ini bernilai 3 karena petugas sekadar melempar warga ke antrean dan unit lain secara kaku. Masalah salah ketik belum tertangani langsung."
    },
    "mnemonic": "Maafkan dulu, cek data sumber, baru perbaiki suratnya.",
    "point_5_vs_4_diff": "Opsi C meraih Poin 5 karena memeriksa berkas sumber sebelum memperbaiki surat. Opsi A turun ke Poin 4 karena langsung mencetak ulang tanpa verifikasi data."
  },
  "seed_id": "TKP-SEED-02-005"
}
```
