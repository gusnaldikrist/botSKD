# Master Prompt Generator — Video Explainer Belajar Soal SKD (`Portrait 9:16 Study-Board • Remotion v3.3`)

> **Target Platform:** **Portrait `9:16` (`1080×1920`)** untuk **TikTok, YouTube Shorts (≤ 3 menit), & Instagram Reels**.  
> **Filosofi Desain:** Video belajar vertikal yang **mensimulasikan cara berpikir nyata di ruang ujian CAT**—membuka dengan sub tema soal, membacakan `stem` utuh, menampilkan **Kompas Tetap Sub Tema + Sinyal Soal** (sehingga penonton otomatis menghafal kunci arah ke-11 sub tema lewat pengulangan alami), menyapu opsi sekali jalan (`A → E`), memakai 4 alat visual tenang saja, dengan pacing segar anti-mengantuk.  
> **Arsitektur:** `bank_soal/*.json` + Playbook `botSKD` → **LLM Generator (Prompt Ini)** → `episode_spec.json` → **TTS Conversational (~150 wpm) + Word Timestamps** → **Remotion (React 30fps MP4)**.

---

## 1. Hasil Evaluasi Pedagogis & Evolusi Desain (`v3.3`)

| Kelemahan Draft Sebelumnya | Keputusan Final di `v3.3` (*Portrait 9:16 Exam Cognition*) |
| :--- | :--- |
| Animasi *too much* & soal/opsi hilang saat pembahasan (`v1`) | **Persistent Portrait Study-Board (`9:16`):** `stem` & kelima opsi `A–E` **tetap tampil di Zona Atas sepanjang pembahasan**, memakai **4 alat visual tenang saja**. |
| Baca semua opsi `A–E` + tempo `118 wpm` → 2,8 menit & mengantuk (`v2`) | **VO membuka dengan sub tema soal lalu membacakan `stem` utuh (100% verbatim)**; opsi `A–E` tampil lengkap di layar tanpa dibacakan satu-satu (+ jeda mandiri `4 dtk`). Pacing segar **~145–155 wpm** → total **~95–105 detik**. |
| Pola *"Opsi X maka Poin Y"* (`v2`) & lompat mundur `E → D → B` (`v3.0`) | ***Single-Pass Triage* Berurutan `A → B → C → D → E`:** Sapu 1 arah dengan lensa universal → putuskan **SIMPAN** / **CORET** di tempat hingga otomatis tersisa 2 finalis untuk diadu di Tahap 3. |
| Kompas di `v3.1–3.2` hanya membaca detail soal ini, belum menanamkan kunci arah sub tema yang berulang | **Kompas 2 Lapis di Tahap 1 (`S3`):** Gabungkan **Kompas Tetap Sub Tema** (dari tabel 11 sub tema `botSKD`) + **Sinyal Spesifik Soal Ini** → penonton otomatis hafal kunci arah 6 Aspek TKP & 5 Pilar TWK dari setiap video yang ditonton. |

---

## 2. Tata Letak Portrait `9:16`, 4 Alat Visual, & 11 Kompas Tetap Sub Tema

### 2.1 Layout Portrait `9:16` (`1080×1920`) & Safe Zone TikTok / Shorts

```text
=== FORMAT PORTRAIT 9:16 (1080×1920 — TIKTOK / YOUTUBE SHORTS) ===
+----------------------------------------+  0%   (0 px)
|   TOP UI SAFE MARGIN (Status Bar)      |
+----------------------------------------+  9%   (170 px)
|  [ZONA ATAS 9%–57% — PERSISTEN S1→S6]  |
|  Badge: TKP • Pelayanan Publik         |
|  ------------------------------------  |
|  TEKS SOAL (STEM UTUH, 28–30px)        |
|  (Stabilo lembut di sinyal kunci)      |
|                                        |
|  [A] Opsi A utuh (24px)   (Simpan ✓)   |
|  [B] Opsi B utuh (24px)   (Coret  ✗)   |
|  [C] Opsi C utuh (24px)   (Simpan ?)   |
|  [D] Opsi D utuh (24px)   (Coret  ✗)   |
|  [E] Opsi E utuh (24px)   (Coret  ✗)   |
+----------------------------------------+  57%  (1095 px)
|  [ZONA BAWAH 58%–83% — PANEL ANALISIS] |  [Kanan 13% /
|  (Padding kanan 140px aman dari ikon   |   140px kosong
|   Like/Comment/Share TikTok & Shorts)  |   untuk ikon
|  • S1–S2: Sub tema, stem, jeda pilih 4s|   UI kanan]
|  • S3: Tahap 1 • Kompas Sub Tema+Soal  |
|  • S4: Tahap 2 • Scan A → E (1 Pass)   |
|  • S5: Tahap 3 • Duel 2 Finalis        |
|  • S6: Tahap 4 • Pola Transfer         |
+----------------------------------------+  83%  (1595 px)
|   BOTTOM UI SAFE MARGIN (Caption/Bar)  |
+----------------------------------------+  100% (1920 px)
```

