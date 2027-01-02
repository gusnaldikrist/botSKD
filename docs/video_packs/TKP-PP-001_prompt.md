# Prompt Komprehensif Siap Eksekusi — Video Explainer TKP Pelayanan Publik (`TKP-PP-001`)

> Dihasilkan deterministik dari `TKP-PP-001.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `104s`, `255` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`104 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TKP-PP-001` (TKP — Sub Tema: Pelayanan Publik)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

---

## 1. FILOSOFI & 6 ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Tanpa Karakter / Tanpa Gimmick:** Fokus penuh pada papan belajar editorial yang bersih (*Clean Study-Board*). Tidak ada ilustrasi tokoh manusia.
2. **Pembuka Sub Tema + Baca `stem` Utuh, DILARANG Membacakan Semua Opsi `A–E`:**
   - `S1` dibuka dengan narasi sub tema (`"Soal TKP, sub tema Pelayanan Publik."`), lalu membacakan **100% teks `stem` secara verbatim** tanpa dipotong.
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
|  [● TKP • Sub Tema: Pelayanan Publik]     @langittterang |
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
| **ID & Sub Tema** | `TKP-PP-001` · **TKP — Sub Tema: Pelayanan Publik** |
| **Kompas Tetap Sub Tema** | **Ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas sekarang.** |
| **Nilai / Konsep Dominan** | Berorientasi Pelayanan |
| **Lensa & Framework** | **Tiga Saringan (`aturan, solusi, dan ketuntasan`)** dan **Duel Poin 5 dibandingkan Poin 4** (`09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`) |
| **Sumbu & Simpul Pembeda** | `Sumbu 3 (Batas Peran, Kewenangan & Jalur Resmi) & Sumbu 4 (Urgensi)` · Simpul: **`Klaster 1 Q4`** |
| **Kunci / Skor** | Skor A–E: **A = 5** · **C = 4** · **B = 3** · **D = 2** · **E = 1** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `UU ASN No. 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan)` |
| **Sitasi Sumber** | `[V025 | 2023 | 03:32], [V025 | 2023 | 04:33]` |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TKP • Sub Tema: Pelayanan Publik`
- **Teks Soal (`stem`):**
  > Anda bertugas sebagai petugas loket pelayanan terpadu yang sedang merekap laporan harian yang tenggatnya masih akhir pekan. Tiba-tiba seorang warga datang ke meja Anda dengan wajah kecewa karena berkas permohonannya tertunda sejak pagi. Bagaimana sikap Anda menghadapi situasi tersebut?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Menghentikan sejenak rekapitulasi laporan harian, menyapa warga dengan ramah, dan langsung melayani keluhan berkasnya sampai tuntas.
  - **B.** Meminta bantuan rekan loket sebelah yang sama-sama sibuk agar mau menangani keluhan warga tersebut sementara waktu.
  - **C.** Menyelesaikan rekapitulasi laporan harian terlebih dahulu supaya seluruh pekerjaan administrasi meja loket beres sebelum menerima aduan.
  - **D.** Menyarankan warga untuk menunggu di ruang tunggu sambil mengisi buku tamu karena petugas loket sedang fokus menyusun laporan.
  - **E.** Menyampaikan dengan nada datar bahwa seluruh antrean aduan baru dibuka kembali setelah jam istirahat siang selesai.

---

## 5. NASKAH VOICE OVER FINAL (`104 Detik` | `255 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:19` | `19s` | *"Soal TKP, sub tema Pelayanan Publik. Anda bertugas sebagai petugas loket pelayanan terpadu yang sedang merekap laporan harian yang tenggatnya masih akhir pekan. Tiba-tiba seorang warga datang ke meja Anda dengan wajah kecewa karena berkas permohonannya tertunda sejak pagi. Bagaimana sikap Anda menghadapi situasi tersebut?"* | 45 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:19–00:31` | `12s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik."* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:31–00:46` | `15s` | *"Kunci Pelayanan Publik selalu sama: ramah, ikut batas tugas, dan layani tuntas sekarang. Di soal ini, peranmu petugas loket, laporan masih akhir pekan, sementara warga sudah menunggu. Targetmu jelas: layani keluhan warga langsung sekarang tanpa menunda."* | 36 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:46–01:09` | `23s` | *"Sekarang sapu berurutan dari A sampai E satu kali jalan dengan Tiga Saringan: Aturan, Solusi, dan Ketuntasan. Opsi A langsung melayani tuntas—simpan dulu. Opsi B melempar ke rekan yang sama sibuk—gagal solusi, coret. Opsi C berniat melayani setelah rekap beres—simpan sebagai pembanding. Opsi D hanya menyuruh menunggu tanpa kepastian—pasif, coret. Opsi E menolak dengan nada datar di jam kerja—gagal aturan layanan, coret."* | 62 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:09–01:33` | `24s` | *"Satu sapuan menyisakan A dan C. Keduanya sama-sama berniat membantu warga, tetapi C menunda sampai rekap beres, sedangkan A langsung melayani sekarang. Lihat kata kunci di soal: tugasmu petugas loket, rekap masih akhir pekan, sementara berkas warga tertunda sejak pagi. Dalam Pelayanan Publik, kebutuhan warga di depan meja mengalahkan pekerjaan yang tenggatnya masih longgar. Menunda warga membuat C turun ke Poin 4, sedangkan A langsung menuntaskan keluhan: Poin 5."* | 69 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:33–01:44` | `11s` | *"Bawa kompas Pelayanan Publik ini ke soal lain: jaga batas tugas dan dahulukan yang mendesak. Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang."* | 25 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:19`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TKP • Sub Tema: Pelayanan Publik` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TKP • Pelayanan Publik` — *"Simak kasus soal secara utuh terlebih dahulu."*.

