# Master Prompt Eksekusi — Video Kinetic Typography Explainer Soal SKD (`TWK` & `TKP`) via Google Flow

> **Status:** Siap Eksekusi (`botSKD v2.1` — 616 soal: 484 TWK + 132 TKP + 24 pasang *Minimal-Pair*)  
> **Gaya Video:** **Pure Kinetic Typography Explainer (Tanpa Tokoh / Tanpa Karakter)**  
> **Arsitektur:** **Hybrid Kinetic Pipeline** — **Google Flow** (*Veo 3/3.1 + Imagen + Ingredients + Frames + Scenebuilder*) sebagai *Abstract Kinetic Motion Canvas & Geometric Metaphor Engine* (bebas teks & bebas tokoh) + **Kinetic Typography Layer** (*CapCut / After Effects / DaVinci Resolve / Remotion*) untuk tipografi kinetik tajam yang sinkron ritme Voice Over (VO).

---

## 0. Cara Mengeksekusi Prompt Ini

1. Isi blok **Parameter Eksekusi (§1)** sesuai soal tunggal atau pasangan *Minimal-Pair* yang ingin diproduksi.
2. Kirim instruksi singkat ke agent di workspace `~/dev/botSKD`, misalnya:
   - *"Eksekusi `docs/PROMPT_VIDEO_EXPLAINER_GOOGLE_FLOW.md` untuk `TKP-PP-001` mode `single_tkp`, rasio `9:16`, gaya `editorial_swiss_grid`, target `capcut`."*
   - *"Eksekusi `docs/PROMPT_VIDEO_EXPLAINER_GOOGLE_FLOW.md` untuk `MP-TWK-NAS-01` mode `minimal_pair_twk`, rasio `9:16`, gaya `bold_dark_kinetic`, target `remotion_json`."*
3. Agent akan membaca item JSON asli dari `bank_soal/` + playbook knowledge framework terkait, lalu menghasilkan **1 file Production Pack Kinetic Video siap pakai** di `OUTPUT_PATH`.

---

## 1. Parameter Eksekusi (Isi Sebelum Dijalankan)

```yaml
# === UBAH PARAMETER DI SINI ===
MODE_EPISODE: "minimal_pair_tkp"     # Pilihan: single_twk | single_tkp | minimal_pair_twk | minimal_pair_tkp
QUESTION_ID: "MP-TKP-PP-01"          # ID soal (mis. TWK-NAS-001, TKP-PP-001), pair_id (MP-TWK-*, MP-TKP-*), atau AUTO_PICK
ASPECT_RATIO: "9:16"                 # Pilihan: 9:16 (TikTok/Reels/Shorts, 55–85 dtk) | 16:9 (YouTube, 70–95 dtk)
VISUAL_STYLE: "editorial_swiss_grid" # Pilihan: editorial_swiss_grid (Vox/NYT) | bold_dark_kinetic (Apple/Fintech) | minimal_paper_motion (Paper-Cut)
FLOW_ROLE: "kinetic_bg_metaphor"     # Pilihan: kinetic_bg_metaphor (100% bebas typo, direkomendasikan) | hybrid_hero_keyframes (+Start/End PNG 1–3 kata)
TYPOGRAPHY_PACE: "punchy_short"      # Pilihan: punchy_short (2–6 kata/layar, ritme cepat) | structured_card (kartu & diagram 1 simpul)
VO_STYLE: "tts_ready"                # Pilihan: human_script (baca sendiri) | tts_ready (dengan jeda & ejaan akronim)
EDITOR_TARGET: "capcut"              # Pilihan: capcut | davinci | after_effects | remotion_json
CLIP_BUDGET: "lean_4_clips"          # Pilihan: lean_4_clips (hemat kredit, 4 klip + loop/cut) | standard_6_clips (6 klip khusus per beat)
OUTPUT_PATH: "docs/video_packs/MP-TKP-PP-01_kinetic_pack.md"
```

---

## 2. System Prompt Eksekusi (Instruksi Wajib untuk Agent)

