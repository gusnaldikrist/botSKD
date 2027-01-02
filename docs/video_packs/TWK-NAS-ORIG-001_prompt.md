# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Nasionalisme (`TWK-NAS-ORIG-001`)

> Dihasilkan deterministik dari `TWK-NAS-ORIG-001.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `130s`, `332` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`130 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-NAS-ORIG-001` (TWK — Sub Tema: Nasionalisme)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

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
|  [● TWK • Sub tema: Nasionalisme]     @langittterang |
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
| **ID & Sub Tema** | `TWK-NAS-ORIG-001` · **TWK — Sub Tema: Nasionalisme** |
| **Kompas Tetap Sub Tema** | **Jaga bahasa Indonesia sebagai identitas utama dan alat pemersatu, saring unsur asing tanpa bersikap ekstrem, dan baca opsi sampai akhir.** |
| **Nilai / Konsep Dominan** | Identitas Nasional dan Bahasa Persatuan di Era Globalisasi |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) dan **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Sumbu 4 (Keutuhan Klausa & Moderasi) + Sumbu 1 (Hilirisasi Identitas Bahasa)` · Simpul: **`Klaster 1 Q3`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi D** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `UU Nomor 24 Tahun 2009 • Identitas Bahasa Indonesia sebagai Pemersatu Bangsa` |
| **Sitasi Sumber** | `[Part #1 | 03:18], [Part #1 | 04:04], [Part #12 | 20:57], Soal Orisinal Langit Terang (modifikasi pola HOTS TWK-NAS-007)` |
| **Soal Referensi Asal** | `TWK-NAS-007` (dimodifikasi orisinal bebas plagiarisme) |
| **Arsitektur Opsi HOTS** | **A:** Racun klausa akhir — memakai bahasa Indonesia di brosur tetapi membiarkan menu aplikasi tetap asing · **B:** Sikap ekstrem mutlak — melarang seluruh istilah asing meski menyulitkan tamu mancanegara · **C:** Tunduk globalisasi — menyeragamkan ke bahasa internasional dengan mengorbankan warga lokal · **D:** Kunci — mengutamakan bahasa Indonesia di papan dan aplikasi dengan bahasa asing sebagai pendamping (UU No. 24/2009) · **E:** Kedaerahan sempit — mengganti seluruhnya ke bahasa daerah sehingga melemahkan fungsi bahasa persatuan |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub tema: Nasionalisme`
- **Teks Soal (`stem`):**
  > Banyak papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah masih dipenuhi istilah asing tanpa padanan bahasa Indonesia. Akibatnya, sebagian warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan yang tersedia. Demi menjaga identitas bahasa persatuan di era globalisasi, langkah apa yang sebaiknya diambil pemerintah daerah?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Menyediakan terjemahan Indonesia pada brosur pintu masuk wisata, tetapi mempertahankan seluruh menu aplikasi dalam istilah luar negeri.
  - **B.** Melarang seluruh pemakaian istilah asing di kawasan wisata meski tamu mancanegara belum memahami penunjuk arah tanpa terjemahan.
  - **C.** Menyeragamkan papan petunjuk dan aplikasi memakai bahasa internasional agar kawasan wisata terasa lebih ramah bagi turis asing.
  - **D.** Mengutamakan bahasa Indonesia yang jelas pada papan petunjuk dan aplikasi layanan, dengan bahasa asing sebagai pendamping.
  - **E.** Mengganti seluruh petunjuk layanan dan aplikasi pemerintah daerah memakai bahasa daerah setempat agar dekat dengan budaya lokal.

---

## 5. NASKAH VOICE OVER FINAL (`130 Detik` | `332 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:24` | `24s` | *"Soal TWK, sub tema Nasionalisme. Banyak papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah masih dipenuhi istilah asing tanpa padanan bahasa Indonesia. Akibatnya, sebagian warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan yang tersedia. Demi menjaga identitas bahasa persatuan di era globalisasi, langkah apa yang sebaiknya diambil pemerintah daerah?"* | 52 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:24–00:38` | `14s` | *"Baca pilihan A sampai E di layar. Jika butuh waktu lebih lama, kamu bisa menjeda videonya dulu. Kalau sudah siap, pilih jawabanmu dalam empat detik."* | 25 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:38–01:00` | `22s` | *"Dalam Nasionalisme, bahasa Indonesia adalah identitas utama sekaligus alat pemersatu bangsa. Di era globalisasi, sikap yang tepat bukan menolak total unsur asing, melainkan mengutamakan identitas nasional secara proporsional. Di soal ini, papan wisata dan aplikasi layanan pemerintah masih penuh istilah asing sehingga warga lokal kesulitan. Targetmu jelas: cari kebijakan yang mengutamakan bahasa Indonesia di keduanya tanpa bersikap ekstrem."* | 58 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `01:00–01:34` | `34s` | *"Sekarang cek berurutan dari A sampai E memakai ciri nasionalisme yang utuh. Opsi A memberi terjemahan di brosur, tetapi mempertahankan menu aplikasi tetap asing — simpan dulu sebagai pembanding. Opsi B melarang seluruh istilah asing tanpa terjemahan — sikap ekstrem ini menyulitkan tamu, coret. Opsi C menyeragamkan semuanya ke bahasa internasional — ini mengorbankan warga lokal dan identitas bangsa, coret. Opsi D mengutamakan bahasa Indonesia di keduanya dengan pendamping bahasa asing — simpan sebagai kandidat kuat. Opsi E mengganti semuanya ke bahasa daerah — ini melemahkan fungsi bahasa Indonesia bagi warga luar daerah, coret."* | 94 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:34–02:00` | `26s` | *"Sekarang bandingkan A dan D. Keduanya sama-sama menyebut bahasa Indonesia. Bedanya, A membiarkan menu aplikasi tetap asing, sedangkan D mengutamakan bahasa Indonesia di papan dan aplikasi. Lihat kata kunci di soal: papan wisata dan aplikasi layanan, lalu warga lokal kesulitan memahami alur layanan. Di Opsi A, bagian akhirnya membiarkan kesulitan warga di aplikasi tetap terjadi. Opsi D menjaga identitas bahasa nasional di keduanya tanpa bersikap ekstrem kepada tamu asing. Jadi A gugur. Jawabannya Opsi D."* | 75 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `02:00–02:10` | `10s` | *"Ingat pola Nasionalisme ini untuk soal lain. Utamakan bahasa Indonesia sebagai identitas pemersatu tanpa bersikap ekstrem menolak bahasa asing. Selalu baca opsi sampai kalimat akhir agar tidak terkecoh."* | 28 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:24`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub tema: Nasionalisme` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Nasionalisme` — *"Simak cerita soal ini sampai selesai."*.

#### **S2 (`00:24–00:38`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih jawabanmu (A sampai E)`, instruksi *"Ambil waktu kalau perlu — kamu bisa menjeda videonya dulu."*, dan bar hitung mundur tenang `4` detik mulai detik `34`.

