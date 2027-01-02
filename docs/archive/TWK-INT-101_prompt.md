# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Integritas (`TWK-INT-101`)

> Dihasilkan deterministik dari `TWK-INT-101.json` (`schema_version: "3.3"`, Badge: `Tips Cepat`, Durasi: `104s`, `268` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`104 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-INT-101` (TWK — Sub Tema: Integritas)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.3"`)**.

---

## 1. FILOSOFI & 6 ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Tanpa Karakter / Tanpa Gimmick:** Fokus penuh pada papan belajar editorial yang bersih (*Clean Study-Board*). Tidak ada ilustrasi tokoh manusia.
2. **Pembuka Sub Tema + Baca `stem` Utuh, DILARANG Membacakan Semua Opsi `A–E`:**
   - `S1` dibuka dengan narasi sub tema (`"Soal TWK, sub tema Integritas."`), lalu membacakan **100% teks `stem` secara verbatim** tanpa dipotong.
   - `S2` menampilkan seluruh 5 opsi `A–E` lengkap di layar selama jeda mandiri `4` detik—**VO tidak membacakan opsi A sampai E satu per satu** agar ritme segar dan tidak mengantuk.
3. **Papan Soal & Opsi Persisten + Watermark `@langittterang` (`S1` → `S6`):**
   - Mulai `S2` sampai akhir video (`S6`), teks `stem` dan kelima opsi `A–E` **WAJIB tetap tampil utuh di Zona Atas (`9%–57%`)** agar penonton selalu bisa membaca ulang kalimat asli opsi sambil mengikuti pembahasan di Zona Bawah.
   - **Branding & Watermark Wajib (Langit Terang):** Tampilkan watermark **`@langittterang`** secara halus (`opacity: 0.78`) dan **persisten dari `S1` hingga `S6`** di posisi `top_right_board_header` (sebaris di kanan atas header kartu papan belajar, di dalam *safe zone* `y >= 170px` sehingga aman dari status bar maupun ikon/caption TikTok).
4. **Animasi Seadanya Saja (Hanya 4 Alat Visual Penjelasan):**
   - Gunakan **hanya** 4 alat tenang bertransisi `0.3s` (`SOFT_HIGHLIGHT`, `DIM_AND_TAG`, `FOCUS_OUTLINE`, `CROSSFADE_PANEL`).
   - **DILARANG:** efek *flip*, *bounce*, *shake*, *pulse*, stempel miring, teks melayang/meledak, dan SFX ramai (`whoosh`, `thud`, `pop`).
5. **Simulasi Cara Berpikir Nyata Ruang Ujian (Bukan Membaca Kunci Jawaban):**
   - Terapkan penuh alur 4 tahap framework `botSKD`: **Tahap 1 Kompas 2 Lapis** (Kompas Tetap Sub Tema + Sinyal Soal) → **Tahap 2 *Single-Pass Triage* Berurutan `A → B → C → D → E`** (satu kali sapuan searah mata, putuskan `SIMPAN` / `CORET` di tempat; **dilarang** melompat mundur `E → D → B` atau pola *"Opsi X maka Poin Y"*) → **Tahap 3 Adu 2 Finalis** (validasi jebakan terkuat lalu patahkan pakai Sumbu/Pohon Keputusan) → **Tahap 4 Pola Transfer & Jembatan Keledai**.
6. **Pacing Segar & Bahasa Indonesia Polos (`bahasa-indonesia-plain`):**
   - Kecepatan Voice Over Bahasa Indonesia **~`150 wpm`** (gaya tutor aktif, hangat, artikulasi jernih, tidak datar/mengantuk).
   - Audio bersih: tanpa BGM (atau maksimal sangat lirih `-28 dB`), tanpa SFX ramai (opsional hanya detak lembut pada hitung mundur `4` detik).
   - Nol kata terlarang (`vs` berdiri sendiri, `info`, `terkait`, `mis.`, `yg`, `dgn`, `utk`, `dll`, `dsb`) dan nol label `snake_case` mentah di layar.

---

## 2. BLUEPRINT VISUAL PORTRAIT 9:16 (`1080×1920`) & SAFE ZONE TIKTOK / SHORTS

```text
=== FORMAT PORTRAIT 9:16 (1080×1920 — TIKTOK / YOUTUBE SHORTS) ===
+----------------------------------------+  0%   (0 px)
|   TOP UI SAFE MARGIN (170 px)          | <- Kosong (status bar & tab atas)
+----------------------------------------+  9%   (170 px)
|  [ZONA ATAS 9%–57% — PERSISTEN S1→S6]  |
|  Badge: TWK • Sub Tema: Integritas | @langittterang
|  ------------------------------------  |
|  TEKS SOAL (STEM UTUH, 29px)           | <- Stabilo lembut di sinyal kunci
|                                        |
|  [A] Opsi A utuh (24px)                 | <- Urut A–E, tetap tampil S2→S6;
|  [B] Opsi B utuh (24px)                 |    opsi gugur diredupkan 0.38,
|  [C] Opsi C utuh (24px)                 |    finalis dibingkai tipis 2px
|  [D] Opsi D utuh (24px)                 |
|  [E] Opsi E utuh (24px)                 |
+----------------------------------------+  57%  (1095 px)
|  [ZONA BAWAH 58%–83% — PANEL ANALISIS] |  [Kanan 140px
|  Padding kiri 48px, kanan 140px       |   kosong utk
|  • S1–S2: Status baca & countdown 4s   |   ikon Like/
|  • S3: Tahap 1 • Kompas 2 Lapis        |   Comment/
|  • S4: Tahap 2 • Scan A → E (1 Pass)   |   Share UI]
|  • S5: Tahap 3 • Adu 2 Finalis         |
|  • S6: Tahap 4 • Pola Transfer & Kunci |
+----------------------------------------+  83%  (1595 px)
|   BOTTOM UI SAFE MARGIN (325 px)       | <- Kosong (caption & ticker audio)
+----------------------------------------+  100% (1920 px)
```

### Palet Warna Brand `langit_terang` (Langit Terang), Watermark, Tipografi, & 4 Alat Visual
- **Palet HEX (diselaraskan dengan foto profil Langit Terang):** Brand Sky `#58B8F7` · Brand Sun `#FBD878` · Canvas `#EAF6FE` · Kartu Awan `#FCFCF4` · Garis `#CBE7FB` · Teks Utama `#383732` · Teks Sekunder `#5C6670` · Stabilo Matahari `#FDE591` · Konteks/Simpan `#0F6CBD` · Kunci/Poin 5 `#059669` · Pengecoh Kuat/Poin 4 `#D97706` · Tag Gugur `#C83E3B`.
- **Aksen Brand Halus:** Gunakan `#58B8F7` untuk *progress bar* / titik indikator atas dan `#FBD878` untuk titik/aksen lembut agar nuansa **Langit Terang** terasa konsisten tanpa mengganggu keterbacaan teks.
- **Watermark Persisten:** `@langittterang` (`opacity: 0.78`, posisi `top_right_board_header`, selalu terlihat `S1`–`S6`, tidak menimpa teks soal dan aman dari UI TikTok).
- **Tipografi Sans Bersih (mis. Plus Jakarta Sans / Inter):** Badge `22px` · Stem `29px` (`line-height: 1.35`) · Opsi `24px` (`line-height: 1.3`) · Heading Panel `28px` · Isi Panel `25px`.
- **4 Alat Visual Penjelasan (`0.3s` *ease-out*):**
  1. `SOFT_HIGHLIGHT`: Latar stabilo matahari `#FDE591` pada frasa `stem` saat sinyal kunci disebutkan.
  2. `DIM_AND_TAG`: Meredupkan opsi gugur (`opacity: 0.38`) + garis coret tipis + tag alasan singkat di sisi kanan kartu (teks asli tetap terbaca).
  3. `FOCUS_OUTLINE`: Garis tepi `2px` tenang (Biru Langit `#0F6CBD` = Simpan; Amber `#D97706` = Pengecoh Kuat/Poin 4; Emerald `#059669` = Kunci/Poin 5).
  4. `CROSSFADE_PANEL`: Pergantian *cross-fade* halus pada Panel Bawah + diagram cabang biner sederhana.

---

## 3. AUDIT GROUNDING & PRINSIP FRAMEWORK `botSKD` UNTUK SOAL INI

| Field | Nilai Terverifikasi (`botSKD v2.1`) |
| :--- | :--- |
| **ID & Sub Tema** | `TWK-INT-101` · **TWK — Sub Tema: Integritas** |
| **Kompas Tetap Sub Tema** | **Uji syarat mutlak 9 nilai (Adil menuntut pemenuhan proporsional sesuai sasaran) dan ikuti ide pokok, bukan latar cerita.** |
| **Nilai / Konsep Dominan** | Sembilan Nilai Integritas (Nilai Adil & Keadilan Sosial) |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) & **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Klaster 4 Q4 (Keadilan Sosial dan Kebutuhan Dasar Kelompok Rentan)` · Simpul: **`Klaster 4 Q4`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi B** |
| **Status Kepercayaan** | **`Tips Cepat`** · Rujukan: `Tap MPR No. I/MPR/2003 (Butir Sila ke-5); UUD NRI Tahun 1945 Pasal 34` |
| **Sitasi Sumber** | `[FOKUS TWK #52 | 33:57–37:50]` |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub Tema: Integritas`
- **Teks Soal (`stem`):**
  > Pemerintah secara resmi menginisiasi program Makan Bergizi Gratis (MBG) yang ditargetkan bagi anak-anak sekolah, balita, dan ibu hamil di seluruh pelosok Indonesia. Program ini bertujuan untuk mengatasi masalah stunting dan meningkatkan kecerdasan bangsa. Program Makan Bergizi Gratis (MBG) merupakan implementasi nilai keadilan di Pancasila karena...
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Memastikan pemerataan pembangunan di seluruh wilayah Indonesia
  - **B.** Memberikan jaminan kebutuhan dasar bagi kelompok rentan
  - **C.** Memberikan jaminan sosial secara adil dan merata bagi masyarakat kurang mampu
  - **D.** Memberikan jaminan atas hak asasi manusia bagi kelompok rentan
  - **E.** Mengatasi masalah stunting bagi anak sekolah, balita, dan ibu hamil

---

## 5. NASKAH VOICE OVER FINAL (`104 Detik` | `268 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:21` | `21s` | *"Soal TWK, sub tema Integritas. Pemerintah secara resmi menginisiasi program Makan Bergizi Gratis (MBG) yang ditargetkan bagi anak-anak sekolah, balita, dan ibu hamil di seluruh pelosok Indonesia. Program ini bertujuan untuk mengatasi masalah stunting dan meningkatkan kecerdasan bangsa. Program Makan Bergizi Gratis (MBG) merupakan implementasi nilai keadilan di Pancasila karena..."* | 50 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:21–00:32` | `11s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik."* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:32–00:47` | `15s` | *"Kunci arah Integritas selalu menguji syarat nilai dan ide pokok pertanyaan, bukan sekadar latar cerita. Di soal ini, sasarannya anak sekolah, balita, dan ibu hamil. Pertanyaannya menuntut alasan nilai keadilan Pancasila. Jadi target kita jelas: cari dasar pemenuhan kebutuhan pokok yang tepat sasaran."* | 43 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:47–01:11` | `24s` | *"Sekarang sapu berurutan dari A sampai E satu kali jalan untuk membuang opsi melenceng. Opsi A membahas pemerataan pembangunan fisik—melebar dari gizi, coret. Opsi B menjamin kebutuhan dasar kelompok rentan—cocok sasaran, simpan. Opsi C menyebut jaminan sosial bagi warga kurang mampu—dekat keadilan, simpan sebagai pembanding. Opsi D masuk ke hak asasi manusia Sila kedua—beda nilai, coret. Opsi E hanya mengulang tujuan stunting di teks—bukan landasan nilai, coret."* | 67 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:11–01:32` | `21s` | *"Dari satu sapuan, tersisa B dan C. Banyak peserta memilih C karena kata adil, merata, dan jaminan sosial terasa sangat meyakinkan. Uji dengan Klaster Empat Q4: apakah program ini hanya menyasar warga miskin, atau kebutuhan gizi kelompok rentan? Soal menyasar seluruh anak sekolah, balita, dan ibu hamil. Jaminan kebutuhan dasar kelompok rentan di Opsi B jauh lebih presisi."* | 58 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:32–01:44` | `12s` | *"Catat tips cepat ini untuk soal Integritas serupa: cocokkan sasaran persis di narasi soal dan hindari opsi pengulang teks. Keadilan program gizi menyasar pemenuhan kebutuhan dasar kelompok rentan, bukan sekadar jaminan sosial."* | 32 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:21`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub Tema: Integritas` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Integritas` — *"Simak konteks soal secara utuh terlebih dahulu."*.

#### **S2 (`00:21–00:32`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih Jawabanmu (A–E)`, instruksi *"Jeda video bila perlu waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `28`.

#### **S3 (`00:32–00:47`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"anak-anak sekolah, balita, dan ibu hamil"` (saat VO mengucap `"balita"`), `"implementasi nilai keadilan di Pancasila"` (saat VO mengucap `"keadilan"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Integritas`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Kunci Arah: Uji syarat mutlak 9 nilai (Adil proporsional sesuai sasaran) dan ikuti ide pokok soal.`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Sasaran:** Anak sekolah, balita, dan ibu hamil
  - **Fokus Soal:** Landasan nilai keadilan Pancasila
  - **Target Aksi:** `Target: Pemenuhan kebutuhan dasar gizi yang pas untuk kelompok sasaran.`

#### **S4 (`00:47–01:11`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Lensa: Kesesuaian Nilai • Sasaran • Anti-Ulang Teks`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `CORET` | Melebar ke pembangunan fisik | Redup `opacity: 0.38` + garis coret tipis (`Coret • Melebar fisik`) | `Opsi A` |
| **Opsi B** | `SIMPAN` | Kebutuhan dasar kelompok rentan | Bingkai Biru Langit `#0F6CBD` (`Simpan • Kebutuhan dasar`) | `Opsi B` |
| **Opsi C** | `SIMPAN` | Nuansa adil, cek sasarannya | Bingkai Biru Langit `#0F6CBD` (`Simpan • Pembanding`) | `Opsi C` |
| **Opsi D** | `CORET` | Melenceng ke HAM Sila 2 | Redup `opacity: 0.38` + garis coret tipis (`Coret • Ranah Sila 2`) | `Opsi D` |
| **Opsi E** | `CORET` | Hanya mengulang tujuan teknis | Redup `opacity: 0.38` + garis coret tipis (`Coret • Ulang teks soal`) | `Opsi E` |

#### **S5 (`01:11–01:32`) — Tahap 3: Adu 2 Finalis (`Opsi B` dibandingkan `Opsi C`)**
- **Alat:** `FOCUS_OUTLINE`
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Saat VO memvalidasi pengecoh terkuat, beri bingkai Amber `#D97706` pada **Opsi C** (`Gugur • Terlalu sempit`). Saat VO mengunci pemenang, beri bingkai Emerald `#059669` pada **Opsi B** (`Kunci • Kebutuhan dasar`).
- **Zona Bawah (`Tahap 3 • Adu 2 Finalis (B & C)`):**
  - **Simpul Uji (`Klaster 4 Q4`):** *"Bantuan kemiskinan atau kebutuhan dasar kelompok rentan?"* → **`KEBUTUHAN DASAR → Menyasar pelajar, balita, dan ibu hamil`**
  - **Validasi Jebakan:** `C memikat lewat kata adil dan merata, tetapi menyempitkan sasaran ke warga kurang mampu saja.`
  - **Pembeda Pemenang:** `B tepat menjamin kebutuhan dasar gizi bagi seluruh kelompok rentan di narasi soal.`

#### **S6 (`01:32–01:44`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Gugur`, `B: Kunci Jawaban`, `C: Pengecoh Kuat`, `D: Gugur`, `E: Gugur`.
- **Zona Bawah (`Tahap 4 • Pola Integritas`):**
  - **Pemenang:** `Kunci: Opsi B`
  - **Jembatan Keledai (`Mnemonic`):** `"Keadilan program gizi menyasar pemenuhan kebutuhan dasar kelompok rentan, bukan sekadar jaminan sosial."`
  - **Badge & Rujukan:** `Tips Cepat` · `Tap MPR No. I/MPR/2003 (Sila ke-5) • UUD NRI 1945 Pasal 34`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.3"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.3",
  "episode_id": "TWK-INT-101",
  "domain": "TWK",
  "subskill": "TWK-INT",
  "sub_theme_name": "Integritas",
  "subskill_label": "TWK • Integritas",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 104,
    "platform_targets": [
      "tiktok",
      "youtube_shorts",
      "instagram_reels"
    ],
    "layout": "portrait_stacked_persistent_study_board",
    "safe_zones_px": {
      "top_margin": 170,
      "bottom_margin": 325,
      "left_padding": 48,
      "right_padding_board": 48,
      "right_padding_lower_panel": 140
    },
    "zones_pct": {
      "persistent_board_top": [
        9,
        57
      ],
      "analysis_panel_bottom": [
        58,
        83
      ]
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
  "branding": {
    "channel_name": "Langit Terang",
    "watermark_text": "@langittterang",
    "watermark_position": "top_right_board_header",
    "watermark_opacity": 0.78,
    "always_visible": true
  },
  "theme": {
    "preset": "langit_terang",
    "brand_sky": "#58B8F7",
    "brand_sun": "#FBD878",
    "canvas_bg": "#EAF6FE",
    "surface_card": "#FCFCF4",
    "border_subtle": "#CBE7FB",
    "ink_primary": "#383732",
    "ink_muted": "#5C6670",
    "highlight_soft": "#FDE591",
    "accent_context": "#0F6CBD",
    "accent_win": "#059669",
    "accent_near_miss": "#D97706",
    "accent_dim_tag": "#C83E3B"
  },
  "typography_portrait_px": {
    "badge_sub_theme": 22,
    "stem_text": 29,
    "option_text": 24,
    "panel_heading": 28,
    "panel_body": 25
  },
  "audio": {
    "vo_file": "audio/TWK-INT-101_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-INT-101_words.json",
    "bgm_track": null,
    "sfx_policy": "silent_or_soft_countdown_tick_only"
  },
  "grounding": {
    "theme_compass": "Uji syarat mutlak 9 nilai (Adil menuntut pemenuhan proporsional sesuai sasaran) dan ikuti ide pokok, bukan latar cerita.",
    "dominant_value": "Sembilan Nilai Integritas (Nilai Adil & Keadilan Sosial)",
    "discriminator_axis": "Klaster 4 Q4 (Keadilan Sosial dan Kebutuhan Dasar Kelompok Rentan)",
    "decision_tree_node": "Klaster 4 Q4",
    "confidence_badge": "Tips Cepat",
    "primary_ref": "Tap MPR No. I/MPR/2003 (Butir Sila ke-5); UUD NRI Tahun 1945 Pasal 34",
    "citations": [
      "[FOKUS TWK #52 | 33:57–37:50]"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub Tema: Integritas",
    "stem": "Pemerintah secara resmi menginisiasi program Makan Bergizi Gratis (MBG) yang ditargetkan bagi anak-anak sekolah, balita, dan ibu hamil di seluruh pelosok Indonesia. Program ini bertujuan untuk mengatasi masalah stunting dan meningkatkan kecerdasan bangsa. Program Makan Bergizi Gratis (MBG) merupakan implementasi nilai keadilan di Pancasila karena...",
    "options": [
      {
        "key": "A",
        "text": "Memastikan pemerataan pembangunan di seluruh wilayah Indonesia",
        "is_correct": false
      },
      {
        "key": "B",
        "text": "Memberikan jaminan kebutuhan dasar bagi kelompok rentan",
        "is_correct": true
      },
      {
        "key": "C",
        "text": "Memberikan jaminan sosial secara adil dan merata bagi masyarakat kurang mampu",
        "is_correct": false
      },
      {
        "key": "D",
        "text": "Memberikan jaminan atas hak asasi manusia bagi kelompok rentan",
        "is_correct": false
      },
      {
        "key": "E",
        "text": "Mengatasi masalah stunting bagi anak sekolah, balita, dan ibu hamil",
        "is_correct": false
      }
    ]
  },
  "scenes": [
    {
      "id": "S1",
      "phase": "soal_dan_opsi",
      "type": "read_stem",
      "start_sec": 0.0,
      "end_sec": 21.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TWK, sub tema Integritas. Pemerintah secara resmi menginisiasi program Makan Bergizi Gratis (MBG) yang ditargetkan bagi anak-anak sekolah, balita, dan ibu hamil di seluruh pelosok Indonesia. Program ini bertujuan untuk mengatasi masalah stunting dan meningkatkan kecerdasan bangsa. Program Makan Bergizi Gratis (MBG) merupakan implementasi nilai keadilan di Pancasila karena...",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TWK • Integritas",
        "body": "Simak konteks soal secara utuh terlebih dahulu."
      }
    },
    {
      "id": "S2",
      "phase": "soal_dan_opsi",
      "type": "show_options_pause",
      "start_sec": 21.0,
      "end_sec": 32.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "neutral"
          },
          "B": {
            "status": "neutral"
          },
          "C": {
            "status": "neutral"
          },
          "D": {
            "status": "neutral"
          },
          "E": {
            "status": "neutral"
          }
        }
      },
      "analysis_panel": {
        "heading": "Pilih Jawabanmu (A–E)",
        "body": "Jeda video bila perlu waktu membaca lebih lama.",
        "countdown_sec": 4,
        "countdown_start_sec": 28.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 32.0,
      "end_sec": 47.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci arah Integritas selalu menguji syarat nilai dan ide pokok pertanyaan, bukan sekadar latar cerita. Di soal ini, sasarannya anak sekolah, balita, dan ibu hamil. Pertanyaannya menuntut alasan nilai keadilan Pancasila. Jadi target kita jelas: cari dasar pemenuhan kebutuhan pokok yang tepat sasaran.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "anak-anak sekolah, balita, dan ibu hamil",
            "trigger_word": "balita"
          },
          {
            "phrase": "implementasi nilai keadilan di Pancasila",
            "trigger_word": "keadilan"
          }
        ],
        "option_states": {
          "A": {
            "status": "neutral"
          },
          "B": {
            "status": "neutral"
          },
          "C": {
            "status": "neutral"
          },
          "D": {
            "status": "neutral"
          },
          "E": {
            "status": "neutral"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 1 • Kompas Integritas",
        "theme_compass": "Kunci Arah: Uji syarat mutlak 9 nilai (Adil proporsional sesuai sasaran) dan ikuti ide pokok soal.",
        "question_signals": [
          {
            "label": "Sasaran",
            "value": "Anak sekolah, balita, dan ibu hamil"
          },
          {
            "label": "Fokus Soal",
            "value": "Landasan nilai keadilan Pancasila"
          }
        ],
        "action_target": "Target: Pemenuhan kebutuhan dasar gizi yang pas untuk kelompok sasaran."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 47.0,
      "end_sec": 71.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang sapu berurutan dari A sampai E satu kali jalan untuk membuang opsi melenceng. Opsi A membahas pemerataan pembangunan fisik—melebar dari gizi, coret. Opsi B menjamin kebutuhan dasar kelompok rentan—cocok sasaran, simpan. Opsi C menyebut jaminan sosial bagi warga kurang mampu—dekat keadilan, simpan sebagai pembanding. Opsi D masuk ke hak asasi manusia Sila kedua—beda nilai, coret. Opsi E hanya mengulang tujuan stunting di teks—bukan landasan nilai, coret.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "scan_order": [
          "A",
          "B",
          "C",
          "D",
          "E"
        ],
        "stem_highlights": [
          {
            "phrase": "implementasi nilai keadilan di Pancasila"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret • Melebar fisik",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "keep_candidate",
            "tag": "Simpan • Kebutuhan dasar",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "keep_candidate",
            "tag": "Simpan • Pembanding",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Ranah Sila 2",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Ulang teks soal",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Sapu Sekali Jalan (A → E)",
        "lens": "Lensa: Kesesuaian Nilai • Sasaran • Anti-Ulang Teks",
        "triage_log": [
          {
            "key": "A",
            "decision": "CORET",
            "note": "Melebar ke pembangunan fisik"
          },
          {
            "key": "B",
            "decision": "SIMPAN",
            "note": "Kebutuhan dasar kelompok rentan"
          },
          {
            "key": "C",
            "decision": "SIMPAN",
            "note": "Nuansa adil, cek sasarannya"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Melenceng ke HAM Sila 2"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Hanya mengulang tujuan teknis"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 71.0,
      "end_sec": 92.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Dari satu sapuan, tersisa B dan C. Banyak peserta memilih C karena kata adil, merata, dan jaminan sosial terasa sangat meyakinkan. Uji dengan Klaster Empat Q4: apakah program ini hanya menyasar warga miskin, atau kebutuhan gizi kelompok rentan? Soal menyasar seluruh anak sekolah, balita, dan ibu hamil. Jaminan kebutuhan dasar kelompok rentan di Opsi B jauh lebih presisi.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "anak-anak sekolah, balita, dan ibu hamil"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "B": {
            "status": "focus_win",
            "tag": "Kunci • Kebutuhan dasar",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "focus_runner_up",
            "tag": "Gugur • Terlalu sempit",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 3 • Adu 2 Finalis (B & C)",
        "node_code": "Klaster 4 Q4",
        "question": "Bantuan kemiskinan atau kebutuhan dasar kelompok rentan?",
        "selected_branch": "KEBUTUHAN DASAR → Menyasar pelajar, balita, dan ibu hamil",
        "trap_validation": "C memikat lewat kata adil dan merata, tetapi menyempitkan sasaran ke warga kurang mampu saja.",
        "winner_diff": "B tepat menjamin kebutuhan dasar gizi bagi seluruh kelompok rentan di narasi soal."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 92.0,
      "end_sec": 104.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Catat tips cepat ini untuk soal Integritas serupa: cocokkan sasaran persis di narasi soal dan hindari opsi pengulang teks. Keadilan program gizi menyasar pemenuhan kebutuhan dasar kelompok rentan, bukan sekadar jaminan sosial.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Gugur"
          },
          "B": {
            "status": "focus_win",
            "tag": "Kunci Jawaban"
          },
          "C": {
            "status": "focus_runner_up",
            "tag": "Pengecoh Kuat"
          },
          "D": {
            "status": "dimmed",
            "tag": "Gugur"
          },
          "E": {
            "status": "dimmed",
            "tag": "Gugur"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 4 • Pola Integritas",
        "winner": "Kunci: Opsi B",
        "mnemonic": "Keadilan program gizi menyasar pemenuhan kebutuhan dasar kelompok rentan, bukan sekadar jaminan sosial.",
        "confidence_badge": "Tips Cepat",
        "primary_ref": "Tap MPR No. I/MPR/2003 (Sila ke-5) • UUD NRI 1945 Pasal 34"
      }
    }
  ]
}
```

---

## 7. CHECKLIST QA MANDIRI SEBELUM EKSPOR MP4 FINAL
Pastikan seluruh 9 poin ini terpenuhi sebelum menyerahkan file `.mp4` (`1080×1920`, H.264, `30fps`):
1. `S1` membuka dengan narasi sub tema dan membacakan 100% `stem` verbatim.
2. `S2` menampilkan seluruh 5 opsi `A–E` utuh tanpa membacakannya satu per satu, diikuti hitung mundur `4` detik.
3. Soal dan kelima opsi `A–E` **tidak pernah menghilang** dari Zona Atas sejak `S2` hingga `S6`.
4. `S3` menampilkan Kompas 2 Lapis (Kompas Tetap Sub Tema + Sinyal Soal) + stabilo lembut pada `stem`.
5. `S4` menyapu berurutan lurus `A → B → C → D → E` (tidak melompat mundur).
6. `S5` memvalidasi daya tarik opsi pembanding lalu mematahkannya lewat simpul/sumbu pembeda.
7. Hanya 4 alat visual tenang yang dipakai (nol efek *flip*/*bounce*/*shake*/*pulse*, nol SFX ramai).
8. Seluruh teks di Zona Bawah aman dari margin kanan `140px` dan margin bawah `325px` (tidak tertutup UI TikTok/YouTube Shorts).
9. Palet warna `langit_terang` (Langit Terang) konsisten dan watermark **`@langittterang`** tampil bersih dari `S1` sampai `S6` di dalam *safe zone*.