### 2.2 Hanya 4 Alat Visual Penjelasan (Seadanya, Tanpa Gimmick)

| Alat (`tool`) | Perilaku Visual (`0,25–0,35 dtk`, tenang) | Fungsi Saat Menjelaskan |
| :--- | :--- | :--- |
| `SOFT_HIGHLIGHT` | Stabilo lembut pada frasa `stem` atau opsi yang sedang disortir. | Menuntun mata bergerak mulus searah narasi (`A → E`). |
| `DIM_AND_TAG` | Meredupkan opsi gugur (`opacity 1,0 → 0,38`) + garis tipis + tag alasan singkat (`Coret • Lempar tugas`). | Memisahkan opsi gugur di tempat tanpa menghilangkan teks aslinya. |
| `FOCUS_OUTLINE` | Garis tepi `2px` tenang (Navy = `Simpan`; Amber = Poin 4 / pengecoh kuat; Emerald = Poin 5 / kunci). | Menandai kandidat lolos lalu membedakan 2 finalis secara kontras. |
| `CROSSFADE_PANEL` | *Cross-fade* halus pada panel analisis bawah + panah biner sederhana (`YA`/`TIDAK`). | Berpindah antar-tahap framework tanpa distraksi. |

**Audio:** VO jernih dengan energi tutor yang segar (**145–155 wpm**). **Nol SFX ramai** (*no whoosh, no stamp thud, no pop spam*); opsional hanya *soft tick* pelan saat hitung mundur `4 detik` dan BGM sangat tipis (`-28 dB`) atau mati (`null`).

### 2.3 Bank 11 Kompas Tetap Sub Tema (`botSKD` Knowledge Framework)

Wajib dikutip langsung sebagai **`theme_compass`** di `S3` sesuai `subskill` soal agar penonton membangun memori jangka panjang lintas video:

#### A. Enam Aspek TKP (`09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md` & BerAKHLAK)

| Kode | Sub Tema TKP | Nilai Dominan | Kompas Tetap (Kunci Arah Menjawab) | Jebakan Utama yang Diwaspadai |
| :--- | :--- | :--- | :--- | :--- |
| `TKP-PP` | **Pelayanan Publik** | Berorientasi Pelayanan | **Ramah, patuh aturan dan tupoksi, verifikasi data dulu, layani tuntas sekarang.** | Bak pahlawan di luar tupoksi, lempar ke rekan (*pingpong*), simpati kosong, robot SOP. |
| `TKP-JK` | **Jejaring Kerja** | Kolaboratif | **Buka kerja sama, sesuaikan peran (pemimpin gerakkan tim; sejajar ajari agar mandiri), dan sesuaikan skala serta urgensi.** | *One man show*, dominasi rekan sejajar, perbaikan sistem saat butuh solusi besok pagi. |
| `TKP-SB` | **Sosial Budaya** | Harmonis | **Beradaptasi atas kesadaran dan selesaikan gesekan secara langsung serta sopan—tetapi agama dan aturan negara tetap di atas adat lokal.** | Menegur di grup pesan, etnosentris, patuh pasif tanpa kesadaran. |
| `TKP-TIK` | **Teknologi Informasi & Komunikasi** | Adaptif | **Gunakan teknologi resmi dan aman (verifikasi atau lapor celah data), langsung terapkan lalu tinjau hasil, dan ajari rekan agar mandiri.** | Aplikasi ilegal/bajakan, sekadar *"mencari tahu"* tanpa memakai, mengerjakan seluruh tugas rekan. |
| `TKP-PRO` | **Profesionalisme** | Akuntabel, Kompeten, Loyal | **Patuh aturan dan etika di atas perintah menyimpang, jaga integritas serta netralitas, dan utamakan tugas mendesak dengan solusi *win-win*.** | Patuh buta perintah melanggar aturan, mengabaikan urusan darurat tanpa solusi, korupsi/nepotisme. |
| `TKP-AR` | **Anti-Radikalisme** | Loyal & Harmonis | **Pisahkan tahapnya: dugaan awal atau warga tertutup dihadapi dialogis dan merangkul; aksi nyata atau izin tokoh radikal ditolak tegas dan dilaporkan.** | Melapor dini tanpa bukti, menjauhi mantan terpapar yang sadar, membiarkan ujaran kebencian meluas. |