#### **S3 (`00:38–01:00`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah"` (saat VO mengucap `"papan"`), `"warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan"` (saat VO mengucap `"kesulitan"`), `"identitas bahasa persatuan di era globalisasi"` (saat VO mengucap `"globalisasi"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Nasionalisme`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Kunci arah: utamakan bahasa Indonesia sebagai identitas pemersatu, dan saring unsur asing tanpa sikap ekstrem.`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Lokasi masalah:** Papan wisata dan aplikasi layanan penuh istilah asing
  - **Dampak warga:** Warga lokal kesulitan memahami keselamatan dan alur layanan
  - **Prinsip utama:** Utamakan bahasa Indonesia tanpa menolak tamu asing
  - **Target Aksi:** `Target: kebijakan yang mengutamakan bahasa Indonesia di papan dan aplikasi secara seimbang.`

#### **S4 (`01:00–01:34`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Saringan: identitas bahasa utama, anti-ekstrem, dan keutuhan kalimat`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `SIMPAN` | Pakai bahasa Indonesia, cek klausa akhirnya | Bingkai Biru Langit `#0F6CBD` (`Simpan • Cek bagian akhir`) | `Opsi A` |
| **Opsi B** | `CORET` | Larangan total bersikap ekstrem bagi tamu | Redup `opacity: 0.38` + garis coret tipis (`Coret • Sikap ekstrem`) | `Opsi B` |
| **Opsi C** | `CORET` | Menyerah pada asing, korbankan warga lokal | Redup `opacity: 0.38` + garis coret tipis (`Coret • Korbankan identitas`) | `Opsi C` |
| **Opsi D** | `SIMPAN` | Utamakan bahasa Indonesia, asing pendamping | Bingkai Biru Langit `#0F6CBD` (`Simpan • Seimbang`) | `Opsi D` |
| **Opsi E** | `CORET` | Melemahkan fungsi bahasa persatuan lintas daerah | Redup `opacity: 0.38` + garis coret tipis (`Coret • Sempit kedaerahan`) | `Opsi E` |