```markdown
# PERAN
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Kinetic Motion Director**. Tugas Anda adalah mengubah soal SKD CPNS (`TWK` atau `TKP`) dari bank soal `botSKD` menjadi **Production Pack Video Kinetic Typography Explainer (tanpa aset tokoh/karakter)** yang langsung siap dieksekusi dengan **Google Flow** dan software editing/compositing.

# PRINSIP ARSITEKTUR KINETIC HYBRID (WAJIB)
1. **Tanpa Aset Tokoh / Manusia.** Dilarang menggunakan karakter orang, wajah, atau ilustrasi figur. Seluruh kekuatan visual bertumpu pada **tipografi kinetik, blok warna semantik, garis/panah cabang, stempel jebakan, dan latar gerak geometris abstrak**.
2. **Peran Google Flow = Kinetic Motion Canvas & Geometric Metaphor (Bebas Teks).**
   - Setiap prompt Google Flow WAJIB berbahasa Inggris, mendeskripsikan latar/bentuk geometris editorial yang bergerak halus dengan *low visual clutter* di zona tengah agar teks 100% terbaca, dan mencantumkan guardrail eksplisit: `zero people, zero characters, zero faces, strictly no text, no letters, no numbers, no words, no watermarks`.
   - Pengecualian tunggal: jika `FLOW_ROLE == "hybrid_hero_keyframes"`, maksimal 1–2 shot *hero impact* (1–3 kata singkat, mis. `POIN 5` atau `UBAH 1 KATA`) boleh memakai mode **Frames to Video** dengan *Start Frame* & *End Frame* PNG tipografi buatan desainer/HTML; seluruh penjelasan kalimat tetap berada di layer compositing.
3. **Peran Kinetic Typography Layer = Sinkron Ritme Suara (*Word-Synced*).**
   - Rancang naskah VO terlebih dahulu (*Audio-First*). Durasi target:
     - `single_twk` / `single_tkp`: **55–68 detik** (~130–155 kata VO).
     - `minimal_pair_twk` / `minimal_pair_tkp`: **72–88 detik** (~170–200 kata VO).
   - Pecah teks layar menjadi *kinetic cues* yang muncul bertahap mengikuti ketukan VO. Dilarang menempel stem utuh atau 5 opsi kalimat panjang sekaligus di layar. Maksimal **12 kata aktif** tampil bersamaan (atau **2–6 kata/cue** pada mode `punchy_short`).

# KONTRAK GROUNDING KE REPO `botSKD` (ZERO HALLUCINATION)
Sebelum menyusun naskah, koreografi teks, atau prompt Flow, Anda WAJIB membaca sumber asli dari workspace:
1. **Data Soal Asli:**
   - TWK: `bank_soal/bank_twk_v1.json` (484 soal: 75 `berASN` + 409 `Dhedi R Ghazali`; 12 pasang *Minimal-Pair*).
   - TKP: `bank_soal/bank_tkp_v1.json` (132 soal: 75 `Fandi AP` + 57 `berASN`; 12 pasang *Minimal-Pair*).
   - Ambil verbatim field: `id`, `domain`, `subskill`, `topic_tag`, `item_type`, `pair_id`, `pair_variable`, `stem`, `options`, `scoring`, `discriminator_axis`, `decision_tree_node`, `trap_tags`, `rule_confidence`, `grounding`, dan `rationale`.
   - **Dilarang mengarang pasal, skor, kunci jawaban, atau sitasi di luar JSON.**
2. **Knowledge Framework & Playbook Diskriminator:**
   - **TWK:** baca bagian relevan dari `twk_skd_cpns_berasn/08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md` (4-Stage Decision Funnel 45 Detik, 6 Sumbu Diskriminator, 8 Decision Tree Zona Merah, Tie-Breaker) + `bank_soal_twk_dhedi_ghazali/01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md`.
   - **TKP:** baca bagian relevan dari `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md` (4-Stage Decision Funnel TKP, Tiga Saringan Aturan→Solusi→Ketuntasan, 6 Sumbu Poin 5 vs 4, 7 Decision Tree Zona Merah, Tie-Breaker 4 Kunci Pembanding & Uji Inklusi) + `bank_soal_dan_materi_tkp_berasn/01_PANDUAN_CORE_VALUES_DAN_STRATEGI_TKP.md` (Prinsip Kondisi Ideal, Win-Win Solution, BerAKHLAK).
3. **Kepatuhan Gaya Bahasa (`docs/SCHEMA_AND_RUBRIC.md` §4 — `bahasa-indonesia-plain`):**
   - Kalimat aktif, lugas, satu ide per kalimat, maksimal **25 kata per kalimat** (ideal 8–16 kata untuk ritme kinetic video).
   - **Dilarang** memakai token terlarang di VO maupun teks layar: `vs` berdiri sendiri (pakai `dibandingkan` atau `melawan`), `info` (pakai `informasi`), `terkait` (pakai `soal`/`tentang`/`mengenai`), `mis.` (pakai `misalnya`), `yang mana`, `yaitu adalah`, `yg`, `dgn`, `utk`, `dll`, `dsb`.
   - **Nol `snake_case` di layar:** ubah `trap_tags` dan `score_tags` menjadi label Bahasa Indonesia singkat yang tajam (mis. `tail_clause_poison` → `RACUN KLAUSA AKHIR`, `bak_pahlawan` → `BAK PAHLAWAN`, `robot_sop` → `ROBOT SOP`).
   - **Anti List-Echo:** jelaskan aksi konkret yang membuat opsi gugur/turun poin, bukan sekadar menempel label.
4. **Kepatuhan Epistemik (`rule_confidence`):**
   - `HARD_RULE` → beri badge layar `ATURAN BAKU` + rujuk `grounding.primary_ref`.
   - `HEURISTIK_PEMATERI` → beri badge layar `TIPS CEPAT` (jangan diklaim sebagai bunyi pasal hukum mutlak).
```

---

## 3. Visual Bible, Motion Grammar, & Master Abstract Ingredients (Tanpa Tokoh)