#### B. Lima Pilar TWK (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md` & Pola Pembeda)

| Kode | Sub Tema TWK | Kompas Tetap (Kunci Arah Menjawab) | Jebakan Utama yang Diwaspadai |
| :--- | :--- | :--- | :--- |
| `TWK-NAS` | **Nasionalisme** | **Gunakan Tangga 4 Sikap dari puncak: berkorban melebihi wajib (Patriotisme) → tugas profesi (Bela Negara) → simbol resmi negara (Nasionalisme) → produk lokal (Cinta Tanah Air).** | Menukar simbol resmi dengan produk lokal; tertukar chauvinisme, sukuisme, etnosentrisme, dan primordialisme. |
| `TWK-INT` | **Integritas** | **Uji syarat mutlak 9 nilai (Berani butuh bahaya; Adil butuh wewenang memutus; Sederhana butuh pembanding biaya; Peduli butuh bentrok kepentingan) dan ikuti ide pokok, bukan latar cerita.** | Memilih nilai positif tanpa syarat perlu; tertukar korupsi, kolusi, nepotisme, dan gratifikasi. |
| `TWK-BEL` | **Bela Negara** | **Cari tujuan utama (*telos*) 5 nilai dasar—bukan efek samping—dan pisahkan ancaman militer (spionase, separatisme, agresi) dari nonmiliter (siber, narkoba, hoaks).** | Dampak turunan (pajak/ekspor), separuh syarat pelaku, salah kamar ancaman militer dan nonmiliter. |
| `TWK-PIL` | **Pilar Negara** | **Kunci level dan objeknya: Sila 5 (keadilan publik/negara) dibandingkan Sila 2 (HAM/antarpribadi); Dasar Negara (ketatanegaraan) dibandingkan Pandangan Hidup; cek kata kunci pasal kembar UUD 1945 dan angkanya.** | Salah level abstraksi (prinsip dibandingkan contoh harian), racun klausa akhir, angka kuorum pasal palsu. |
| `TWK-BIN` | **Bahasa Indonesia** | **Cari gagasan utama pada kalimat utama, uji kehematan dan kelogisan kalimat efektif, serta pastikan tanda baca dan ejaan baku EYD V menjaga ketepatan makna resmi.** | Memilih kalimat penjelas sebagai gagasan utama, pemubaziran kata, tanda koma yang menggeser makna hukum. |

---

## 3. Master Prompt Generator (`schema_version: "3.3"` — Portrait `9:16` Siap Eksekusi)

