# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Integritas (`TWK-INT-ORIG-001`)

> Dihasilkan deterministik dari `TWK-INT-ORIG-001.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `118s`, `310` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`118 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-INT-ORIG-001` (TWK — Sub Tema: Integritas)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

---

## 1. FILOSOFI & 6 ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Tanpa Karakter / Tanpa Gimmick:** Fokus penuh pada papan belajar editorial yang bersih (*Clean Study-Board*). Tidak ada ilustrasi tokoh manusia.
2. **Pembuka Sub Tema + Baca `stem` Utuh, DILARANG Membacakan Semua Opsi `A–E`:**
   - `S1` dibuka dengan narasi sub tema (`"Soal TWK, sub tema Integritas."`), lalu membacakan **100% teks `stem` secara verbatim** tanpa dipotong.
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
|  [● TWK • Sub Tema: Integritas]     @langittterang |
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
| **ID & Sub Tema** | `TWK-INT-ORIG-001` · **TWK — Sub Tema: Integritas** |
| **Kompas Tetap Sub Tema** | **Uji syarat mutlak 9 nilai (Berani butuh bahaya; Adil butuh wewenang memutus; Sederhana butuh pembanding biaya; Disiplin taat aturan; Jujur keterbukaan fakta) dan ikuti ide pokok.** |
| **Nilai / Konsep Dominan** | Sembilan Nilai Integritas (Nilai Etos Kerja: Sederhana) |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) dan **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Klaster 2 Q4 & Sumbu 6 (Gerbang Syarat Perlu 9 Nilai Integritas + Ide Pokok)` · Simpul: **`Klaster 2 Q4`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi C** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `Sembilan Nilai Integritas KPK (Disiplin, Jujur, Tanggung Jawab, Mandiri, Kerja Keras, Sederhana, Berani, Adil, Peduli)` |
| **Sitasi Sumber** | `Soal Orisinal Langit Terang (pola Klaster 2 Q4 & 08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md)` |
| **Soal Referensi Asal** | `TWK-INT-002` (dimodifikasi orisinal bebas plagiarisme) |
| **Arsitektur Opsi HOTS** | **A:** Terkecoh latar awal — Disiplin taat jadwal rapat benar sebagai latar, bukan ide pokok pilihan hemat · **B:** Nilai positif tanpa syarat mutlak — Berani menuntut ancaman atau bahaya nyata · **C:** Kunci — Sederhana memenuhi syarat pembanding biaya (berhak bisnis, memilih ekonomi) · **D:** Nilai positif tanpa syarat mutlak — Adil menuntut wewenang memutus perkara antarpihak · **E:** Salah fokus nilai — Jujur menguji keterbukaan fakta atau tolak suap, bukan pilihan hidup hemat |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub Tema: Integritas`
- **Teks Soal (`stem`):**
  > Saat bertugas menghadiri rapat koordinasi nasional, Bu Rina berhak memakai tiket pesawat kelas bisnis dan hotel bintang lima sesuai pagu perjalanan kantor. Meski demikian, ia memilih tiket kelas ekonomi serta penginapan berbiaya jauh lebih rendah agar dana publik tetap hemat sambil menuntaskan agenda rapat. Sikap integritas apa yang paling jelas tampak dari keputusan Bu Rina?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Disiplin sebab ia hadir penuh mengikuti rangkaian rapat kerja tepat sesuai aturan jadwal dinas.
  - **B.** Berani karena ia mengambil keputusan yang berbeda dari kebiasaan perjalanan dinas pejabat lain.
  - **C.** Sederhana sebab ia rela turun ke kelas ekonomi demi berhemat walau pagu kelas bisnis tersedia.
  - **D.** Adil sebab ia menyamakan fasilitas perjalanannya dengan standar pegawai biasa agar tidak istimewa.
  - **E.** Jujur sebab ia tidak mengambil keuntungan pribadi dari selisih harga tiket bisnis dan ekonomi.

---

## 5. NASKAH VOICE OVER FINAL (`118 Detik` | `310 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:22` | `22s` | *"Soal TWK, sub tema Integritas. Saat bertugas menghadiri rapat koordinasi nasional, Bu Rina berhak memakai tiket pesawat kelas bisnis dan hotel bintang lima sesuai pagu perjalanan kantor. Meski demikian, ia memilih tiket kelas ekonomi serta penginapan berbiaya jauh lebih rendah agar dana publik tetap hemat sambil menuntaskan agenda rapat. Sikap integritas apa yang paling jelas tampak dari keputusan Bu Rina?"* | 60 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:22–00:33` | `11s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik."* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:33–00:53` | `20s` | *"Kunci arah Integritas memakai Gerbang Syarat Mutlak sembilan nilai: Berani butuh bahaya, Adil butuh wewenang memutus, Sederhana butuh pembanding biaya, Disiplin berarti taat aturan. Di soal ini, ada hak kelas bisnis dan hotel bintang lima dibandingkan pilihan kelas ekonomi yang lebih murah. Target kita: cari nilai yang syarat mutlaknya terpenuhi di ide pokok."* | 53 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:53–01:23` | `30s` | *"Sekarang cek berurutan dari A sampai E memakai ciri wajib tiap nilai. Opsi A disiplin berarti taat aturan jadwal — simpan dulu sebagai pembanding. Opsi B berani menuntut adanya ancaman atau bahaya — tidak ada bahaya di soal, coret. Opsi C sederhana menuntut pembanding biaya lebih murah — syarat terpenuhi penuh, simpan sebagai kandidat kuat. Opsi D adil menuntut wewenang memutus hak antarpihak — bukan tentang menyamakan tiket sendiri, coret. Opsi E jujur menguji buka fakta atau tolak suap — cerita fokus pada memilih hidup hemat, coret."* | 87 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:23–01:46` | `23s` | *"Sekarang bandingkan beda inti A dan C. Disiplin berarti taat aturan jadwal, sedangkan Sederhana mewajibkan adanya pembanding biaya atau gaya hidup. Lihat kata kunci utama di soal: berhak kelas bisnis dan hotel bintang lima, namun memilih kelas ekonomi berbiaya jauh lebih rendah. Memakai fasilitas mahal pun sebenarnya masih sesuai aturan dinas, jadi Disiplin hanya latar. Pilihan hidup bersahaja mengunci jawaban pada Opsi C, Sederhana."* | 64 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:46–01:58` | `12s` | *"Bawa aturan baku Integritas ini ke soal lain: cek syarat mutlak nilainya dulu. Ada pembanding biaya masuk Sederhana, taat aturan tanpa pembanding masuk Disiplin, ada bahaya masuk Berani."* | 28 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:22`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub Tema: Integritas` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Integritas` — *"Simak konteks soal secara utuh terlebih dahulu."*.