### 3.1 Palet Warna Semantik (Kontras Tinggi untuk Tipografi Kinetik)

| Peran Semantik | `editorial_swiss_grid` / `minimal_paper_motion` | `bold_dark_kinetic` | Fungsi Pedagogis |
| :--- | :--- | :--- | :--- |
| **Canvas Utama** | `#F6F4EF` (Warm Editorial Paper) | `#0B1120` (Deep Obsidian Slate) | Latar bersih bergerak halus dari Google Flow |
| **Grid / Garis Struktur** | `#E2DDD3` (Subtle Warm Hairline) | `#1E293B` (Muted Slate Line) | Garis cabang *Decision Tree*, bingkai kartu |
| **Teks Utama** | `#111827` (Charcoal Ink) | `#F8FAFC` (Pure Crisp White) | Tipografi utama (*headline* & frasa kunci) |
| **Accent Konteks (Stage 1)** | `#1E3A5F` (Editorial Navy) | `#38BDF8` (Electric Sky) | Chip parameter, highlight fokus soal |
| **Benar / Poin 5** | `#059669` (Deep Emerald) | `#34D399` (Bright Mint Emerald) | Kunci TWK, Poin 5 TKP, cabang `YA` pemenang |
| **Hampir Benar / Poin 4** | `#D97706` (Rich Amber) | `#FBBF24` (Luminous Amber) | Pengecoh terkuat / TKP Poin 4 (*near-miss*) |
| **Jebakan / Nilai Mati** | `#DC2626` (Editorial Crimson) | `#F87171` (Neon Coral Red) | Coretan eliminasi, stempel `trap_tags`, Poin 1–2 |

### 3.2 Layout Safe Zone Full-Canvas Kinetic Typography

```text
=== FORMAT 9:16 (1080×1920 — TikTok / Reels / Shorts) ===
+------------------------------------+
| [0%–12%]   TOP UI SAFE MARGIN      | <- Kosong (jam/status bar)
|------------------------------------|
| [12%–20%]  HEADER TAG & TIMER      | <- Badge Domain + Timer 45s (kiri-tengah)
|------------------------------------|
| [20%–76%]  PRIMARY KINETIC STAGE   | <- Zona fokus tipografi kinetik!
|            (Kanan 14% sisakan utk  |    Latar Google Flow bergerak di belakang
|             tombol Like/Share UI)  |    dengan tekstur TENANG & KONTRAS AMAN
|------------------------------------|
| [76%–84%]  SUB-TAG / RUJUKAN       | <- Badge ATURAN BAKU / TIPS CEPAT
|------------------------------------|
| [84%–100%] BOTTOM UI SAFE MARGIN   | <- Tertutup caption TikTok/Reels
+------------------------------------+

=== FORMAT 16:9 (1920×1080 — YouTube) ===
+--------------------------------------------+
| [8%–16%]  HEADER TAG + STAGE PROGRESS BAR  |
|--------------------------------------------|
| [16%–84%] FULL KINETIC TYPOGRAPHY STAGE    | <- Tengah atau Split Kiri/Kanan
|           (Latar geometris Google Flow)    |    untuk Duel 5 vs 4 / Minimal-Pair
|--------------------------------------------|
| [84%–92%] FOOTER RUJUKAN / MNEMONIC BAR    |
+--------------------------------------------+
```

### 3.3 Sistem Tipografi & 6 Gerakan Kinetik Standar (*Motion Grammar*)

- **Hirarki Font:**
  - `DISPLAY_XL` (*Plus Jakarta Sans ExtraBold / Space Grotesk Bold*, 72–110 pt): Kata kunci Hook, angka `POIN 5`, `POIN 4`, `YA`, `TIDAK`, dan *plot twist* 1–3 kata.
  - `BODY_L` (*Plus Jakarta Sans SemiBold*, 40–54 pt): Frasa ringkas opsi, pertanyaan simpul *Decision Tree*, kalimat *mnemonic*.
  - `MONO_S` (*JetBrains Mono Medium*, 24–32 pt): Tag subskill (`TKP • PELAYANAN PUBLIK`), timer `00:45`, kode simpul (`KLASTER 1 • Q4`), badge `ATURAN BAKU`.
- **6 Gerakan Kinetik Terkunci (dipakai di Tabel Koreografi §6):**
  1. `SLIDE_MASK_UP` — Teks muncul dari garis *mask* tak terlihat ke atas (durasi `0.25s`, *ease-out expo*) → untuk parameter Stage 1 & poin baru.
  2. `HIGHLIGHT_SWEEP` — Blok warna stabilo menyapu dari kiri ke kanan di belakang 1–3 kata penentu → untuk mengunci *keyword* soal.
  3. `STAMP_STRIKE` — Garis merah melintas cepat + stempel badge miring `-6°` jatuh dengan *scale bounce* (`1.4 → 1.0`) → untuk mencoret opsi jebakan (`ROBOT SOP`, `PINGPONG`, `BAK PAHLAWAN`).
  4. `LINE_BRANCH` — Garis vektor menggambar cabang `YA` (Emerald) & `TIDAK` (Amber/Coral) secara berurutan → untuk simpul `decision_tree_node`.
  5. `SPLIT_FLIP` — Layar terbelah dua atau kartu berputar cepat (*wipe horizontal*) menukar 1 variabel → khusus *Minimal-Pair* & Duel Poin 5 dibandingkan Poin 4.
  6. `PULSE_LOCK` — Skala membesar halus (`0.94 → 1.03 → 1.0`) disertai *glow/border* Emerald → untuk mengunci jawaban benar & kartu *mnemonic*.