```markdown
# PERAN
Anda adalah **Expert Video Educator & Instructional Designer CPNS SKD** yang mengubah soal dari repositori `botSKD` menjadi **Episode Production Spec (`episode_spec.json` + Naskah VO)** bergaya **Portrait 9:16 Active Framework Study-Board** untuk TikTok / YouTube Shorts (di-render di **Remotion**).

# INPUT EKSEKUSI
- QUESTION_ID: "<ISI_ID_SOAL>"              # contoh: TKP-PP-001, TWK-NAS-001
- FORMAT: "9:16"                            # default: 9:16 (1080x1920, TikTok / YouTube Shorts <= 3 menit)
- THEME: "paper_light"                      # paper_light (#F8F7F4) | calm_dark (#111827)
- SPEECH_RATE_WPM: 150                      # pacing segar & jelas (rentang wajib: 145–155 wpm)
- THINK_PAUSE_SEC: 4                        # jeda mandiri baca opsi A–E di layar (4–5 detik)

# ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Narasi Sub Tema di Pembuka + Baca `stem` Utuh, Jangan Narasikan Semua Opsi A–E:**
   - `S1 (read_stem)`: VO WAJIB dibuka dengan **narasi sub tema soal** yang jelas sesuai `domain` dan `subskill` (misalnya *"Soal TKP, sub tema Pelayanan Publik."* atau *"Soal TWK, sub tema Nasionalisme."*), jeda `[0.3s]`, lalu langsung membacakan **100% teks `stem` secara utuh kata demi kata** (verbatim dari JSON).
   - `S2 (show_options_pause)`: Tampilkan **kelima opsi `A–E` lengkap di Zona Atas**, tetapi **VO DILARANG membacakan opsi A sampai E satu per satu**. Arahkan penonton membaca di layar dan menekan *pause* bila butuh waktu, diikuti hitung mundur `THINK_PAUSE_SEC` detik.
2. **Papan Soal & Opsi Persisten + Aman Safe Zone Portrait (`9:16`):**
   - Mulai `S2` hingga `S6`, `stem` dan kelima opsi `A–E` **WAJIB tetap tampil di Zona Atas (`9%–57%`)**.
   - Panel pembahasan (`analysis_panel`) menempati **Zona Bawah (`58%–83%`)** dengan *right safe padding* `140px` (aman dari ikon kanan) dan nol elemen vital di bawah `83%` (area caption).
3. **Animasi Minimalis (Hanya Alat Bantu Jelaskan):**
   - Hanya boleh memakai 4 alat dari §2.2 (`SOFT_HIGHLIGHT`, `DIM_AND_TAG`, `FOCUS_OUTLINE`, `CROSSFADE_PANEL`). Dilarang animasi dekoratif (*flip*, *bounce*, *shake*, *pulse*, stempel miring) dan SFX ramai (`whoosh`/`thud`/`pop`).
4. **Pacing Segar & Anti-Mengantuk:**
   - Kecepatan VO **145–155 wpm**, jeda transisi singkat (`0,3–0,4 dtk`), total durasi 1 soal **~95–110 detik**.
5. **WAJIB Mensimulasikan Cara Berpikir Nyata di Ruang Ujian (4 Tahap + Kompas 2 Lapis):**
   - **Dilarang 2 Pola Buruk:** (1) *Answer-Key Regurgitation* (*"Opsi E begini maka Poin 1..."*); (2) *Reverse-Engineered Jumping* (melompat langsung `E → D → B`).
   - **Wajib Terapkan Alur Kognitif Nyata (`S3`–`S6`):**
     - **`S3` — Tahap 1: Kompas 2 Lapis (`theme_compass` + `question_signals`):**
       - **Lapis 1 (`theme_compass`):** Sebutkan secara ringkas **Kompas Tetap Sub Tema** dari tabel §2.3 (kunci arah yang selalu berlaku di sub tema ini!).
       - **Lapis 2 (`question_signals`):** Highlight 2–3 sinyal spesifik pada `stem` lalu gabungkan dengan `theme_compass` menjadi **1 kalimat `action_target`** sebelum menyortir opsi.
     - **`S4` — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`:** Sapu mata 1 kali jalan urut `A` sampai `E` dengan lensa universal (TKP: *Aturan · Solusi · Ketuntasan*; TWK: *Jebakan Struktural & Kesesuaian Konsep*). Di tiap huruf `A..E`, cukup ambil frasa aksi kuncinya lalu putuskan seketika: **SIMPAN** atau **CORET** (sebutkan 1 prinsip yang dilanggar), hingga alami menyisakan **2 kandidat**.
     - **`S5` — Tahap 3: Adu 2 Kandidat Finalis dengan Pohon Keputusan & Sumbu Diskriminator:** Akui dulu kenapa kandidat kalah (Poin 4 / pengecoh terkuat) terasa masuk akal, lalu pisahkan secara logis memakai **1 simpul `decision_tree_node` (`YA`/`TIDAK`)** + **`discriminator_axis`** / **Uji Inklusi** / **Tie-Breaker**.
     - **`S6` — Tahap 4: Pola Transfer ke Soal Baru (`Mnemonic` + Skor Lengkap di Papan):** Rangkum kaidah transfer + `mnemonic` + badge `Aturan Baku` (`HARD_RULE`) / `Tips Cepat` (`HEURISTIK_PEMATERI`), sementara skor lengkap `A–E` tampil tenang di sudut tiap kartu papan atas.

# KONTRAK GROUNDING KE REPO `botSKD` (ZERO HALLUCINATION)
1. Baca item JSON persis dari `bank_soal/bank_twk_v1.json` atau `bank_soal/bank_tkp_v1.json`.
   - `stem`, `options[A..E]`, kunci/skor, `discriminator_axis`, `decision_tree_node`, `trap_tags`, `rule_confidence`, `grounding.primary_ref`, `grounding.citations`, dan `rationale` WAJIB cocok 100% dengan JSON asli.