#### **S2 (`00:22–00:33`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih Jawabanmu (A–E)`, instruksi *"Jeda video bila perlu waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `29`.

#### **S3 (`00:33–00:53`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"kelas bisnis dan hotel bintang lima"` (saat VO mengucap `"bisnis"`), `"kelas ekonomi serta penginapan berbiaya jauh lebih rendah"` (saat VO mengucap `"murah"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas 9 Nilai Integritas`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Syarat Mutlak: Berani (bahaya) • Adil (putus perkara) • Sederhana (banding biaya) • Disiplin (taat aturan) • Jujur (buka fakta).`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Pembanding Biaya:** Hak kelas bisnis dibandingkan pilih kelas ekonomi
  - **Ide Pokok:** Memilih lebih murah agar anggaran hemat
  - **Target Aksi:** `Target: Pilih nilai integritas yang syarat mutlaknya hadir nyata di ide pokok.`

#### **S4 (`00:53–01:23`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Lensa: Gerbang Syarat Perlu 9 Nilai Integritas`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `SIMPAN` | Disiplin = taat aturan, cek ide pokok | Bingkai Biru Langit `#0F6CBD` (`Simpan • Taat aturan`) | `Opsi A` |
| **Opsi B** | `CORET` | Berani butuh bahaya atau ancaman | Redup `opacity: 0.38` + garis coret tipis (`Coret • Tanpa bahaya`) | `Opsi B` |
| **Opsi C** | `SIMPAN` | Sederhana butuh pembanding biaya | Bingkai Biru Langit `#0F6CBD` (`Simpan • Banding biaya`) | `Opsi C` |
| **Opsi D** | `CORET` | Adil butuh wewenang memutus pihak | Redup `opacity: 0.38` + garis coret tipis (`Coret • Tanpa putusan`) | `Opsi D` |
| **Opsi E** | `CORET` | Jujur fokus buka fakta atau tolak suap | Redup `opacity: 0.38` + garis coret tipis (`Coret • Bukan uji fakta`) | `Opsi E` |