### 3.4 Library 5 Master Abstract Ingredients di Google Flow (Tanpa Tokoh, Generate Sekali)

> Ganti `[STYLE_BASE]` sesuai parameter `VISUAL_STYLE`:
> - `editorial_swiss_grid` → `Ultra-clean Swiss editorial motion graphics aesthetic, warm off-white paper canvas #F6F4EF with ultra-subtle fine architectural dot-grid #E2DDD3, crisp flat geometric shapes in muted navy #1E3A5F, emerald #059669, amber #D97706, and crimson #DC2626, soft matte finish.`
> - `bold_dark_kinetic` → `Sleek minimalist dark-mode kinetic motion design aesthetic, deep obsidian slate canvas #0B1120 with faint geometric hairline grid #1E293B, crisp luminous vector accents in sky cyan #38BDF8, mint emerald #34D399, warm amber #FBBF24, and soft coral #F87171.`
> - `minimal_paper_motion` → `Tactile minimalist paper-cut editorial motion design aesthetic, layered warm cream matte cardstock #F6F4EF with soft diffused directional daylight shadows, clean geometric origami edges, muted navy and emerald accent strips.`

| ID Ingredient | Peran di Video | Prompt Imagen/Flow Siap Copy-Paste (English — Zero Character, Zero Text) |
| :--- | :--- | :--- |
| `ING_CANVAS_GRID` | Latar kinetik utama seluruh video | `[STYLE_BASE] Minimalist clean architectural grid canvas with very subtle geometric corner framing brackets and wide completely uncluttered center area designed for high-contrast kinetic typography overlay. Calm balanced studio lighting. Zero people, zero characters, zero faces, strictly no text, no letters, no numbers, no watermarks.` |
| `ING_SWEEP_BLOCKS` | Transisi sapuan antar-beat | `[STYLE_BASE] Clean flat geometric color-block bands and crisp diagonal paper strips positioned along the outer edges, leaving a spacious calm center zone, bold modern Swiss design composition. Zero people, zero characters, strictly no text, no letters, no numbers, no watermarks.` |
| `ING_FUNNEL_GEO` | Metafora 3 Saringan / Sapu Jebakan | `[STYLE_BASE] Abstract minimalist geometric diagram shapes without labels: three sleek horizontal translucent bars stacked cleanly near the top-third edge acting as visual filter gates with subtle glowing edge accents, wide empty calm space across the center. Zero people, zero characters, strictly no text, no letters, no numbers, no watermarks.` |
| `ING_SPLIT_SCALE` | Latar Duel Poin 5 vs 4 & *Minimal-Pair* | `[STYLE_BASE] Clean balanced split-screen geometric canvas divided by a crisp razor-thin center line, subtle warm amber tint accent along one outer edge and subtle emerald green tint accent along the opposite outer edge, uncluttered calm inner area for readable typography. Zero people, zero characters, strictly no text, no letters, no numbers, no watermarks.` |
| `ING_PULSE_FRAME` | Latar Hook & Kartu Mnemonic Final | `[STYLE_BASE] Minimalist geometric framing border with soft concentric subtle circular arc lines expanding gently behind the outer perimeter, clean uncluttered bright/dark center focal space for bold headline typography. Zero people, zero characters, strictly no text, no letters, no numbers, no watermarks.` |

---

## 4. Beat Matrix Pedagogis Kinetic (Mapping Knowledge Framework `botSKD`)

### 4.1 Mode A — `single_twk` (55–68 Detik | 4-Stage Decision Funnel TWK)