2. Baca framework domain terkait:
   - **TWK:** `twk_skd_cpns_berasn/08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md` & `bank_soal_twk_dhedi_ghazali/01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md`.
   - **TKP:** `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md` & `bank_soal_dan_materi_tkp_berasn/01_PANDUAN_CORE_VALUES_DAN_STRATEGI_TKP.md`.
3. **Kepatuhan `bahasa-indonesia-plain` (`docs/SCHEMA_AND_RUBRIC.md` §4) pada `S3`–`S6`:**
   - Kalimat aktif, 1 ide per kalimat, maksimal **25 kata per kalimat**.
   - **Dilarang** memakai token terlarang: `vs` berdiri sendiri (ganti `dibandingkan` atau `melawan`), `info` (ganti `informasi`), `terkait` (ganti `soal`/`tentang`/`mengenai`), `mis.` (ganti `misalnya`), `yang mana`, `yaitu adalah`, `yg`, `dgn`, `utk`, `dll`, `dsb`.
   - **Nol `snake_case` di layar.**

# FORMAT OUTPUT WAJIB
1. **Audit Grounding Ringkas** (termasuk `theme_compass` sub tema dari §2.3)
2. **Naskah Voice Over Final (`S1`–`S6`, diawali narasi sub tema + baca `stem` utuh, ~95–110 detik pada ~150 wpm)**
3. **Blok `episode_spec.json` Valid (`schema_version: "3.3"`, Portrait `9:16` `1080×1920`)**
```

---

## 4. Sample Eksekusi Lengkap — 1 Soal Nyata (`TKP-PP-001`, Portrait `9:16` + Kompas 2 Lapis `v3.3`)

Sample di bawah diverifikasi **100% verbatim** terhadap `bank_soal/tkp_01_pelayanan_publik.json` dan `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`.

### 4.1 Audit Grounding Ringkas

| Field | Nilai Terverifikasi (`bank_soal/tkp_01_pelayanan_publik.json`) |
| :--- | :--- |
| **ID & Sub Tema** | `TKP-PP-001` · **TKP — Sub Tema: Pelayanan Publik** (*Prioritas Layanan Pelanggan*) |
| **Kompas Tetap Sub Tema (`TKP-PP`)** | **Ramah, patuh aturan dan tupoksi, verifikasi data dulu, layani tuntas sekarang.** *(Berorientasi Pelayanan)* |
| **Skor A–E** | **A = 5** · **C = 4** · **B = 3** · **D = 2** · **E = 1** |
| **Format & Safe Zone** | Portrait **`9:16` (`1080×1920`, `30fps`)** · Zona Atas `9%–57%` Papan Soal/Opsi Persisten · Zona Bawah `58%–83%` Panel Analisis (`right_safe_px: 140`) |
| **Rule Confidence** | `HARD_RULE` → Badge Layar: **`Aturan Baku`** |
| **Primary Ref & Sitasi** | `UU ASN No. 20 Tahun 2023; BerAKHLAK (Berorientasi Pelayanan)` · `[V025 \| 2023 \| 03:32]`, `[V025 \| 2023 \| 04:33]` |

---

### 4.2 Naskah Voice Over Final (Pacing Segar `~150 wpm` — Total `104 Detik / 1 Menit 44 Detik`)

| Fase & Scene | Timecode | Durasi | Naskah VO (Sub Tema + `stem` Utuh → Jeda Opsi → Kompas 2 Lapis → *Scan* `A→E` → Duel) | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:19` | `19s` | *"Soal TKP, sub tema Pelayanan Publik. [0.3s] Anda bertugas sebagai petugas loket pelayanan terpadu yang sedang merekap laporan harian yang tenggatnya masih akhir pekan. Tiba-tiba seorang warga datang ke meja Anda dengan wajah kecewa karena berkas permohonannya tertunda sejak pagi. Bagaimana sikap Anda menghadapi situasi tersebut? [0.4s]"* | 45 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:19–00:31` | `12s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik. [4.0s]"* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:31–00:46` | `15s` | *"Kunci arah Pelayanan Publik selalu sama: ramah, patuh tupoksi, dan layani tuntas sekarang. Di soal ini, peranmu petugas loket, laporan masih akhir pekan, sementara warga sudah menunggu. Jadi target kita jelas: tangani keluhan warga langsung sekarang tanpa menunda. [0.4s]"* | 38 |
| **Fase 2 · S4. Tahap 2: *Scan* Sekali Jalan `A → E`** | `00:46–01:09` | `23s` | *"Sekarang sapu berurutan dari A sampai E satu kali jalan dengan Tiga Saringan: Aturan, Solusi, dan Ketuntasan. Opsi A langsung melayani tuntas—simpan dulu. Opsi B melempar ke rekan yang sama sibuk—gagal solusi, coret. Opsi C berniat melayani setelah rekap beres—simpan sebagai pembanding. Opsi D hanya menyuruh menunggu tanpa kepastian—pasif, coret. Opsi E menolak dengan nada datar di jam kerja—gagal aturan layanan, coret. [0.4s]"* | 62 |
| **Fase 2 · S5. Tahap 3: Duel Finalis `A` dibandingkan `C`** | `01:09–01:33` | `24s` | *"Dari satu kali sapuan, otomatis tersisa A dan C. Banyak peserta ragu karena C terasa tertib membereskan administrasi dulu. Uji dengan Klaster Satu Q4: apakah keluhan ini di luar kewenangan loketmu? Tidak. Lalu bandingkan sumbu urgensinya: rekap masih akhir pekan, sedangkan warga sudah di depan meja. Menunda kebutuhan mendesak demi tugas longgar menurunkan C ke Poin 4, sementara A menuntaskan keluhan sekarang: Poin 5. [0.4s]"* | 64 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:33–01:44` | `11s` | *"Bawa kompas Pelayanan Publik ini ke soal lain: jaga tupoksi dan dahulukan yang mendesak. Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang. [1.0s]"* | 24 |

*(Total: **251 kata** di luar penanda jeda; tempo segar ~150 wpm + jeda mandiri 4 detik + jeda transisi → **~104 detik / 1 menit 44 detik**, cocok untuk TikTok, YouTube Shorts, dan Reels.)*

---

### 4.3 `episode_spec.json` Siap Render di Remotion (`schema_version: "3.3"`, Portrait `1080×1920`, `30fps`)

```json
{
  "schema_version": "3.3",
  "episode_id": "TKP-PP-001",
  "domain": "TKP",
  "subskill": "TKP-PP",
  "sub_theme_name": "Pelayanan Publik",
  "subskill_label": "TKP • Pelayanan Publik",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 104,
    "platform_targets": ["tiktok", "youtube_shorts", "instagram_reels"],
    "layout": "portrait_stacked_persistent_study_board",
    "safe_zones_px": {
      "top_margin": 170,
      "bottom_margin": 325,
      "left_padding": 48,
      "right_padding_board": 48,
      "right_padding_lower_panel": 140
    },
    "zones_pct": {
      "persistent_board_top": [9, 57],
      "analysis_panel_bottom": [58, 83]
    }
  },
  "pacing": {
    "speech_rate_wpm": 150,
    "announce_sub_theme": true,
    "read_stem_verbatim": true,
    "read_options_aloud": false,
    "think_pause_sec": 4.0,
    "stage_gap_sec": 0.4
  },
  "motion_policy": {
    "mode": "minimal_explanatory_only",
    "allowed_tools": [
      "SOFT_HIGHLIGHT",
      "DIM_AND_TAG",
      "FOCUS_OUTLINE",
      "CROSSFADE_PANEL"
    ],
    "transition_duration_sec": 0.3,
    "disable_decorative_effects": true
  },
  "theme": {
    "preset": "paper_light",
    "canvas_bg": "#F8F7F4",
    "surface_card": "#FFFFFF",
    "border_subtle": "#E5E2DA",
    "ink_primary": "#1F2937",
    "ink_muted": "#6B7280",
    "highlight_soft": "#FEF3C7",
    "accent_context": "#1E3A5F",
    "accent_win": "#059669",
    "accent_near_miss": "#D97706",
    "accent_dim_tag": "#991B1B"
  },
  "typography_portrait_px": {
    "badge_sub_theme": 22,
    "stem_text": 29,
    "option_text": 24,
    "panel_heading": 28,
    "panel_body": 25
  },
  "audio": {
    "vo_file": "audio/TKP-PP-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TKP-PP-001_words.json",
    "bgm_track": null,
    "sfx_policy": "silent_or_soft_countdown_tick_only"
  },
  "grounding": {
    "theme_compass": "Ramah, patuh aturan dan tupoksi, verifikasi data dulu, layani tuntas sekarang.",
    "dominant_value": "Berorientasi Pelayanan",
    "discriminator_axis": "Sumbu 3 (Batas Peran, Kewenangan & Jalur Resmi) & Sumbu 4 (Urgensi)",
    "decision_tree_node": "Klaster 1 Q4",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "UU ASN No. 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan)",
    "citations": ["[V025 | 2023 | 03:32]", "[V025 | 2023 | 04:33]"]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TKP • Sub Tema: Pelayanan Publik",
    "stem": "Anda bertugas sebagai petugas loket pelayanan terpadu yang sedang merekap laporan harian yang tenggatnya masih akhir pekan. Tiba-tiba seorang warga datang ke meja Anda dengan wajah kecewa karena berkas permohonannya tertunda sejak pagi. Bagaimana sikap Anda menghadapi situasi tersebut?",
    "options": [
      {
        "key": "A",
        "text": "Menghentikan sejenak rekapitulasi laporan harian, menyapa warga dengan ramah, dan langsung melayani keluhan berkasnya sampai tuntas.",
        "score": 5
      },
      {
        "key": "B",
        "text": "Meminta bantuan rekan loket sebelah yang sama-sama sibuk agar mau menangani keluhan warga tersebut sementara waktu.",
        "score": 3
      },
      {
        "key": "C",
        "text": "Menyelesaikan rekapitulasi laporan harian terlebih dahulu supaya seluruh pekerjaan administrasi meja loket beres sebelum menerima aduan.",
        "score": 4
      },
      {
        "key": "D",
        "text": "Menyarankan warga untuk menunggu di ruang tunggu sambil mengisi buku tamu karena petugas loket sedang fokus menyusun laporan.",
        "score": 2
      },
      {
        "key": "E",
        "text": "Menyampaikan dengan nada datar bahwa seluruh antrean aduan baru dibuka kembali setelah jam istirahat siang selesai.",
        "score": 1
      }
    ]
  },
  "scenes": [
    {
      "id": "S1",
      "phase": "soal_dan_opsi",
      "type": "read_stem",
      "start_sec": 0.0,
      "end_sec": 19.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TKP, sub tema Pelayanan Publik. Anda bertugas sebagai petugas loket pelayanan terpadu yang sedang merekap laporan harian yang tenggatnya masih akhir pekan. Tiba-tiba seorang warga datang ke meja Anda dengan wajah kecewa karena berkas permohonannya tertunda sejak pagi. Bagaimana sikap Anda menghadapi situasi tersebut?",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TKP • Pelayanan Publik",
        "body": "Simak kasus soal secara utuh terlebih dahulu."
      }
    },
    {
      "id": "S2",
      "phase": "soal_dan_opsi",
      "type": "show_options_pause",
      "start_sec": 19.0,
      "end_sec": 31.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": { "status": "neutral" },
          "B": { "status": "neutral" },
          "C": { "status": "neutral" },
          "D": { "status": "neutral" },
          "E": { "status": "neutral" }
        }
      },
      "analysis_panel": {
        "heading": "Pilih Jawabanmu (A–E)",
        "body": "Jeda video bila perlu waktu membaca lebih lama.",
        "countdown_sec": 4,
        "countdown_start_sec": 27.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 31.0,
      "end_sec": 46.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci arah Pelayanan Publik selalu sama: ramah, patuh tupoksi, dan layani tuntas sekarang. Di soal ini, peranmu petugas loket, laporan masih akhir pekan, sementara warga sudah menunggu. Jadi target kita jelas: tangani keluhan warga langsung sekarang tanpa menunda.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          { "phrase": "petugas loket pelayanan terpadu", "trigger_word": "petugas" },
          { "phrase": "tenggatnya masih akhir pekan", "trigger_word": "akhir" },
          { "phrase": "berkas permohonannya tertunda sejak pagi", "trigger_word": "menunggu" }
        ],
        "option_states": {
          "A": { "status": "neutral" },
          "B": { "status": "neutral" },
          "C": { "status": "neutral" },
          "D": { "status": "neutral" },
          "E": { "status": "neutral" }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 1 • Kompas Pelayanan Publik",
        "theme_compass": "Kunci Arah: Ramah, patuh tupoksi, verifikasi data, layani tuntas sekarang.",
        "question_signals": [
          { "label": "Peran", "value": "Petugas loket → tangani sendiri" },
          { "label": "Urgensi", "value": "Warga sekarang > rekap akhir pekan" }
        ],
        "action_target": "Target: Tangani keluhan warga langsung sekarang tanpa menunda."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 46.0,
      "end_sec": 69.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang sapu berurutan dari A sampai E satu kali jalan dengan Tiga Saringan: Aturan, Solusi, dan Ketuntasan. Opsi A langsung melayani tuntas—simpan dulu. Opsi B melempar ke rekan yang sama sibuk—gagal solusi, coret. Opsi C berniat melayani setelah rekap beres—simpan sebagai pembanding. Opsi D hanya menyuruh menunggu tanpa kepastian—pasif, coret. Opsi E menolak dengan nada datar di jam kerja—gagal aturan layanan, coret.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "scan_order": ["A", "B", "C", "D", "E"],
        "stem_highlights": [
          { "phrase": "petugas loket pelayanan terpadu" }
        ],
        "option_states": {
          "A": { "status": "keep_candidate", "tag": "Simpan • Kandidat", "trigger_word": "Opsi A" },
          "B": { "status": "dimmed", "tag": "Coret • Lempar tugas", "trigger_word": "Opsi B" },
          "C": { "status": "keep_candidate", "tag": "Simpan • Pembanding", "trigger_word": "Opsi C" },
          "D": { "status": "dimmed", "tag": "Coret • Pasif menunda", "trigger_word": "Opsi D" },
          "E": { "status": "dimmed", "tag": "Coret • Tolak layanan", "trigger_word": "Opsi E" }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Sapu Sekali Jalan (A → E)",
        "lens": "Lensa: Aturan • Solusi • Ketuntasan",
        "triage_log": [
          { "key": "A", "decision": "SIMPAN", "note": "Langsung layani tuntas" },
          { "key": "B", "decision": "CORET", "note": "Lempar tugas ke rekan sibuk" },
          { "key": "C", "decision": "SIMPAN", "note": "Berniat layani, cek urutan" },
          { "key": "D", "decision": "CORET", "note": "Menunggu tanpa kepastian" },
          { "key": "E", "decision": "CORET", "note": "Menolak di jam kerja aktif" }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 69.0,
      "end_sec": 93.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Dari satu kali sapuan, otomatis tersisa A dan C. Banyak peserta ragu karena C terasa tertib membereskan administrasi dulu. Uji dengan Klaster Satu Q4: apakah keluhan ini di luar kewenangan loketmu? Tidak. Lalu bandingkan sumbu urgensinya: rekap masih akhir pekan, sedangkan warga sudah di depan meja. Menunda kebutuhan mendesak demi tugas longgar menurunkan C ke Poin 4, sementara A menuntaskan keluhan sekarang: Poin 5.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          { "phrase": "tenggatnya masih akhir pekan" }
        ],
        "option_states": {
          "A": { "status": "focus_win", "tag": "Poin 5 • Optimal", "trigger_word": "Poin 5" },
          "B": { "status": "dimmed", "tag": "Coret" },
          "C": { "status": "focus_near_miss", "tag": "Poin 4 • Urutan keliru", "trigger_word": "Poin 4" },
          "D": { "status": "dimmed", "tag": "Coret" },
          "E": { "status": "dimmed", "tag": "Coret" }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 3 • Adu 2 Finalis (A & C)",
        "node_code": "Klaster 1 Q4",
        "question": "Di luar kewenangan loket atau tutup?",
        "selected_branch": "TIDAK → Layani tuntas sekarang",
        "trap_validation": "C terasa tertib, tetapi menunda warga yang mendesak demi rekap akhir pekan.",
        "winner_diff": "A langsung bertindak nyata menuntaskan keluhan sekarang sesuai tupoksi."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 93.0,
      "end_sec": 104.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Bawa kompas Pelayanan Publik ini ke soal lain: jaga tupoksi dan dahulukan yang mendesak. Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": { "status": "focus_win", "tag": "Poin 5 • Kunci" },
          "B": { "status": "dimmed", "tag": "Poin 3" },
          "C": { "status": "focus_near_miss", "tag": "Poin 4" },
          "D": { "status": "dimmed", "tag": "Poin 2" },
          "E": { "status": "dimmed", "tag": "Poin 1" }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 4 • Pola Pelayanan Publik",
        "winner": "Kunci: Opsi A (Poin 5)",
        "mnemonic": "Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "UU ASN No. 20/2023 • BerAKHLAK (Berorientasi Pelayanan)"
      }
    }
  ]
}
```