#### **S2 (`00:19–00:31`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih Jawabanmu (A–E)`, instruksi *"Jeda video bila perlu waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `27`.

#### **S3 (`00:31–00:46`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"petugas loket pelayanan terpadu"` (saat VO mengucap `"petugas"`), `"tenggatnya masih akhir pekan"` (saat VO mengucap `"akhir"`), `"berkas permohonannya tertunda sejak pagi"` (saat VO mengucap `"menunggu"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Pelayanan Publik`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Kunci arah: ramah, ikut batas tugas, cek data dulu, layani sampai tuntas sekarang.`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Peran:** Petugas loket — layani langsung sendiri
  - **Waktu:** Warga sekarang lebih mendesak daripada rekap akhir pekan
  - **Target Aksi:** `Target: layani keluhan warga langsung sekarang tanpa menunda.`

#### **S4 (`00:46–01:09`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Lensa: Aturan • Solusi • Ketuntasan`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `SIMPAN` | Langsung layani tuntas | Bingkai Biru Langit `#0F6CBD` (`Simpan • Kandidat`) | `Opsi A` |
| **Opsi B** | `CORET` | Lempar tugas ke rekan sibuk | Redup `opacity: 0.38` + garis coret tipis (`Coret • Lempar tugas`) | `Opsi B` |
| **Opsi C** | `SIMPAN` | Berniat layani, cek urutan | Bingkai Biru Langit `#0F6CBD` (`Simpan • Pembanding`) | `Opsi C` |
| **Opsi D** | `CORET` | Menunggu tanpa kepastian | Redup `opacity: 0.38` + garis coret tipis (`Coret • Pasif menunda`) | `Opsi D` |
| **Opsi E** | `CORET` | Menolak di jam kerja aktif | Redup `opacity: 0.38` + garis coret tipis (`Coret • Tolak layanan`) | `Opsi E` |

#### **S5 (`01:09–01:33`) — Tahap 3: Adu 2 Finalis (`Opsi A` dibandingkan `Opsi C`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"tenggatnya masih akhir pekan"`, `"berkas permohonannya tertunda sejak pagi"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi C** (`Poin 4 • Urutan keliru`) dan bingkai Emerald `#059669` pada **Opsi A** (`Poin 5 • Optimal`).
- **Zona Bawah (`Tahap 3 • Bandingkan A dan C` · Pill Kanan: `Kunci: prioritas mendesak`):**
  - **Titik Beda 2 Opsi:** `Beda inti: C membereskan rekap dulu — A langsung melayani warga sekarang.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "tenggatnya masih akhir pekan" dan "tertunda sejak pagi"`
  - **Validasi Jebakan (Kotak Amber):** `C terasa tertib, tetapi menunda warga yang sudah menunggu sejak pagi demi rekap longgar.`
  - **Pembeda Pemenang (Kotak Emerald):** `A sesuai peran petugas loket: dahulukan kebutuhan warga yang mendesak sekarang.`