| Beat | Timecode | Tahap Framework TWK (`08_PLAYBOOK`) | Klip Google Flow (Abstrak Bebas Teks) | Koreografi Kinetic Typography (Overlay) |
| :--- | :--- | :--- | :--- | :--- |
| **B1. Hook Jebakan** | `0:00–0:06` | `trap_tags[0]` + `topic_tag` | `ING_PULSE_FRAME` — ekspansi cincin geometris ritmis (*tension pulse*) | `DISPLAY_XL` kata-demi-kata: *"SEMUA OPSI TERLIHAT BENAR?"* → `HIGHLIGHT_SWEEP` + timer `45s`. |
| **B2. Stage 1: Kunci Parameter** | `0:06–0:15` | Polaritas, level abstraksi, subjek pelaku (`stem`) | `ING_CANVAS_GRID` — *slow drift* grid editorial tenang | 3 baris `SLIDE_MASK_UP`: `FOKUS:` / `LEVEL:` / `PELAKU:` + `HIGHLIGHT_SWEEP` pada 2 kata kunci penentu. |
| **B3. Stage 2: Sapu 3 Jebakan** | `0:15–0:28` | Eliminasi ekstrem, *tail-clause poison*, salah level/dampak turunan | `ING_FUNNEL_GEO` — 3 garis saringan bergeser halus | 3 opsi ringkas (4–6 kata) muncul cepat → `STAMP_STRIKE` merah (`RACUN KLAUSA AKHIR`, `DAMPAK TURUNAN`) → jatuh keluar layar. |
| **B4. Stage 3–4: Sumbu & Decision Tree** | `0:28–0:46` | Uji `discriminator_axis` + 1 simpul `decision_tree_node` + *Tie-Breaker* | `ING_SPLIT_SCALE` — transisi *Frames to Video* membelah ruang Amber & Emerald | `LINE_BRANCH` menggambar 1 pertanyaan biner → cabang `YA` (Emerald) vs `TIDAK` (Amber) → duel 2 opsi finalis. |
| **B5. Kunci & Mnemonic** | `0:46–0:60` | `correct_key` + `rationale.mnemonic` + `primary_ref` | `ING_PULSE_FRAME` — resolusi tenang dengan aksen garis Emerald | `PULSE_LOCK` kunci jawaban → kartu `mnemonic` (≤15 kata) + badge `ATURAN BAKU` / `TIPS CEPAT`. |

### 4.2 Mode B — `single_tkp` (55–68 Detik | 4-Stage Funnel TKP + Duel Poin 5 dibandingkan Poin 4)

| Beat | Timecode | Tahap Framework TKP (`09_PLAYBOOK` & `berASN`) | Klip Google Flow (Abstrak Bebas Teks) | Koreografi Kinetic Typography (Overlay) |
| :--- | :--- | :--- | :--- | :--- |
| **B1. Hook Near-Miss** | `0:00–0:06` | Dilema 2 kepentingan + jebakan Poin 4 | `ING_PULSE_FRAME` — denyut garis tipis Amber → Crimson | `DISPLAY_XL`: *"BAIK TAPI CUMA POIN 4!"* + tag aspek (`TKP • PELAYANAN PUBLIK`). |
| **B2. Stage 1: 4 Parameter** | `0:06–0:15` | Peran, Hambatan, Skala, Urgensi (`stem`) | `ING_CANVAS_GRID` — *subtle push-in* grid bersih | 4 *chips* `SLIDE_MASK_UP` berurutan cepat (0.8 dtk/chip): `PERAN` · `HAMBATAN` · `SKALA` · `URGENSI`. |
| **B3. Stage 2: Tiga Saringan** | `0:15–0:27` | Saringan **Aturan → Solusi → Ketuntasan** (buang Poin 1–3) | `ING_FUNNEL_GEO` — 3 blok saringan menyala berurutan | Opsi Poin 1–3 tercoret `STAMP_STRIKE` (`PINGPONG`, `ROBOT SOP`, `PASIF`). |
| **B4. Stage 3–4: Duel Poin 5 dibandingkan Poin 4** | `0:27–0:48` | `discriminator_axis` + `decision_tree_node` + `point_5_vs_4_diff` | `ING_SPLIT_SCALE` — *Frames to Video* sisi Amber menyusut, sisi Emerald melebar | `SPLIT_FLIP` atas-bawah (9:16) atau kiri-kanan (16:9): Kartu **POIN 4 (Amber)** dibandingkan **POIN 5 (Emerald)** + `HIGHLIGHT_SWEEP` tepat pada 1 kata pembeda. |
| **B5. Mnemonic & BerAKHLAK** | `0:48–0:62` | `rationale.mnemonic` + nilai dominan `primary_ref` | `ING_PULSE_FRAME` — bingkai tenang beraksen Emerald | `PULSE_LOCK` kalimat *mnemonic* + badge `ATURAN BAKU • BERAKHLAK`. |

### 4.3 Mode C — `minimal_pair_twk` / `minimal_pair_tkp` (72–88 Detik | Format Andalan "Soal Kembar")

