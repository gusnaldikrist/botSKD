# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Nasionalisme (`TWK-NAS-131`)

> Dihasilkan deterministik dari `TWK-NAS-131.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `98s`, `248` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`98 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-NAS-131` (TWK — Sub Tema: Nasionalisme)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

---

## 1. FILOSOFI & 6 ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Tanpa Karakter / Tanpa Gimmick:** Fokus penuh pada papan belajar editorial yang bersih (*Clean Study-Board*). Tidak ada ilustrasi tokoh manusia.
2. **Pembuka Sub Tema + Baca `stem` Utuh, DILARANG Membacakan Semua Opsi `A–E`:**
   - `S1` dibuka dengan narasi sub tema (`"Soal TWK, sub tema Nasionalisme."`), lalu membacakan **100% teks `stem` secara verbatim** tanpa dipotong.
   - `S2` menampilkan seluruh 5 opsi `A–E` lengkap di layar selama jeda mandiri `4` detik—**VO tidak membacakan opsi A sampai E satu per satu** agar ritme segar dan tidak mengantuk.
3. **Dua Kartu Sama Lebar & Proporsional + Watermark `@langittterang` (`S1` → `S6`):**
   - **Kesimetrisan Visual (WAJIB):** Kartu Zona Atas (Papan Soal & Opsi `A–E`, `8.0%–50.5%`, tinggi `816px`) dan Kartu Zona Bawah (Panel Pembahasan, `52.0%–84.5%`, tinggi `624px`) **WAJIB memiliki lebar luar 100% SAMA (`984px`, margin kiri `48px` & margin kanan `48px`)** agar kedua kartu sejajar lurus kiri-kanan dan terlihat seimbang sebagai satu papan belajar yang koheren. **DILARANG** mempersempit bingkai kartu bawah!
   - Mulai `S2` sampai akhir video (`S6`), teks `stem` dan kelima opsi `A–E` **WAJIB tetap tampil utuh di Zona Atas** agar penonton selalu bisa membaca ulang kalimat asli opsi sambil mengikuti pembahasan di Zona Bawah.
   - **Branding & Watermark Wajib (Langit Terang):** Tampilkan watermark **`@langittterang`** secara halus (`opacity: 0.78`) dan **persisten dari `S1` hingga `S6`** di posisi `top_right_board_header` (sebaris di kanan atas header kartu papan belajar, di dalam *safe zone* `y >= 154px` sehingga aman dari status bar maupun ikon/caption TikTok).
4. **Animasi Seadanya Saja (Hanya 4 Alat Visual Penjelasan):**
   - Gunakan **hanya** 4 alat tenang bertransisi `0.3s` (`SOFT_HIGHLIGHT`, `DIM_AND_TAG`, `FOCUS_OUTLINE`, `CROSSFADE_PANEL`).
   - **DILARANG:** efek *flip*, *bounce*, *shake*, *pulse*, stempel miring, teks melayang/meledak, dan SFX ramai (`whoosh`, `thud`, `pop`).
5. **Simulasi Cara Berpikir Nyata (Kontras Opsi ↔ Kata Kunci Soal) & Nol Jargon Internal:**
   - Terapkan penuh alur 4 tahap framework `botSKD` dalam bahasa manusia yang mengalir: **Tahap 1 Kompas 2 Lapis** (Kompas Tetap Sub Tema + syarat mutlak konsep + Sinyal Soal) → **Tahap 2 *Single-Pass Triage* Berurutan `A → B → C → D → E`** (satu kali sapuan searah mata sambil menyebutkan definisi/syarat mutlak konsep tiap opsi, putuskan `SIMPAN` / `CORET` di tempat; **dilarang** melompat mundur `E → D → B` atau pola *"Opsi X maka Poin Y"*) → **Tahap 3 Adu 2 Finalis** (sorot **1 titik beda nyata** antara 2 opsi tersisa, nyalakan stabilo kuning pada **kata kunci penentu di teks soal**, lalu kunci pemenang dengan prinsip konsep bahasa polos — **DILARANG** menyebut kode teknis seperti `Klaster 1 Q2`, `Sumbu 5`, atau `Uji Inklusi` di VO maupun layar!) → **Tahap 4 Pola Transfer & Jembatan Keledai**.
6. **Konsistensi VO Narasi & Bahasa Indonesia Polos (`bahasa-indonesia-plain`):**
   - **Profil Suara Terkunci:** Tutor Bahasa Indonesia hangat, artikulatif, dan berenergi segar (~150 wpm, tidak monoton) (standar lokal: Edge-TTS `id-ID-ArdiNeural`, `rate: "+17%"`, normalisasi `-16.0 LUFS`, tempo segar **~`150 wpm`**).
   - Audio bersih: tanpa BGM (`bgm_track: null`), tanpa SFX ramai (opsional hanya detak lembut `-22 dBFS` pada hitung mundur `4` detik di `S2`).
   - Nol kata terlarang (`vs` berdiri sendiri, `info`, `terkait`, `mis.`, `yg`, `dgn`, `utk`, `dll`, `dsb`) dan nol label `snake_case` mentah di layar.

---

## 2. BLUEPRINT VISUAL PORTRAIT 9:16 (`1080×1920`) — KARTU KEMBAR SAMA LEBAR (`984px`)

```text
=== FORMAT PORTRAIT 9:16 (1080×1920 — EQUAL-WIDTH STACKED STUDY BOARD) ===
+----------------------------------------------+  0%    (0 px)
|   TOP UI SAFE MARGIN (154 px)                | <- Kosong (status bar)
+----------------------------------------------+  8.0%  (154 px)
|  [KARTU ATAS — LEBAR 984px · TINGGI 816px]   |
|  Kiri 48px | Kanan 48px (SEJAJAR KARTU BAWAH) |
|  [● TWK • Sub Tema: Nasionalisme]     @langittterang |
|  ------------------------------------------  |
|  TEKS SOAL (STEM UTUH, 29px)                 |
|  (Stabilo matahari #FDE591 di sinyal kunci)  |
|  [A] Opsi A utuh (24px)         [Status]    |
|  [B] Opsi B utuh (24px)         [Status]    |
|  [C] Opsi C utuh (24px)         [Status]    |
|  [D] Opsi D utuh (24px)         [Status]    |
|  [E] Opsi E utuh (24px)         [Status]    |
+----------------------------------------------+  50.5% (970 px)
|               GAP ANTAR-KARTU (28 px)         |
+----------------------------------------------+  52.0% (998 px)
|  [KARTU BAWAH — LEBAR 984px · TINGGI 624px]  |
|  Kiri 48px | Kanan 48px (100% SAMA LEBAR!)  |
|  (Padding dalam kanan 56px agar teks lapang)   |
|  Header Tahap              [Pill Prinsip]    |
|  Sub-blok terstruktur:                       |
|  • S1–S2: Status baca & bar countdown 4s     |
|  • S3: Kompas 2 Lapis + Sinyal + Target      |
|  • S4: Daftar Triage Urut A → E (5 baris)    |
|  • S5: Beda Opsi + Bukti Soal + Amber/Hijau  |
|  • S6: Kunci + Jembatan Keledai + Badge      |
+----------------------------------------------+  84.5% (1622 px)
|   BOTTOM UI SAFE MARGIN (298 px)             | <- Kosong (caption TikTok)
+----------------------------------------------+  100%  (1920 px)
```

### Palet Warna Brand `langit_terang` (Langit Terang), Watermark, Tipografi, & 4 Alat Visual
- **Palet HEX (diselaraskan dengan foto profil Langit Terang):** Brand Sky `#58B8F7` · Brand Sun `#FBD878` · Canvas `#EAF6FE` · Kartu Awan `#FCFCF4` · Garis `#CBE7FB` · Teks Utama `#383732` · Teks Sekunder `#5C6670` · Stabilo Matahari `#FDE591` · Konteks/Simpan `#0F6CBD` · Kunci/Poin 5 `#059669` · Pengecoh Kuat/Poin 4 `#D97706` · Tag Gugur `#C83E3B`.
- **Aksen Brand Halus:** Gunakan `#58B8F7` untuk *progress bar* / titik indikator atas dan `#FBD878` untuk titik/aksen lembut agar nuansa **Langit Terang** terasa konsisten tanpa mengganggu keterbacaan teks.
- **Watermark Persisten:** `@langittterang` (`opacity: 0.78`, posisi `top_right_board_header`, selalu terlihat `S1`–`S6`, tidak menimpa teks soal dan aman dari UI TikTok).
- **Tipografi Sans Bersih (seperti Plus Jakarta Sans atau Inter):** Badge `22px` · Stem `29px` (`line-height: 1.35`) · Opsi `24px` (`line-height: 1.3`) · Heading Panel `28px` · Isi Panel `25px`.
- **4 Alat Visual Penjelasan (`0.3s` *ease-out*):**
  1. `SOFT_HIGHLIGHT`: Latar stabilo matahari `#FDE591` pada frasa `stem` saat sinyal kunci disebutkan.
  2. `DIM_AND_TAG`: Meredupkan opsi gugur (`opacity: 0.38`) + garis coret tipis + tag alasan singkat di sisi kanan kartu (teks asli tetap terbaca).
  3. `FOCUS_OUTLINE`: Garis tepi `2px` tenang (Biru Langit `#0F6CBD` = Simpan; Amber `#D97706` = Pengecoh Kuat/Poin 4; Emerald `#059669` = Kunci/Poin 5).
  4. `CROSSFADE_PANEL`: Pergantian *cross-fade* halus pada Panel Bawah + diagram cabang biner sederhana.

---

## 3. AUDIT GROUNDING & PRINSIP FRAMEWORK `botSKD` UNTUK SOAL INI

| Field | Nilai Terverifikasi (`botSKD v2.1`) |
| :--- | :--- |
| **ID & Sub Tema** | `TWK-NAS-131` · **TWK — Sub Tema: Nasionalisme** |
| **Kompas Tetap Sub Tema** | **Nasionalisme mengukur sikap kebangsaan lewat empat urutan sikap dan politik luar negeri bebas aktif yang damai.** |
| **Nilai / Konsep Dominan** | Identitas Nasional dan Politik Luar Negeri Bebas Aktif |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) dan **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Sumbu 4 (Moderasi / Anti-Absolutisme) & Sumbu 5 (Tujuan Penyelesaian Konflik dibandingkan Bantuan Darurat)` · Simpul: **`Sumbu 5`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi A** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `Pembukaan UUD NRI Tahun 1945 Alinea ke-4; Politik Luar Negeri Bebas Aktif` |
| **Sitasi Sumber** | `[FOKUS TWK #23 | 31:03–35:22]` |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub Tema: Nasionalisme`
- **Teks Soal (`stem`):**
  > Dalam konteks nasionalisme dan politik luar negeri, Indonesia memiliki peran penting dalam menyikapi konflik Israel–Palestina. Apa peran tepat yang dapat dilakukan Indonesia untuk mendorong penyelesaian konflik tersebut?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Mendorong PBB agar lebih aktif dalam menangani konflik Israel–Palestina
  - **B.** Mengirimkan bantuan kemanusiaan seperti bantuan medis dan tenaga kesehatan
  - **C.** Mendukung kemerdekaan Palestina dengan mengirim bantuan militer
  - **D.** Memboikot seluruh produk buatan Israel di pasar perdagangan nasional
  - **E.** Menghentikan semua hubungan diplomatik dengan Israel dan negara-negara yang mendukung Israel

---

## 5. NASKAH VOICE OVER FINAL (`98 Detik` | `248 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:15` | `15s` | *"Soal TWK, sub tema Nasionalisme. Dalam konteks nasionalisme dan politik luar negeri, Indonesia memiliki peran penting dalam menyikapi konflik Israel–Palestina. Apa peran tepat yang dapat dilakukan Indonesia untuk mendorong penyelesaian konflik tersebut?"* | 32 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:15–00:26` | `11s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik."* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:26–00:41` | `15s` | *"Kunci arah Nasionalisme selalu menjaga identitas bangsa dan politik luar negeri bebas aktif yang damai. Di soal ini, kuncinya ada pada frasa politik luar negeri dan mendorong penyelesaian konflik. Jadi target kita jelas: cari jalur diplomasi damai yang menyentuh akar penyelesaian konflik."* | 42 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:41–01:05` | `24s` | *"Sekarang sapu urut dari A sampai E satu kali jalan untuk membuang jebakan ekstrem dan aksi non-damai. Opsi A mendorong PBB aktif berdiplomasi—simpan dulu. Opsi B mengirim bantuan medis kemanusiaan—positif, simpan sebagai pembanding. Opsi C mengirim bantuan militer—melanggar prinsip damai bebas aktif, coret. Opsi D memakai kata seluruh produk secara sepihak—bukan jalur penyelesaian konflik, coret. Opsi E memakai kata semua hubungan diplomatik—absolutisme yang menutup diplomasi, coret."* | 66 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:05–01:27` | `22s` | *"Satu sapuan menyisakan A dan B. Keduanya sama-sama mulia, tetapi B fokus mengirim bantuan medis darurat, sedangkan A mendorong PBB aktif berdiplomasi. Lihat lagi kata kunci di soal: mendorong penyelesaian konflik. Bantuan medis meringankan derita korban, tetapi belum menghentikan pertikaian. Karena soal meminta peran penyelesaian konflik sesuai politik bebas aktif, jalur diplomasi di PBB pada Opsi A adalah kuncinya."* | 59 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:27–01:38` | `11s` | *"Bawa pola ini ke soal TWK lain: coret kata absolut seperti seluruh atau semua, lalu kunci arah tujuan soal. Penyelesaian konflik global sesuai bebas aktif ditempuh lewat diplomasi aktif di PBB."* | 31 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:15`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub Tema: Nasionalisme` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Nasionalisme` — *"Simak konteks soal secara utuh terlebih dahulu."*.

#### **S2 (`00:15–00:26`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih Jawabanmu (A–E)`, instruksi *"Jeda video bila perlu waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `22`.

#### **S3 (`00:26–00:41`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"politik luar negeri"` (saat VO mengucap `"politik"`), `"mendorong penyelesaian konflik"` (saat VO mengucap `"penyelesaian"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Nasionalisme`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Kunci arah: jaga empat urutan sikap kebangsaan dan politik bebas aktif yang damai.`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Konteks:** Politik luar negeri bebas aktif
  - **Fokus Soal:** Mendorong penyelesaian konflik
  - **Target Aksi:** `Target: Jalur diplomasi resmi yang damai untuk menyelesaikan konflik.`

#### **S4 (`00:41–01:05`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Lensa: Anti-Absolutisme • Bebas Aktif • Tujuan Konflik`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `SIMPAN` | Jalur diplomasi resmi di PBB | Bingkai Biru Langit `#0F6CBD` (`Simpan • Diplomasi PBB`) | `Opsi A` |
| **Opsi B** | `SIMPAN` | Positif, uji tujuan utamanya | Bingkai Biru Langit `#0F6CBD` (`Simpan • Pembanding`) | `Opsi B` |
| **Opsi C** | `CORET` | Bantuan militer melanggar damai | Redup `opacity: 0.38` + garis coret tipis (`Coret • Aksi militer`) | `Opsi C` |
| **Opsi D** | `CORET` | Kata seluruh, aksi sepihak | Redup `opacity: 0.38` + garis coret tipis (`Coret • Kata absolut`) | `Opsi D` |
| **Opsi E** | `CORET` | Kata semua, menutup diplomasi | Redup `opacity: 0.38` + garis coret tipis (`Coret • Menutup diplomasi`) | `Opsi E` |

#### **S5 (`01:05–01:27`) — Tahap 3: Adu 2 Finalis (`Opsi A` dibandingkan `Opsi B`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"mendorong penyelesaian konflik"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi B** (`Gugur • Bantuan darurat`) dan bingkai Emerald `#059669` pada **Opsi A** (`Kunci • Diplomasi sah`).
- **Zona Bawah (`Tahap 3 • Bandingkan A dan B` · Pill Kanan: `Kunci: Tujuan Pertanyaan`):**
  - **Titik Beda 2 Opsi:** `Beda inti: B kirim bantuan medis korban — A dorong diplomasi PBB.`
  - **Rujukan Kata Kunci Soal:** `Bukti di soal: "mendorong penyelesaian konflik"`
  - **Validasi Jebakan (Kotak Amber):** `B memang mulia dan manusiawi, tetapi fokusnya meringankan korban, bukan menghentikan konflik.`
  - **Pembeda Pemenang (Kotak Emerald):** `A cocok dengan kata kunci soal: jalur diplomasi resmi di PBB untuk menyelesaikan konflik.`

#### **S6 (`01:27–01:38`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Kunci Jawaban`, `B: Pengecoh Kuat`, `C: Gugur`, `D: Gugur`, `E: Gugur`.
- **Zona Bawah (`Tahap 4 • Pola Nasionalisme`):**
  - **Pemenang:** `Kunci: Opsi A`
  - **Jembatan Keledai (`Mnemonic`):** `"Penyelesaian konflik global sesuai bebas aktif ditempuh lewat diplomasi aktif di PBB."`
  - **Badge & Rujukan:** `Aturan Baku` · `Pembukaan UUD NRI 1945 Alinea ke-4 • Bebas Aktif`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TWK-NAS-131",
  "domain": "TWK",
  "subskill": "TWK-NAS",
  "sub_theme_name": "Nasionalisme",
  "subskill_label": "TWK • Nasionalisme",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 98,
    "platform_targets": [
      "tiktok",
      "youtube_shorts",
      "instagram_reels"
    ],
    "layout": "portrait_equal_width_stacked_study_board",
    "safe_zones_px": {
      "top_margin": 154,
      "bottom_margin": 298,
      "left_padding": 48,
      "right_padding_board": 48,
      "right_padding_lower_panel": 48,
      "inner_right_safe_px": 56
    },
    "zones_pct": {
      "persistent_board_top": [
        8.0,
        50.5
      ],
      "analysis_panel_bottom": [
        52.0,
        84.5
      ]
    },
    "equal_card_width": true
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
    "vo_file": "audio/TWK-NAS-131_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-NAS-131_words.json",
    "bgm_track": null,
    "sfx_policy": "silent_or_soft_countdown_tick_only",
    "voice_profile": {
      "persona": "Tutor Bahasa Indonesia hangat, artikulatif, dan berenergi segar (~150 wpm, tidak monoton)",
      "edge_tts_voice": "id-ID-ArdiNeural",
      "edge_tts_rate": "+17%",
      "edge_tts_pitch": "+0Hz",
      "loudness_lufs": -16.0
    }
  },
  "grounding": {
    "theme_compass": "Nasionalisme mengukur sikap kebangsaan lewat empat urutan sikap dan politik luar negeri bebas aktif yang damai.",
    "dominant_value": "Identitas Nasional dan Politik Luar Negeri Bebas Aktif",
    "discriminator_axis": "Sumbu 4 (Moderasi / Anti-Absolutisme) & Sumbu 5 (Tujuan Penyelesaian Konflik dibandingkan Bantuan Darurat)",
    "decision_tree_node": "Sumbu 5",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "Pembukaan UUD NRI Tahun 1945 Alinea ke-4; Politik Luar Negeri Bebas Aktif",
    "citations": [
      "[FOKUS TWK #23 | 31:03–35:22]"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub Tema: Nasionalisme",
    "stem": "Dalam konteks nasionalisme dan politik luar negeri, Indonesia memiliki peran penting dalam menyikapi konflik Israel–Palestina. Apa peran tepat yang dapat dilakukan Indonesia untuk mendorong penyelesaian konflik tersebut?",
    "options": [
      {
        "key": "A",
        "text": "Mendorong PBB agar lebih aktif dalam menangani konflik Israel–Palestina",
        "is_correct": true
      },
      {
        "key": "B",
        "text": "Mengirimkan bantuan kemanusiaan seperti bantuan medis dan tenaga kesehatan",
        "is_correct": false
      },
      {
        "key": "C",
        "text": "Mendukung kemerdekaan Palestina dengan mengirim bantuan militer",
        "is_correct": false
      },
      {
        "key": "D",
        "text": "Memboikot seluruh produk buatan Israel di pasar perdagangan nasional",
        "is_correct": false
      },
      {
        "key": "E",
        "text": "Menghentikan semua hubungan diplomatik dengan Israel dan negara-negara yang mendukung Israel",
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
      "end_sec": 15.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TWK, sub tema Nasionalisme. Dalam konteks nasionalisme dan politik luar negeri, Indonesia memiliki peran penting dalam menyikapi konflik Israel–Palestina. Apa peran tepat yang dapat dilakukan Indonesia untuk mendorong penyelesaian konflik tersebut?",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TWK • Nasionalisme",
        "body": "Simak konteks soal secara utuh terlebih dahulu."
      }
    },
    {
      "id": "S2",
      "phase": "soal_dan_opsi",
      "type": "show_options_pause",
      "start_sec": 15.0,
      "end_sec": 26.0,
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
        "countdown_start_sec": 22.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 26.0,
      "end_sec": 41.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci arah Nasionalisme selalu menjaga identitas bangsa dan politik luar negeri bebas aktif yang damai. Di soal ini, kuncinya ada pada frasa politik luar negeri dan mendorong penyelesaian konflik. Jadi target kita jelas: cari jalur diplomasi damai yang menyentuh akar penyelesaian konflik.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "politik luar negeri",
            "trigger_word": "politik"
          },
          {
            "phrase": "mendorong penyelesaian konflik",
            "trigger_word": "penyelesaian"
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
        "heading": "Tahap 1 • Kompas Nasionalisme",
        "theme_compass": "Kunci arah: jaga empat urutan sikap kebangsaan dan politik bebas aktif yang damai.",
        "question_signals": [
          {
            "label": "Konteks",
            "value": "Politik luar negeri bebas aktif"
          },
          {
            "label": "Fokus Soal",
            "value": "Mendorong penyelesaian konflik"
          }
        ],
        "action_target": "Target: Jalur diplomasi resmi yang damai untuk menyelesaikan konflik."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 41.0,
      "end_sec": 65.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang sapu urut dari A sampai E satu kali jalan untuk membuang jebakan ekstrem dan aksi non-damai. Opsi A mendorong PBB aktif berdiplomasi—simpan dulu. Opsi B mengirim bantuan medis kemanusiaan—positif, simpan sebagai pembanding. Opsi C mengirim bantuan militer—melanggar prinsip damai bebas aktif, coret. Opsi D memakai kata seluruh produk secara sepihak—bukan jalur penyelesaian konflik, coret. Opsi E memakai kata semua hubungan diplomatik—absolutisme yang menutup diplomasi, coret.",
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
            "phrase": "mendorong penyelesaian konflik"
          }
        ],
        "option_states": {
          "A": {
            "status": "keep_candidate",
            "tag": "Simpan • Diplomasi PBB",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "keep_candidate",
            "tag": "Simpan • Pembanding",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret • Aksi militer",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Kata absolut",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Menutup diplomasi",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Sapu Sekali Jalan (A → E)",
        "lens": "Lensa: Anti-Absolutisme • Bebas Aktif • Tujuan Konflik",
        "triage_log": [
          {
            "key": "A",
            "decision": "SIMPAN",
            "note": "Jalur diplomasi resmi di PBB"
          },
          {
            "key": "B",
            "decision": "SIMPAN",
            "note": "Positif, uji tujuan utamanya"
          },
          {
            "key": "C",
            "decision": "CORET",
            "note": "Bantuan militer melanggar damai"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Kata seluruh, aksi sepihak"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Kata semua, menutup diplomasi"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 65.0,
      "end_sec": 87.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Satu sapuan menyisakan A dan B. Keduanya sama-sama mulia, tetapi B fokus mengirim bantuan medis darurat, sedangkan A mendorong PBB aktif berdiplomasi. Lihat lagi kata kunci di soal: mendorong penyelesaian konflik. Bantuan medis meringankan derita korban, tetapi belum menghentikan pertikaian. Karena soal meminta peran penyelesaian konflik sesuai politik bebas aktif, jalur diplomasi di PBB pada Opsi A adalah kuncinya.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "mendorong penyelesaian konflik",
            "trigger_word": "penyelesaian"
          }
        ],
        "option_states": {
          "A": {
            "status": "focus_win",
            "tag": "Kunci • Diplomasi sah",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "focus_runner_up",
            "tag": "Gugur • Bantuan darurat",
            "trigger_word": "Bantuan medis"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret"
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
        "heading": "Tahap 3 • Bandingkan A dan B",
        "focus_badge": "Kunci: Tujuan Pertanyaan",
        "option_contrast": "Beda inti: B kirim bantuan medis korban — A dorong diplomasi PBB.",
        "stem_keyword_anchor": "Bukti di soal: \"mendorong penyelesaian konflik\"",
        "trap_validation": "B memang mulia dan manusiawi, tetapi fokusnya meringankan korban, bukan menghentikan konflik.",
        "winner_diff": "A cocok dengan kata kunci soal: jalur diplomasi resmi di PBB untuk menyelesaikan konflik."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 87.0,
      "end_sec": 98.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Bawa pola ini ke soal TWK lain: coret kata absolut seperti seluruh atau semua, lalu kunci arah tujuan soal. Penyelesaian konflik global sesuai bebas aktif ditempuh lewat diplomasi aktif di PBB.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "focus_win",
            "tag": "Kunci Jawaban"
          },
          "B": {
            "status": "focus_runner_up",
            "tag": "Pengecoh Kuat"
          },
          "C": {
            "status": "dimmed",
            "tag": "Gugur"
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
        "heading": "Tahap 4 • Pola Nasionalisme",
        "winner": "Kunci: Opsi A",
        "mnemonic": "Penyelesaian konflik global sesuai bebas aktif ditempuh lewat diplomasi aktif di PBB.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "Pembukaan UUD NRI 1945 Alinea ke-4 • Bebas Aktif"
      }
    }
  ]
}
```

---

## 7. CHECKLIST QA MANDIRI SEBELUM EKSPOR MP4 FINAL
Pastikan seluruh 10 poin ini terpenuhi sebelum menyerahkan file `.mp4` (`1080×1920`, H.264, `30fps`):
1. `S1` membuka dengan narasi sub tema dan membacakan 100% `stem` verbatim.
2. `S2` menampilkan seluruh 5 opsi `A–E` utuh tanpa membacakannya satu per satu, diikuti hitung mundur `4` detik.
3. Soal dan kelima opsi `A–E` **tidak pernah menghilang** dari Kartu Atas sejak `S2` hingga `S6`.
4. **Kartu Bawah (Pembahasan) memiliki lebar 100% SAMA (`984px`, sejajar kiri-kanan) dan proporsi tinggi seimbang (`624px`) dengan Kartu Atas (`816px`).**
5. `S3` menampilkan Kompas 2 Lapis (Kompas Tetap Sub Tema + syarat mutlak konsep + Sinyal Soal) + stabilo lembut pada `stem`.
6. `S4` menyapu berurutan lurus `A → B → C → D → E` sambil menyebut syarat mutlak/alasan konsep tiap opsi (tidak melompat mundur).
7. `S5` menyorot **1 titik beda nyata** antara 2 finalis, menyalakan stabilo kuning pada **kata kunci penentu di `stem`** papan atas, dan mengunci pemenang lewat prinsip konsep bahasa polos (**nol kode teknis `Klaster`/`Sumbu`/`Uji Inklusi`** di VO maupun layar).
8. Hanya 4 alat visual tenang yang dipakai (nol efek *flip*/*bounce*/*shake*/*pulse*, nol SFX ramai).
9. Profil suara VO konsisten (Tutor Bahasa Indonesia hangat, artikulatif, dan berenergi segar (~150 wpm, tidak monoton), `~150 wpm`, normalisasi `-16.0 LUFS`), aman dari margin atas `154px` & bawah `298px`.
10. Palet warna `langit_terang` (Langit Terang) konsisten dan watermark **`@langittterang`** tampil bersih dari `S1` sampai `S6` di dalam *safe zone*.