#### **S6 (`01:33–01:44`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Poin 5 • Kunci`, `B: Poin 3`, `C: Poin 4`, `D: Poin 2`, `E: Poin 1`.
- **Zona Bawah (`Tahap 4 • Pola Pelayanan Publik`):**
  - **Pemenang:** `Kunci: Opsi A (Poin 5)`
  - **Jembatan Keledai (`Mnemonic`):** `"Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang."`
  - **Badge & Rujukan:** `Aturan Baku` · `UU ASN No. 20/2023 • BerAKHLAK (Berorientasi Pelayanan)`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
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
    "vo_file": "audio/TKP-PP-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TKP-PP-001_words.json",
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
    "theme_compass": "Ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas sekarang.",
    "dominant_value": "Berorientasi Pelayanan",
    "discriminator_axis": "Sumbu 3 (Batas Peran, Kewenangan & Jalur Resmi) & Sumbu 4 (Urgensi)",
    "decision_tree_node": "Klaster 1 Q4",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "UU ASN No. 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan)",
    "citations": [
      "[V025 | 2023 | 03:32]",
      "[V025 | 2023 | 04:33]"
    ]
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
      "vo_text": "Kunci Pelayanan Publik selalu sama: ramah, ikut batas tugas, dan layani tuntas sekarang. Di soal ini, peranmu petugas loket, laporan masih akhir pekan, sementara warga sudah menunggu. Targetmu jelas: layani keluhan warga langsung sekarang tanpa menunda.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "petugas loket pelayanan terpadu",
            "trigger_word": "petugas"
          },
          {
            "phrase": "tenggatnya masih akhir pekan",
            "trigger_word": "akhir"
          },
          {
            "phrase": "berkas permohonannya tertunda sejak pagi",
            "trigger_word": "menunggu"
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
        "heading": "Tahap 1 • Kompas Pelayanan Publik",
        "theme_compass": "Kunci arah: ramah, ikut batas tugas, cek data dulu, layani sampai tuntas sekarang.",
        "question_signals": [
          {
            "label": "Peran",
            "value": "Petugas loket — layani langsung sendiri"
          },
          {
            "label": "Waktu",
            "value": "Warga sekarang lebih mendesak daripada rekap akhir pekan"
          }
        ],
        "action_target": "Target: layani keluhan warga langsung sekarang tanpa menunda."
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
        "scan_order": [
          "A",
          "B",
          "C",
          "D",
          "E"
        ],
        "stem_highlights": [
          {
            "phrase": "petugas loket pelayanan terpadu"
          }
        ],
        "option_states": {
          "A": {
            "status": "keep_candidate",
            "tag": "Simpan • Kandidat",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret • Lempar tugas",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "keep_candidate",
            "tag": "Simpan • Pembanding",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Pasif menunda",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Tolak layanan",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Sapu Sekali Jalan (A → E)",
        "lens": "Lensa: Aturan • Solusi • Ketuntasan",
        "triage_log": [
          {
            "key": "A",
            "decision": "SIMPAN",
            "note": "Langsung layani tuntas"
          },
          {
            "key": "B",
            "decision": "CORET",
            "note": "Lempar tugas ke rekan sibuk"
          },
          {
            "key": "C",
            "decision": "SIMPAN",
            "note": "Berniat layani, cek urutan"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Menunggu tanpa kepastian"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Menolak di jam kerja aktif"
          }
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
      "vo_text": "Satu sapuan menyisakan A dan C. Keduanya sama-sama berniat membantu warga, tetapi C menunda sampai rekap beres, sedangkan A langsung melayani sekarang. Lihat kata kunci di soal: tugasmu petugas loket, rekap masih akhir pekan, sementara berkas warga tertunda sejak pagi. Dalam Pelayanan Publik, kebutuhan warga di depan meja mengalahkan pekerjaan yang tenggatnya masih longgar. Menunda warga membuat C turun ke Poin 4, sedangkan A langsung menuntaskan keluhan: Poin 5.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "tenggatnya masih akhir pekan",
            "trigger_word": "akhir"
          },
          {
            "phrase": "berkas permohonannya tertunda sejak pagi",
            "trigger_word": "tertunda"
          }
        ],
        "option_states": {
          "A": {
            "status": "focus_win",
            "tag": "Poin 5 • Optimal",
            "trigger_word": "Poin 5"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "C": {
            "status": "focus_near_miss",
            "tag": "Poin 4 • Urutan keliru",
            "trigger_word": "Poin 4"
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
        "heading": "Tahap 3 • Bandingkan A dan C",
        "focus_badge": "Kunci: prioritas mendesak",
        "option_contrast": "Beda inti: C membereskan rekap dulu — A langsung melayani warga sekarang.",
        "stem_keyword_anchor": "Kata kunci soal: \"tenggatnya masih akhir pekan\" dan \"tertunda sejak pagi\"",
        "trap_validation": "C terasa tertib, tetapi menunda warga yang sudah menunggu sejak pagi demi rekap longgar.",
        "winner_diff": "A sesuai peran petugas loket: dahulukan kebutuhan warga yang mendesak sekarang."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 93.0,
      "end_sec": 104.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Bawa kompas Pelayanan Publik ini ke soal lain: jaga batas tugas dan dahulukan yang mendesak. Sebagai petugas loket, tunda kerja longgar dan layani warga sekarang.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "focus_win",
            "tag": "Poin 5 • Kunci"
          },
          "B": {
            "status": "dimmed",
            "tag": "Poin 3"
          },
          "C": {
            "status": "focus_near_miss",
            "tag": "Poin 4"
          },
          "D": {
            "status": "dimmed",
            "tag": "Poin 2"
          },
          "E": {
            "status": "dimmed",
            "tag": "Poin 1"
          }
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