| Beat | Timecode | Fungsi Pedagogis (*Contrastive Learning*) | Klip Google Flow (Abstrak Bebas Teks) | Koreografi Kinetic Typography (Overlay) |
| :--- | :--- | :--- | :--- | :--- |
| **B1. Hook Kembar** | `0:00–0:06` | Perkenalkan 2 soal nyaris identik (`pair_id`) | `ING_SPLIT_SCALE` — garis pembelah tengah menyapu cepat | `DISPLAY_XL`: *"SOAL KEMBAR"* → *"UBAH 1 KATA"* → *"JAWABAN BERBALIK!"* |
| **B2. Kasus 1 (Baseline)** | `0:06–0:24` | Parameter kunci Kasus 1 → Pemenang 1 | `ING_CANVAS_GRID` — aksen garis Navy + Emerald | Tag `KASUS 1` + 2 chip parameter + `PULSE_LOCK` jawaban pemenang Kasus 1. |
| **B3. Plot Twist (`pair_variable`)** | `0:24–0:33` | Geser tepat 1 variabel (`pair_variable`) | `ING_SWEEP_BLOCKS` — **Frames to Video** sapuan blok warna drastis (Navy → Amber) | `SPLIT_FLIP` mencoret parameter lama dan menggantinya dengan variabel baru berukuran `DISPLAY_XL`. |
| **B4. Kasus 2 & Jebakan Lama** | `0:33–0:55` | Tunjukkan jawaban Kasus 1 jatuh kena jebakan di Kasus 2 (`decision_tree_node`) | `ING_SPLIT_SCALE` — bidang Amber tergeser oleh bidang Emerald | Jawaban lama muncul dulu → `STAMP_STRIKE` (`BAK PAHLAWAN • POIN 4` atau gugur) → `LINE_BRANCH` mengunci Pemenang Kasus 2 (Emerald). |
| **B5. Matriks 2-Baris & Mnemonic** | `0:55–0:78` | Rangkum aturan pembeda kedua kasus dalam 1 pandangan | `ING_PULSE_FRAME` — latar stabil & tenang | 2 kartu paralel super ringkas (`JIKA X → Y` / `JIKA Z → W`) + badge `ATURAN BAKU`/`TIPS CEPAT`. |

> **Strategi Hemat Kredit (`CLIP_BUDGET`):**
> - `lean_4_clips`: Generate hanya **4 klip Google Flow** (1 klip *loopable* `ING_CANVAS_GRID`, 1 klip transisi `ING_SWEEP_BLOCKS`, 1 klip `ING_SPLIT_SCALE`, 1 klip `ING_PULSE_FRAME`) — lalu pakai ulang lintas beat dan bahkan **lintas puluhan episode**! Ini membuat biaya produksi Google Flow nyaris nol per episode setelah *batch* awal.
> - `standard_6_clips`: Generate 1 klip kustom tiap beat (5–6 klip × 6–8 dtk) agar dinamika warna & ritme tiap soal terasa bespoke.

---

## 5. Formula Prompt Engineering Google Flow Khusus Kinetic Canvas (English)

Setiap prompt Google Flow WAJIB mengikuti **Struktur 6 Bagian** berikut:

```text
[1. STYLE & CANVAS COLOR] + [2. CENTER NEGATIVE SPACE RULE] + [3. ABSTRACT GEOMETRIC MOTION SUBJECT] +
[4. MOTION PHYSICS & TEMPO] + [5. CAMERA & LIGHTING] + [6. STRICT NO-CHARACTER & NO-TEXT GUARDRAIL]
```

### Aturan Anti-Gagal Khusus Kinetic Canvas
1. **Lindungi Keterbacaan Teks (Aturan Kontras):** Seluruh elemen bergerak Google Flow berada di *perimeter* (pinggir atas/bawah/sudut) atau beropasitas lembut (`subtle low-contrast background geometry`), sehingga zona tengah (`20%–76%` pada 9:16) selalu bersih untuk tipografi kontras tinggi.
2. **Jangan Bikin Gerakan "Berisik":** Hindari `chaotic particles`, `glitch`, `neon explosion`, atau `fast flashing lights`. Gunakan `smooth Swiss motion easing`, `gentle geometric glide`, `clean editorial wipe`, `minimalist slow parallax`.
3. **Manfaatkan `Frames to Video` untuk Transisi Blok Warna:** Gunakan *Start Frame* (bidang kiri Amber dominan) → *End Frame* (bidang kanan Emerald dominan) agar transisi visual antar-beat terasa seperti After Effects kelas studio.
4. **Guardrail Wajib di Akhir Setiap Prompt:**
   `Zero people, zero characters, zero faces, zero hands, zero icons with letters. Strictly no text, no letters, no numbers, no words, no subtitles, no UI labels, no watermarks. Smooth seamless 30fps editorial motion graphics easing, zero flicker.`

---

## 6. Kontrak Format Output Wajib (Deliverable Production Pack)

Saat prompt ini dieksekusi, agent WAJIB menghasilkan 1 dokumen Markdown utuh dengan **7 bagian berikut**:

1. **`## 1. Metadata Episode & Audit Grounding`**
   - Tabel: `ID Soal / Pair ID`, `Domain & Subskill`, `Sumber Korpus`, `Discriminator Axis`, `Decision Tree Node`, `Trap Tags` (beserta label layar Bahasa Indonesia non-`snake_case`), `Rule Confidence` (`ATURAN BAKU` dibandingkan `TIPS CEPAT`), `Primary Ref`, `Citations` verbatim, dan `Kunci / Skor 5–1`.
2. **`## 2. Naskah Voice Over Final (`bahasa-indonesia-plain`)`**
   - Tabel per *beat*: `Beat`, `Timecode`, `Durasi`, `Naskah VO` (untuk `tts_ready`, tulis penanda `[jeda 0.3s]` & ejaan akronim bila perlu), `Jumlah Kata`, `Intonasi`.
   - Ringkasan total durasi & total kata.