#### **S5 (`01:23–01:46`) — Tahap 3: Adu 2 Finalis (`Opsi C` dibandingkan `Opsi A`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"kelas bisnis dan hotel bintang lima"`, `"kelas ekonomi serta penginapan berbiaya jauh lebih rendah"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi A** (`Gugur • Hanya latar`) dan bingkai Emerald `#059669` pada **Opsi C** (`Kunci • Sederhana`).
- **Zona Bawah (`Tahap 3 • Bandingkan C dan A` · Pill Kanan: `Kunci: pembanding biaya`):**
  - **Titik Beda 2 Opsi:** `Beda inti: A sekadar taat jadwal — C sadar memilih fasilitas jauh lebih murah.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "kelas bisnis dan hotel bintang lima" dibandingkan "kelas ekonomi berbiaya rendah"`
  - **Validasi Jebakan (Kotak Amber):** `Disiplin (A) terasa benar, tetapi memilih fasilitas mahal pun sebenarnya masih sesuai aturan dinas.`
  - **Pembeda Pemenang (Kotak Emerald):** `Sederhana (C) cocok dengan kata kunci pembanding biaya: berhak mahal, sadar memilih bersahaja.`

#### **S6 (`01:46–01:58`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Pengecoh Kuat`, `B: Gugur`, `C: Kunci Jawaban`, `D: Gugur`, `E: Gugur`.
- **Zona Bawah (`Tahap 4 • Pola 9 Nilai Integritas`):**
  - **Pemenang:** `Kunci: Opsi C (Sederhana)`
  - **Jembatan Keledai (`Mnemonic`):** `"Ada pembanding biaya masuk sederhana. Taat aturan tanpa pembanding masuk disiplin. Ada ancaman masuk berani."`
  - **Badge & Rujukan:** `Aturan Baku` · `9 Nilai Integritas KPK • Syarat Mutlak Nilai`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TWK-INT-ORIG-001",
  "domain": "TWK",
  "subskill": "TWK-INT",
  "sub_theme_name": "Integritas",
  "subskill_label": "TWK • Integritas",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 118,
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
    "vo_file": "audio/TWK-INT-ORIG-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-INT-ORIG-001_words.json",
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
    "theme_compass": "Uji syarat mutlak 9 nilai (Berani butuh bahaya; Adil butuh wewenang memutus; Sederhana butuh pembanding biaya; Disiplin taat aturan; Jujur keterbukaan fakta) dan ikuti ide pokok.",
    "dominant_value": "Sembilan Nilai Integritas (Nilai Etos Kerja: Sederhana)",
    "discriminator_axis": "Klaster 2 Q4 & Sumbu 6 (Gerbang Syarat Perlu 9 Nilai Integritas + Ide Pokok)",
    "decision_tree_node": "Klaster 2 Q4",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "Sembilan Nilai Integritas KPK (Disiplin, Jujur, Tanggung Jawab, Mandiri, Kerja Keras, Sederhana, Berani, Adil, Peduli)",
    "source_question_id": "TWK-INT-002",
    "distractor_design": {
      "A": "Terkecoh latar awal — Disiplin taat jadwal rapat benar sebagai latar, bukan ide pokok pilihan hemat",
      "B": "Nilai positif tanpa syarat mutlak — Berani menuntut ancaman atau bahaya nyata",
      "C": "Kunci — Sederhana memenuhi syarat pembanding biaya (berhak bisnis, memilih ekonomi)",
      "D": "Nilai positif tanpa syarat mutlak — Adil menuntut wewenang memutus perkara antarpihak",
      "E": "Salah fokus nilai — Jujur menguji keterbukaan fakta atau tolak suap, bukan pilihan hidup hemat"
    },
    "citations": [
      "Soal Orisinal Langit Terang (pola Klaster 2 Q4 & 08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md)"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub Tema: Integritas",
    "stem": "Saat bertugas menghadiri rapat koordinasi nasional, Bu Rina berhak memakai tiket pesawat kelas bisnis dan hotel bintang lima sesuai pagu perjalanan kantor. Meski demikian, ia memilih tiket kelas ekonomi serta penginapan berbiaya jauh lebih rendah agar dana publik tetap hemat sambil menuntaskan agenda rapat. Sikap integritas apa yang paling jelas tampak dari keputusan Bu Rina?",
    "options": [
      {
        "key": "A",
        "text": "Disiplin sebab ia hadir penuh mengikuti rangkaian rapat kerja tepat sesuai aturan jadwal dinas.",
        "is_correct": false
      },
      {
        "key": "B",
        "text": "Berani karena ia mengambil keputusan yang berbeda dari kebiasaan perjalanan dinas pejabat lain.",
        "is_correct": false
      },
      {
        "key": "C",
        "text": "Sederhana sebab ia rela turun ke kelas ekonomi demi berhemat walau pagu kelas bisnis tersedia.",
        "is_correct": true
      },
      {
        "key": "D",
        "text": "Adil sebab ia menyamakan fasilitas perjalanannya dengan standar pegawai biasa agar tidak istimewa.",
        "is_correct": false
      },
      {
        "key": "E",
        "text": "Jujur sebab ia tidak mengambil keuntungan pribadi dari selisih harga tiket bisnis dan ekonomi.",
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
      "end_sec": 22.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TWK, sub tema Integritas. Saat bertugas menghadiri rapat koordinasi nasional, Bu Rina berhak memakai tiket pesawat kelas bisnis dan hotel bintang lima sesuai pagu perjalanan kantor. Meski demikian, ia memilih tiket kelas ekonomi serta penginapan berbiaya jauh lebih rendah agar dana publik tetap hemat sambil menuntaskan agenda rapat. Sikap integritas apa yang paling jelas tampak dari keputusan Bu Rina?",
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
      "start_sec": 22.0,
      "end_sec": 33.0,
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
        "countdown_start_sec": 29.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 33.0,
      "end_sec": 53.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci arah Integritas memakai Gerbang Syarat Mutlak sembilan nilai: Berani butuh bahaya, Adil butuh wewenang memutus, Sederhana butuh pembanding biaya, Disiplin berarti taat aturan. Di soal ini, ada hak kelas bisnis dan hotel bintang lima dibandingkan pilihan kelas ekonomi yang lebih murah. Target kita: cari nilai yang syarat mutlaknya terpenuhi di ide pokok.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "kelas bisnis dan hotel bintang lima",
            "trigger_word": "bisnis"
          },
          {
            "phrase": "kelas ekonomi serta penginapan berbiaya jauh lebih rendah",
            "trigger_word": "murah"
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
        "heading": "Tahap 1 • Kompas 9 Nilai Integritas",
        "theme_compass": "Syarat Mutlak: Berani (bahaya) • Adil (putus perkara) • Sederhana (banding biaya) • Disiplin (taat aturan) • Jujur (buka fakta).",
        "question_signals": [
          {
            "label": "Pembanding Biaya",
            "value": "Hak kelas bisnis dibandingkan pilih kelas ekonomi"
          },
          {
            "label": "Ide Pokok",
            "value": "Memilih lebih murah agar anggaran hemat"
          }
        ],
        "action_target": "Target: Pilih nilai integritas yang syarat mutlaknya hadir nyata di ide pokok."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 53.0,
      "end_sec": 83.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang cek berurutan dari A sampai E memakai ciri wajib tiap nilai. Opsi A disiplin berarti taat aturan jadwal — simpan dulu sebagai pembanding. Opsi B berani menuntut adanya ancaman atau bahaya — tidak ada bahaya di soal, coret. Opsi C sederhana menuntut pembanding biaya lebih murah — syarat terpenuhi penuh, simpan sebagai kandidat kuat. Opsi D adil menuntut wewenang memutus hak antarpihak — bukan tentang menyamakan tiket sendiri, coret. Opsi E jujur menguji buka fakta atau tolak suap — cerita fokus pada memilih hidup hemat, coret.",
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
            "phrase": "kelas ekonomi serta penginapan berbiaya jauh lebih rendah"
          }
        ],
        "option_states": {
          "A": {
            "status": "keep_candidate",
            "tag": "Simpan • Taat aturan",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret • Tanpa bahaya",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "keep_candidate",
            "tag": "Simpan • Banding biaya",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Tanpa putusan",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Bukan uji fakta",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Uji Syarat Mutlak (A → E)",
        "lens": "Lensa: Gerbang Syarat Perlu 9 Nilai Integritas",
        "triage_log": [
          {
            "key": "A",
            "decision": "SIMPAN",
            "note": "Disiplin = taat aturan, cek ide pokok"
          },
          {
            "key": "B",
            "decision": "CORET",
            "note": "Berani butuh bahaya atau ancaman"
          },
          {
            "key": "C",
            "decision": "SIMPAN",
            "note": "Sederhana butuh pembanding biaya"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Adil butuh wewenang memutus pihak"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Jujur fokus buka fakta atau tolak suap"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 83.0,
      "end_sec": 106.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Sekarang bandingkan beda inti A dan C. Disiplin berarti taat aturan jadwal, sedangkan Sederhana mewajibkan adanya pembanding biaya atau gaya hidup. Lihat kata kunci utama di soal: berhak kelas bisnis dan hotel bintang lima, namun memilih kelas ekonomi berbiaya jauh lebih rendah. Memakai fasilitas mahal pun sebenarnya masih sesuai aturan dinas, jadi Disiplin hanya latar. Pilihan hidup bersahaja mengunci jawaban pada Opsi C, Sederhana.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "kelas bisnis dan hotel bintang lima",
            "trigger_word": "bisnis"
          },
          {
            "phrase": "kelas ekonomi serta penginapan berbiaya jauh lebih rendah",
            "trigger_word": "ekonomi"
          }
        ],
        "option_states": {
          "A": {
            "status": "focus_runner_up",
            "tag": "Gugur • Hanya latar",
            "trigger_word": "Disiplin"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "C": {
            "status": "focus_win",
            "tag": "Kunci • Sederhana",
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
        "heading": "Tahap 3 • Bandingkan C dan A",
        "focus_badge": "Kunci: pembanding biaya",
        "option_contrast": "Beda inti: A sekadar taat jadwal — C sadar memilih fasilitas jauh lebih murah.",
        "stem_keyword_anchor": "Kata kunci soal: \"kelas bisnis dan hotel bintang lima\" dibandingkan \"kelas ekonomi berbiaya rendah\"",
        "trap_validation": "Disiplin (A) terasa benar, tetapi memilih fasilitas mahal pun sebenarnya masih sesuai aturan dinas.",
        "winner_diff": "Sederhana (C) cocok dengan kata kunci pembanding biaya: berhak mahal, sadar memilih bersahaja."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 106.0,
      "end_sec": 118.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Bawa aturan baku Integritas ini ke soal lain: cek syarat mutlak nilainya dulu. Ada pembanding biaya masuk Sederhana, taat aturan tanpa pembanding masuk Disiplin, ada bahaya masuk Berani.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "focus_runner_up",
            "tag": "Pengecoh Kuat"
          },
          "B": {
            "status": "dimmed",
            "tag": "Gugur"
          },
          "C": {
            "status": "focus_win",
            "tag": "Kunci Jawaban"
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
        "heading": "Tahap 4 • Pola 9 Nilai Integritas",
        "winner": "Kunci: Opsi C (Sederhana)",
        "mnemonic": "Ada pembanding biaya masuk sederhana. Taat aturan tanpa pembanding masuk disiplin. Ada ancaman masuk berani.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "9 Nilai Integritas KPK • Syarat Mutlak Nilai"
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