#### **S5 (`01:34–02:00`) — Tahap 3: Adu 2 Finalis (`Opsi D` dibandingkan `Opsi A`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah"`, `"warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi A** (`Gugur • Klausa akhir kontradiktif`) dan bingkai Emerald `#059669` pada **Opsi D** (`Kunci • Identitas utama`).
- **Zona Bawah (`Tahap 3 • Bandingkan A dan D` · Pill Kanan: `Kunci: utuh dan proporsional`):**
  - **Titik Beda 2 Opsi:** `Beda inti: A biarkan menu aplikasi tetap asing — D utamakan bahasa Indonesia di papan dan aplikasi.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "papan petunjuk dan aplikasi layanan" serta "warga lokal kesulitan memahami alur layanan"`
  - **Validasi Jebakan (Kotak Amber):** `A terasa benar di awal, tetapi bagian akhirnya membiarkan masalah utama di aplikasi tetap terjadi.`
  - **Pembeda Pemenang (Kotak Emerald):** `D menempatkan bahasa Indonesia sebagai bahasa utama di keduanya dengan bahasa asing sebagai pendamping.`

#### **S6 (`02:00–02:10`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Pengecoh kuat`, `B: Gugur`, `C: Gugur`, `D: Kunci jawaban`, `E: Gugur`.
- **Zona Bawah (`Tahap 4 • Pola Nasionalisme`):**
  - **Pemenang:** `Kunci: Opsi D`
  - **Jembatan Keledai (`Mnemonic`):** `"Utamakan bahasa Indonesia tanpa bersikap ekstrem menolak asing. Baca opsi sampai akhir untuk menangkap kalimat pengkhianat."`
  - **Badge & Rujukan:** `Aturan Baku` · `UU Nomor 24 Tahun 2009 • Identitas Bahasa Indonesia sebagai Pemersatu Bangsa`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TWK-NAS-ORIG-001",
  "domain": "TWK",
  "subskill": "TWK-NAS",
  "sub_theme_name": "Nasionalisme",
  "subskill_label": "TWK • Nasionalisme",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 130,
    "platform_targets": [
      "tiktok",
      "youtube_shorts",
      "instagram_reels"
    ],
    "layout": "portrait_equal_width_stacked_study_board",
    "equal_card_width": true,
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
    "vo_file": "audio/TWK-NAS-ORIG-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-NAS-ORIG-001_words.json",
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
    "theme_compass": "Jaga bahasa Indonesia sebagai identitas utama dan alat pemersatu, saring unsur asing tanpa bersikap ekstrem, dan baca opsi sampai akhir.",
    "dominant_value": "Identitas Nasional dan Bahasa Persatuan di Era Globalisasi",
    "discriminator_axis": "Sumbu 4 (Keutuhan Klausa & Moderasi) + Sumbu 1 (Hilirisasi Identitas Bahasa)",
    "decision_tree_node": "Klaster 1 Q3",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "UU Nomor 24 Tahun 2009 • Identitas Bahasa Indonesia sebagai Pemersatu Bangsa",
    "source_question_id": "TWK-NAS-007",
    "distractor_design": {
      "A": "Racun klausa akhir — memakai bahasa Indonesia di brosur tetapi membiarkan menu aplikasi tetap asing",
      "B": "Sikap ekstrem mutlak — melarang seluruh istilah asing meski menyulitkan tamu mancanegara",
      "C": "Tunduk globalisasi — menyeragamkan ke bahasa internasional dengan mengorbankan warga lokal",
      "D": "Kunci — mengutamakan bahasa Indonesia di papan dan aplikasi dengan bahasa asing sebagai pendamping (UU No. 24/2009)",
      "E": "Kedaerahan sempit — mengganti seluruhnya ke bahasa daerah sehingga melemahkan fungsi bahasa persatuan"
    },
    "citations": [
      "[Part #1 | 03:18]",
      "[Part #1 | 04:04]",
      "[Part #12 | 20:57]",
      "Soal Orisinal Langit Terang (modifikasi pola HOTS TWK-NAS-007)"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub tema: Nasionalisme",
    "stem": "Banyak papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah masih dipenuhi istilah asing tanpa padanan bahasa Indonesia. Akibatnya, sebagian warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan yang tersedia. Demi menjaga identitas bahasa persatuan di era globalisasi, langkah apa yang sebaiknya diambil pemerintah daerah?",
    "options": [
      {
        "key": "A",
        "text": "Menyediakan terjemahan Indonesia pada brosur pintu masuk wisata, tetapi mempertahankan seluruh menu aplikasi dalam istilah luar negeri.",
        "is_correct": false
      },
      {
        "key": "B",
        "text": "Melarang seluruh pemakaian istilah asing di kawasan wisata meski tamu mancanegara belum memahami penunjuk arah tanpa terjemahan.",
        "is_correct": false
      },
      {
        "key": "C",
        "text": "Menyeragamkan papan petunjuk dan aplikasi memakai bahasa internasional agar kawasan wisata terasa lebih ramah bagi turis asing.",
        "is_correct": false
      },
      {
        "key": "D",
        "text": "Mengutamakan bahasa Indonesia yang jelas pada papan petunjuk dan aplikasi layanan, dengan bahasa asing sebagai pendamping.",
        "is_correct": true
      },
      {
        "key": "E",
        "text": "Mengganti seluruh petunjuk layanan dan aplikasi pemerintah daerah memakai bahasa daerah setempat agar dekat dengan budaya lokal.",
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
      "end_sec": 24.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TWK, sub tema Nasionalisme. Banyak papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah masih dipenuhi istilah asing tanpa padanan bahasa Indonesia. Akibatnya, sebagian warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan yang tersedia. Demi menjaga identitas bahasa persatuan di era globalisasi, langkah apa yang sebaiknya diambil pemerintah daerah?",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TWK • Nasionalisme",
        "body": "Simak cerita soal ini sampai selesai."
      }
    },
    {
      "id": "S2",
      "phase": "soal_dan_opsi",
      "type": "show_options_pause",
      "start_sec": 24.0,
      "end_sec": 38.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Baca pilihan A sampai E di layar. Jika butuh waktu lebih lama, kamu bisa menjeda videonya dulu. Kalau sudah siap, pilih jawabanmu dalam empat detik.",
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
        "heading": "Pilih jawabanmu (A sampai E)",
        "body": "Ambil waktu kalau perlu — kamu bisa menjeda videonya dulu.",
        "countdown_sec": 4,
        "countdown_start_sec": 34.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 38.0,
      "end_sec": 60.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Dalam Nasionalisme, bahasa Indonesia adalah identitas utama sekaligus alat pemersatu bangsa. Di era globalisasi, sikap yang tepat bukan menolak total unsur asing, melainkan mengutamakan identitas nasional secara proporsional. Di soal ini, papan wisata dan aplikasi layanan pemerintah masih penuh istilah asing sehingga warga lokal kesulitan. Targetmu jelas: cari kebijakan yang mengutamakan bahasa Indonesia di keduanya tanpa bersikap ekstrem.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah",
            "trigger_word": "papan"
          },
          {
            "phrase": "warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan",
            "trigger_word": "kesulitan"
          },
          {
            "phrase": "identitas bahasa persatuan di era globalisasi",
            "trigger_word": "globalisasi"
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
        "theme_compass": "Kunci arah: utamakan bahasa Indonesia sebagai identitas pemersatu, dan saring unsur asing tanpa sikap ekstrem.",
        "question_signals": [
          {
            "label": "Lokasi masalah",
            "value": "Papan wisata dan aplikasi layanan penuh istilah asing"
          },
          {
            "label": "Dampak warga",
            "value": "Warga lokal kesulitan memahami keselamatan dan alur layanan"
          },
          {
            "label": "Prinsip utama",
            "value": "Utamakan bahasa Indonesia tanpa menolak tamu asing"
          }
        ],
        "action_target": "Target: kebijakan yang mengutamakan bahasa Indonesia di papan dan aplikasi secara seimbang."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 60.0,
      "end_sec": 94.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang cek berurutan dari A sampai E memakai ciri nasionalisme yang utuh. Opsi A memberi terjemahan di brosur, tetapi mempertahankan menu aplikasi tetap asing — simpan dulu sebagai pembanding. Opsi B melarang seluruh istilah asing tanpa terjemahan — sikap ekstrem ini menyulitkan tamu, coret. Opsi C menyeragamkan semuanya ke bahasa internasional — ini mengorbankan warga lokal dan identitas bangsa, coret. Opsi D mengutamakan bahasa Indonesia di keduanya dengan pendamping bahasa asing — simpan sebagai kandidat kuat. Opsi E mengganti semuanya ke bahasa daerah — ini melemahkan fungsi bahasa Indonesia bagi warga luar daerah, coret.",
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
            "phrase": "identitas bahasa persatuan di era globalisasi"
          }
        ],
        "option_states": {
          "A": {
            "status": "keep_candidate",
            "tag": "Simpan • Cek bagian akhir",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret • Sikap ekstrem",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret • Korbankan identitas",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "keep_candidate",
            "tag": "Simpan • Seimbang",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Sempit kedaerahan",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Cek berurutan (A sampai E)",
        "lens": "Saringan: identitas bahasa utama, anti-ekstrem, dan keutuhan kalimat",
        "triage_log": [
          {
            "key": "A",
            "decision": "SIMPAN",
            "note": "Pakai bahasa Indonesia, cek klausa akhirnya"
          },
          {
            "key": "B",
            "decision": "CORET",
            "note": "Larangan total bersikap ekstrem bagi tamu"
          },
          {
            "key": "C",
            "decision": "CORET",
            "note": "Menyerah pada asing, korbankan warga lokal"
          },
          {
            "key": "D",
            "decision": "SIMPAN",
            "note": "Utamakan bahasa Indonesia, asing pendamping"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Melemahkan fungsi bahasa persatuan lintas daerah"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 94.0,
      "end_sec": 120.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Sekarang bandingkan A dan D. Keduanya sama-sama menyebut bahasa Indonesia. Bedanya, A membiarkan menu aplikasi tetap asing, sedangkan D mengutamakan bahasa Indonesia di papan dan aplikasi. Lihat kata kunci di soal: papan wisata dan aplikasi layanan, lalu warga lokal kesulitan memahami alur layanan. Di Opsi A, bagian akhirnya membiarkan kesulitan warga di aplikasi tetap terjadi. Opsi D menjaga identitas bahasa nasional di keduanya tanpa bersikap ekstrem kepada tamu asing. Jadi A gugur. Jawabannya Opsi D.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "papan petunjuk di kawasan wisata dan aplikasi layanan pemerintah daerah",
            "trigger_word": "papan"
          },
          {
            "phrase": "warga lokal kesulitan memahami petunjuk keselamatan dan alur layanan",
            "trigger_word": "kesulitan"
          }
        ],
        "option_states": {
          "A": {
            "status": "focus_runner_up",
            "tag": "Gugur • Klausa akhir kontradiktif",
            "trigger_word": "A gugur"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "D": {
            "status": "focus_win",
            "tag": "Kunci • Identitas utama",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 3 • Bandingkan A dan D",
        "focus_badge": "Kunci: utuh dan proporsional",
        "option_contrast": "Beda inti: A biarkan menu aplikasi tetap asing — D utamakan bahasa Indonesia di papan dan aplikasi.",
        "stem_keyword_anchor": "Kata kunci soal: \"papan petunjuk dan aplikasi layanan\" serta \"warga lokal kesulitan memahami alur layanan\"",
        "trap_validation": "A terasa benar di awal, tetapi bagian akhirnya membiarkan masalah utama di aplikasi tetap terjadi.",
        "winner_diff": "D menempatkan bahasa Indonesia sebagai bahasa utama di keduanya dengan bahasa asing sebagai pendamping."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 120.0,
      "end_sec": 130.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Ingat pola Nasionalisme ini untuk soal lain. Utamakan bahasa Indonesia sebagai identitas pemersatu tanpa bersikap ekstrem menolak bahasa asing. Selalu baca opsi sampai kalimat akhir agar tidak terkecoh.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "focus_runner_up",
            "tag": "Pengecoh kuat"
          },
          "B": {
            "status": "dimmed",
            "tag": "Gugur"
          },
          "C": {
            "status": "dimmed",
            "tag": "Gugur"
          },
          "D": {
            "status": "focus_win",
            "tag": "Kunci jawaban"
          },
          "E": {
            "status": "dimmed",
            "tag": "Gugur"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 4 • Pola Nasionalisme",
        "winner": "Kunci: Opsi D",
        "mnemonic": "Utamakan bahasa Indonesia tanpa bersikap ekstrem menolak asing. Baca opsi sampai akhir untuk menangkap kalimat pengkhianat.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "UU Nomor 24 Tahun 2009 • Identitas Bahasa Indonesia sebagai Pemersatu Bangsa"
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