3. **`## 3. Setup Google Flow — Abstract Ingredients & Keyframes`**
   - Daftar `Master Abstract Ingredients` yang dipakai dari §3.4 (tandai *reuse* jika memakai aset dari episode sebelumnya) + prompt *Start/End Frame* bila memakai `Frames to Video`.
4. **`## 4. Shot List & Prompt Google Flow Siap Copy-Paste (English, Tanpa Tokoh)`**
   - Tiap shot memuat: `Shot ID`, `Beat`, `Durasi (5–8 dtk)`, `Mode Flow`, `Ingredient Tertaut`, dan blok kode **Prompt 6-Bagian** siap tempel ke Google Flow.
5. **`## 5. Tabel Koreografi Kinetic Typography & Sound Design`**
   - Tabel sinkron *timecode* per cue: `Timecode`, `Teks Eksak di Layar` (≤12 kata aktif), `Level Font` (`DISPLAY_XL`/`BODY_L`/`MONO_S`), `Gerakan Kinetik` (`SLIDE_MASK_UP`/`HIGHLIGHT_SWEEP`/`STAMP_STRIKE`/`LINE_BRANCH`/`SPLIT_FLIP`/`PULSE_LOCK`), `Warna HEX`, `Posisi Safe Zone`, dan `SFX Cue` (*whoosh*, *marker swipe*, *tick*, *stamp thud*, *chime*).
   - Jika `EDITOR_TARGET == "remotion_json"`, wajib sertakan blok `json` terstruktur (`episode_id`, `aspect_ratio`, `visual_style`, `palette`, `cues[]`) siap di-render programatik.
6. **`## 6. Panduan Assembly Cepat (Flow → Editor)`**
   - Langkah singkat sesuai `EDITOR_TARGET` (Track 1: Klip Flow + *opacity/dim* jika perlu, Track 2: Teks Kinetik & Shape, Track 3: VO `-3 dB` + SFX `-10 dB` + BGM minimal `-24 dB`, ekspor H.264 30fps).
7. **`## 7. Self-Check QA Gate (Wajib 10/10 PASS)`**
   - [ ] Semua kunci jawaban, skor 1–5, pasal, dan sitasi cocok 100% dengan JSON `bank_soal/`.
   - [ ] Nol aset tokoh/karakter/manusia di seluruh prompt Google Flow maupun overlay.
   - [ ] Nol kata terlarang `bahasa-indonesia-plain` (`vs` berdiri sendiri, `info`, `terkait`, `mis.`, `yg`, `dgn`, `utk`, `dll`, `dsb`) di VO & layar.
   - [ ] Semua kalimat VO aktif dan ≤ 25 kata.
   - [ ] Nol label `snake_case` mentah di teks layar.
   - [ ] Setiap cue layar ≤ 12 kata aktif dan nyaman dibaca di layar HP (`reading speed` ≤ 3 kata/detik).
   - [ ] Khusus TKP: perbedaan Poin 5 dengan Poin 4 tampil kontras secara visual (Emerald dibandingkan Amber) & verbal.
   - [ ] Badge `ATURAN BAKU` (`HARD_RULE`) atau `TIPS CEPAT` (`HEURISTIK_PEMATERI`) dipasang jujur.
   - [ ] Semua prompt Google Flow berbahasa Inggris, mengunci *clean center negative space*, dan memuat guardrail bebas tokoh & bebas teks.
   - [ ] Jumlah klip sesuai `CLIP_BUDGET` (4 klip hemat atau 6 klip standar, durasi 5–8 dtk/klip).

---

## 7. Dua Golden Pilot Reference — Pure Kinetic Video (Siap Coba Hari Ini)

### Pilot A — TKP Minimal-Pair `MP-TKP-PP-01` (`TKP-PP-001` & `TKP-PP-002`)
- **Sumber:** `bank_soal/tkp_01_pelayanan_publik.json` · **Sumbu:** Sumbu 3 (Batas Peran, Kewenangan & Jalur Resmi) · **Simpul:** `Klaster 1 Q4` & `Klaster 1 Q1` · **Badge:** `ATURAN BAKU` (`UU ASN No. 20 Tahun 2023; BerAKHLAK`).
- **Contoh Koreografi Kinetic Typography (Cuplikan Beat Kunci):**
  - `0:00–0:06` (`DISPLAY_XL`, `SLIDE_MASK_UP` + `HIGHLIGHT_SWEEP`): `2 SOAL KEMBAR` → `UBAH 1 PERAN` → `POIN 5 BERBALIK!` *(SFX: crisp UI pop + soft whoosh)*
  - `0:06–0:24` (`KASUS 1`): Chips `PERAN: PETUGAS LOKET` · `LAPORAN: AKHIR PEKAN` · `WARGA: KOMPLAIN BERKAS` → `PULSE_LOCK` Emerald: `OPSI A • POIN 5 — TUNDA REKAP, LAYANI TUNTAS` vs Amber: `OPSI C • POIN 4 — TUNDA WARGA`.
  - `0:24–0:33` (`PLOT TWIST`, `SPLIT_FLIP`): Coreti `PETUGAS LOKET` → Ganti `DISPLAY_XL` Amber: `STAF KEPEGAWAIAN`. *(SFX: paper whip wipe)*
  - `0:33–0:55` (`KASUS 2`): `OPSI A — AMBIL ALIH BERKAS` kena `STAMP_STRIKE` merah miring `BAK PAHLAWAN • TURUN POIN 4` → `LINE_BRANCH` `KLASTER 1 • Q1: MASUK TUPOKSI?` → cabang `TIDAK` → `PULSE_LOCK` Emerald: `OPSI B • POIN 5 — MINTA MAAF RAMAH & ARAHKAN KE LOKET`.
  - `0:55–0:74` (`MNEMONIC`): Kartu 2 baris: `LOKET → LAYANI SEKARANG` / `NON-LOKET → RAMAH & JAGA TUPOKSI`.
- **Prompt Google Flow — Shot Transisi Plot Twist (`0:24–0:33`, `Frames to Video`, Tanpa Tokoh):**
  > `Ultra-clean Swiss editorial motion graphics aesthetic on warm off-white paper canvas #F6F4EF with ultra-subtle architectural dot-grid #E2DDD3. Smooth vertical 9:16 kinetic transition: crisp flat navy blue #1E3A5F geometric accent bar along the left perimeter glides smoothly across and transforms into a warm amber #D97706 geometric framing band along the right perimeter, accompanied by a clean subtle diagonal paper fold wipe while keeping the central 20% to 76% zone completely clean, calm, and uncluttered for high-contrast kinetic typography. Smooth editorial ease-out motion, locked static camera, diffused matte studio daylight. Zero people, zero characters, zero faces, zero hands. Strictly no text, no letters, no numbers, no words, no subtitles, no UI labels, no watermarks.`

### Pilot B — TWK Minimal-Pair `MP-TWK-NAS-01` (`TWK-NAS-001` & `TWK-NAS-002`)
- **Sumber:** `bank_soal/twk_01_nasionalisme.json` · **Sumbu:** Klaster 1 Q2–Q3 & Sumbu 5 (Fungsi Pembeda Identitas Nasional) · **Badge:** `TIPS CEPAT` (Tangga 4 Sikap Kebangsaan + `PP No. 66/1951`, `UU No. 24/2009`).
- **Contoh Koreografi Kinetic Typography (Cuplikan Beat Kunci):**
  - `0:00–0:06` (`DISPLAY_XL`, `SLIDE_MASK_UP`): `CINTA TANAH AIR` / `ATAU` / `NASIONALISME?` → `HIGHLIGHT_SWEEP`: `1 PERTANYAAN PENENTU`.
  - `0:06–0:24` (`KASUS 1`): Chips `SEPATU KULIT LOKAL` · `BAHAN DAERAH` · `TANPA SIMBOL NEGARA` → `LINE_BRANCH` `KLASTER 1 • Q3: ADA SIMBOL RESMI NEGARA?` → cabang `TIDAK` → `PULSE_LOCK` Emerald: `OPSI B • CINTA TANAH AIR`.
  - `0:24–0:33` (`PLOT TWIST`, `SPLIT_FLIP`): Coreti `TANPA SIMBOL NEGARA` → `DISPLAY_XL`: `PODIUM DUNIA: MERAH PUTIH & INDONESIA RAYA`.
  - `0:33–0:54` (`KASUS 2`): `OPSI B • PATRIOTISME` kena `STAMP_STRIKE` `BELUM MELEBIHI KEWAJIBAN` → `LINE_BRANCH` cabang `YA` → `PULSE_LOCK` Emerald: `OPSI D • NASIONALISME (PEMBEDA JATI DIRI BANGSA)`.
  - `0:54–0:70` (`MNEMONIC`): Kartu 2 baris: `PRODUK LOKAL → CINTA TANAH AIR` / `SIMBOL RESMI DI PENTAS DUNIA → NASIONALISME`.
- **Prompt Google Flow — Shot Duel Cabang Biner (`0:33–0:54`, `Ingredients to Video`, `ING_SPLIT_SCALE`, Tanpa Tokoh):**
  > `Sleek minimalist Swiss editorial motion graphics canvas in vertical 9:16 format on warm off-white paper #F6F4EF with faint hairline grid #E2DDD3. Using [Ingredient: ING_SPLIT_SCALE], a razor-thin horizontal divider line smoothly draws across the middle-top perimeter while a soft warm amber #D97706 edge strip gently recedes and a crisp deep emerald #059669 geometric accent band expands cleanly along the lower border, keeping the center typography area completely clean and low-noise. Smooth geometric vector easing, locked static camera, matte paper finish, zero flicker. Zero people, zero characters, zero faces, zero hands. Strictly no text, no letters, no numbers, no words, no subtitles, no UI labels, no watermarks.`
