# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Nasionalisme (`TWK-NAS-ORIG-002`)

> Dihasilkan deterministik dari `TWK-NAS-ORIG-002.json` (`schema_version: "3.6"`, Badge: `Tips Cepat`, Durasi: `127s`, `309` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`127 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-NAS-ORIG-002` (TWK — Sub Tema: Nasionalisme)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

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
| **ID & Sub Tema** | `TWK-NAS-ORIG-002` · **TWK — Sub Tema: Nasionalisme** |
| **Kompas Tetap Sub Tema** | **Cek empat urutan sikap dari yang paling tinggi: berkorban melebihi tugas (patriotisme), tugas profesi (bela negara), simbol resmi negara (nasionalisme), lalu produk lokal atau jaga wilayah (cinta tanah air).** |
| **Nilai / Konsep Dominan** | Patriotisme dalam Urutan Empat Sikap Kebangsaan |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) dan **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Klaster 1 Q1 (Pengorbanan Harta dan Waktu Pribadi Melampaui Batas Kewajiban Profesi)` · Simpul: **`Klaster 1 Q1`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi C** |
| **Status Kepercayaan** | **`Tips Cepat`** · Rujukan: `Urutan Empat Sikap Kebangsaan (Patriotisme dan Bela Negara) • Modul Nasionalisme botSKD` |
| **Sitasi Sumber** | `[Part #12 | 08:18], [Part #12 | 10:26], [Part #12 | 12:54], [Part #35 | 02:42], Soal Orisinal Langit Terang (modifikasi pola HOTS TWK-NAS-010)` |
| **Soal Referensi Asal** | `TWK-NAS-010` (dimodifikasi orisinal bebas plagiarisme) |
| **Arsitektur Opsi HOTS** | **A:** Terkecoh latar awal cerita — mengambil profesi perawat puskesmas pada hari kerja, padahal aksi puncaknya berlangsung di luar jam tugas resmi · **B:** Salah kamar konsep kembar — memilih cinta tanah air di urutan paling dasar untuk kepedulian wilayah, belum menangkap pengorbanan pribadi · **C:** Kunci — memenuhi syarat puncak patriotisme karena merelakan uang tabungan dan hari libur melampaui batas tugas resminya · **D:** Salah kamar konsep kembar — berhenti pada unsur bahasa Indonesia sebagai simbol negara tanpa menangkap pengorbanan biaya dan waktu pribadi · **E:** Nilai positif tanpa syarat mutlak — menganggap pengorbanan sukarela di hari libur sekadar kewajiban rutin warga negara |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub tema: Nasionalisme`
- **Teks Soal (`stem`):**
  > Salma bekerja sebagai perawat puskesmas di sebuah pulau kecil pada hari kerja. Setiap hari Minggu, di luar jam tugas resminya, ia menyewa perahu memakai uang tabungan sendiri untuk mendampingi anak-anak pesisir belajar membaca bahasa Indonesia. Berdasarkan urutan sikap kebangsaan, tindakan Salma tersebut paling tepat mencerminkan...
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Bela negara karena Salma bekerja sebagai perawat puskesmas yang mengabdi bagi warga di pulau kecil.
  - **B.** Cinta tanah air karena Salma menaruh perhatian besar terhadap kemajuan anak-anak di wilayah pesisir.
  - **C.** Patriotisme karena Salma merelakan uang tabungan dan hari liburnya melampaui batas tugas resminya.
  - **D.** Nasionalisme karena Salma membimbing anak-anak pesisir agar terampil membaca dalam bahasa Indonesia.
  - **E.** Kesadaran berbangsa karena Salma menunaikan kewajiban rutin sebagai warga negara di pulau kecil tersebut.

---

## 5. NASKAH VOICE OVER FINAL (`127 Detik` | `309 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:22` | `22s` | *"Soal TWK, sub tema Nasionalisme. Salma bekerja sebagai perawat puskesmas di sebuah pulau kecil pada hari kerja. Setiap hari Minggu, di luar jam tugas resminya, ia menyewa perahu memakai uang tabungan sendiri untuk mendampingi anak-anak pesisir belajar membaca bahasa Indonesia. Berdasarkan urutan sikap kebangsaan, tindakan Salma tersebut paling tepat mencerminkan..."* | 50 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:22–00:36` | `14s` | *"Baca pilihan A sampai E di layar. Jika butuh waktu lebih lama, kamu bisa menjeda videonya dulu. Kalau sudah siap, pilih jawabanmu dalam empat detik."* | 25 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:36–01:01` | `25s` | *"Uji empat urutan sikap Nasionalisme dari yang paling tinggi. Pertama, patriotisme berupa pengorbanan melebihi tugas. Kedua, bela negara sesuai profesi. Ketiga, nasionalisme lewat simbol negara seperti bahasa. Terakhir, cinta tanah air lewat produk lokal atau wilayah. Salma memang perawat puskesmas pada hari kerja. Namun tiap Minggu di luar tugas resmi, ia memakai uang tabungan sendiri. Jadi, cari sikap tertinggi yang memuat pengorbanan pribadi."* | 63 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `01:01–01:31` | `30s` | *"Sekarang cek berurutan dari A sampai E memakai empat urutan sikap tadi. Opsi A menyebut profesi perawat puskesmas, simpan dulu sebagai pembanding. Opsi B memilih cinta tanah air di urutan dasar tanpa menangkap pengorbanan pribadi, coret. Opsi C menyebut pengorbanan uang tabungan dan hari libur di luar tugas, simpan sebagai kandidat kuat. Opsi D berhenti pada unsur bahasa Indonesia saja, coret. Opsi E menyebut kewajiban rutin warga, padahal kegiatan ini sukarela di hari libur, coret."* | 75 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:31–01:56` | `25s` | *"Sekarang bandingkan A dan C. Keduanya sama-sama melihat pengabdian nyata Salma untuk warga pulau kecil. Bedanya, A berhenti pada tugas profesinya, sedangkan C menangkap pengorbanan melampaui tugas resmi. Lihat kata kunci di soal: di luar jam tugas resminya dan memakai uang tabungan sendiri. Profesi perawat di awal cerita hanya latar kerja hari biasa. Pengorbanan uang pribadi di hari libur menaikkan sikapnya ke puncak patriotisme. Jadi A gugur. Jawabannya Opsi C."* | 70 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:56–02:07` | `11s` | *"Ingat pola Nasionalisme ini untuk soal lain. Jangan terkecoh profesi di awal cerita. Jika pelaku mengorbankan uang atau waktu pribadi di luar tugas resmi, pilih patriotisme."* | 26 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:22`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub tema: Nasionalisme` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Nasionalisme` — *"Simak cerita soal ini sampai selesai."*.

#### **S2 (`00:22–00:36`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih jawabanmu (A sampai E)`, instruksi *"Ambil waktu kalau perlu — kamu bisa menjeda videonya dulu."*, dan bar hitung mundur tenang `4` detik mulai detik `32`.

#### **S3 (`00:36–01:01`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"perawat puskesmas di sebuah pulau kecil pada hari kerja"` (saat VO mengucap `"perawat"`), `"di luar jam tugas resminya"` (saat VO mengucap `"di luar"`), `"memakai uang tabungan sendiri"` (saat VO mengucap `"tabungan"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Nasionalisme`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Urutan sikap: patriotisme (berkorban melebihi tugas), bela negara (profesi), nasionalisme (simbol negara), lalu cinta tanah air (produk lokal atau wilayah).`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Latar profesi:** Perawat puskesmas pada hari kerja
  - **Aksi puncak:** Sewa perahu tiap Minggu di luar jam tugas resmi
  - **Pengorbanan:** Memakai uang tabungan sendiri dan hari libur
  - **Target Aksi:** `Target: pilih sikap paling tinggi yang memuat pengorbanan melampaui tugas resmi.`

#### **S4 (`01:01–01:31`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Saringan: uji empat urutan sikap dan cek pengorbanan melebihi tugas`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `SIMPAN` | Menyebut profesi perawat, cek batas waktunya | Bingkai Biru Langit `#0F6CBD` (`Simpan • Cek latar profesi`) | `Opsi A` |
| **Opsi B** | `CORET` | Cinta tanah air ada di urutan paling dasar | Redup `opacity: 0.38` + garis coret tipis (`Coret • Urutan terlalu dasar`) | `Opsi B` |
| **Opsi C** | `SIMPAN` | Berkorban uang pribadi di luar jam tugas resmi | Bingkai Biru Langit `#0F6CBD` (`Simpan • Berkorban di luar tugas`) | `Opsi C` |
| **Opsi D** | `CORET` | Hanya menyorot unsur bahasa, lewatkan pengorbanan | Redup `opacity: 0.38` + garis coret tipis (`Coret • Berhenti di simbol bahasa`) | `Opsi D` |
| **Opsi E** | `CORET` | Kegiatan sukarela hari Minggu bukan kewajiban rutin | Redup `opacity: 0.38` + garis coret tipis (`Coret • Bukan kewajiban rutin`) | `Opsi E` |

#### **S5 (`01:31–01:56`) — Tahap 3: Adu 2 Finalis (`Opsi C` dibandingkan `Opsi A`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"di luar jam tugas resminya"`, `"memakai uang tabungan sendiri"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi A** (`Gugur • Hanya latar profesi`) dan bingkai Emerald `#059669` pada **Opsi C** (`Kunci • Berkorban melebihi tugas`).
- **Zona Bawah (`Tahap 3 • Bandingkan A dan C` · Pill Kanan: `Kunci: pengorbanan melampaui tugas`):**
  - **Titik Beda 2 Opsi:** `Beda inti: A berhenti pada peran profesi — C menangkap pengorbanan uang dan hari libur di luar tugas.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "di luar jam tugas resminya" dan "memakai uang tabungan sendiri"`
  - **Validasi Jebakan (Kotak Amber):** `A terasa meyakinkan karena Salma perawat puskesmas, tetapi profesi di hari kerja hanya latar awal cerita.`
  - **Pembeda Pemenang (Kotak Emerald):** `C sesuai puncak urutan sikap: berkorban harta dan waktu pribadi melampaui tugas resmi adalah patriotisme.`

#### **S6 (`01:56–02:07`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Pengecoh kuat`, `B: Gugur`, `C: Kunci jawaban`, `D: Gugur`, `E: Gugur`.
- **Zona Bawah (`Tahap 4 • Pola Nasionalisme`):**
  - **Pemenang:** `Kunci: Opsi C`
  - **Jembatan Keledai (`Mnemonic`):** `"Jangan terkecoh profesi di awal cerita. Pengorbanan uang atau waktu pribadi di luar tugas resmi selalu naik ke patriotisme."`
  - **Badge & Rujukan:** `Tips Cepat` · `Urutan Empat Sikap Kebangsaan (Patriotisme dan Bela Negara) • Modul Nasionalisme botSKD`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TWK-NAS-ORIG-002",
  "domain": "TWK",
  "subskill": "TWK-NAS",
  "sub_theme_name": "Nasionalisme",
  "subskill_label": "TWK • Nasionalisme",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 127,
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
    "vo_file": "audio/TWK-NAS-ORIG-002_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-NAS-ORIG-002_words.json",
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
    "theme_compass": "Cek empat urutan sikap dari yang paling tinggi: berkorban melebihi tugas (patriotisme), tugas profesi (bela negara), simbol resmi negara (nasionalisme), lalu produk lokal atau jaga wilayah (cinta tanah air).",
    "dominant_value": "Patriotisme dalam Urutan Empat Sikap Kebangsaan",
    "discriminator_axis": "Klaster 1 Q1 (Pengorbanan Harta dan Waktu Pribadi Melampaui Batas Kewajiban Profesi)",
    "decision_tree_node": "Klaster 1 Q1",
    "confidence_badge": "Tips Cepat",
    "primary_ref": "Urutan Empat Sikap Kebangsaan (Patriotisme dan Bela Negara) • Modul Nasionalisme botSKD",
    "source_question_id": "TWK-NAS-010",
    "distractor_design": {
      "A": "Terkecoh latar awal cerita — mengambil profesi perawat puskesmas pada hari kerja, padahal aksi puncaknya berlangsung di luar jam tugas resmi",
      "B": "Salah kamar konsep kembar — memilih cinta tanah air di urutan paling dasar untuk kepedulian wilayah, belum menangkap pengorbanan pribadi",
      "C": "Kunci — memenuhi syarat puncak patriotisme karena merelakan uang tabungan dan hari libur melampaui batas tugas resminya",
      "D": "Salah kamar konsep kembar — berhenti pada unsur bahasa Indonesia sebagai simbol negara tanpa menangkap pengorbanan biaya dan waktu pribadi",
      "E": "Nilai positif tanpa syarat mutlak — menganggap pengorbanan sukarela di hari libur sekadar kewajiban rutin warga negara"
    },
    "citations": [
      "[Part #12 | 08:18]",
      "[Part #12 | 10:26]",
      "[Part #12 | 12:54]",
      "[Part #35 | 02:42]",
      "Soal Orisinal Langit Terang (modifikasi pola HOTS TWK-NAS-010)"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub tema: Nasionalisme",
    "stem": "Salma bekerja sebagai perawat puskesmas di sebuah pulau kecil pada hari kerja. Setiap hari Minggu, di luar jam tugas resminya, ia menyewa perahu memakai uang tabungan sendiri untuk mendampingi anak-anak pesisir belajar membaca bahasa Indonesia. Berdasarkan urutan sikap kebangsaan, tindakan Salma tersebut paling tepat mencerminkan...",
    "options": [
      {
        "key": "A",
        "text": "Bela negara karena Salma bekerja sebagai perawat puskesmas yang mengabdi bagi warga di pulau kecil.",
        "is_correct": false
      },
      {
        "key": "B",
        "text": "Cinta tanah air karena Salma menaruh perhatian besar terhadap kemajuan anak-anak di wilayah pesisir.",
        "is_correct": false
      },
      {
        "key": "C",
        "text": "Patriotisme karena Salma merelakan uang tabungan dan hari liburnya melampaui batas tugas resminya.",
        "is_correct": true
      },
      {
        "key": "D",
        "text": "Nasionalisme karena Salma membimbing anak-anak pesisir agar terampil membaca dalam bahasa Indonesia.",
        "is_correct": false
      },
      {
        "key": "E",
        "text": "Kesadaran berbangsa karena Salma menunaikan kewajiban rutin sebagai warga negara di pulau kecil tersebut.",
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
      "vo_text": "Soal TWK, sub tema Nasionalisme. Salma bekerja sebagai perawat puskesmas di sebuah pulau kecil pada hari kerja. Setiap hari Minggu, di luar jam tugas resminya, ia menyewa perahu memakai uang tabungan sendiri untuk mendampingi anak-anak pesisir belajar membaca bahasa Indonesia. Berdasarkan urutan sikap kebangsaan, tindakan Salma tersebut paling tepat mencerminkan...",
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
      "start_sec": 22.0,
      "end_sec": 36.0,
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
        "countdown_start_sec": 32.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 36.0,
      "end_sec": 61.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Uji empat urutan sikap Nasionalisme dari yang paling tinggi. Pertama, patriotisme berupa pengorbanan melebihi tugas. Kedua, bela negara sesuai profesi. Ketiga, nasionalisme lewat simbol negara seperti bahasa. Terakhir, cinta tanah air lewat produk lokal atau wilayah. Salma memang perawat puskesmas pada hari kerja. Namun tiap Minggu di luar tugas resmi, ia memakai uang tabungan sendiri. Jadi, cari sikap tertinggi yang memuat pengorbanan pribadi.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "perawat puskesmas di sebuah pulau kecil pada hari kerja",
            "trigger_word": "perawat"
          },
          {
            "phrase": "di luar jam tugas resminya",
            "trigger_word": "di luar"
          },
          {
            "phrase": "memakai uang tabungan sendiri",
            "trigger_word": "tabungan"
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
        "theme_compass": "Urutan sikap: patriotisme (berkorban melebihi tugas), bela negara (profesi), nasionalisme (simbol negara), lalu cinta tanah air (produk lokal atau wilayah).",
        "question_signals": [
          {
            "label": "Latar profesi",
            "value": "Perawat puskesmas pada hari kerja"
          },
          {
            "label": "Aksi puncak",
            "value": "Sewa perahu tiap Minggu di luar jam tugas resmi"
          },
          {
            "label": "Pengorbanan",
            "value": "Memakai uang tabungan sendiri dan hari libur"
          }
        ],
        "action_target": "Target: pilih sikap paling tinggi yang memuat pengorbanan melampaui tugas resmi."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 61.0,
      "end_sec": 91.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang cek berurutan dari A sampai E memakai empat urutan sikap tadi. Opsi A menyebut profesi perawat puskesmas, simpan dulu sebagai pembanding. Opsi B memilih cinta tanah air di urutan dasar tanpa menangkap pengorbanan pribadi, coret. Opsi C menyebut pengorbanan uang tabungan dan hari libur di luar tugas, simpan sebagai kandidat kuat. Opsi D berhenti pada unsur bahasa Indonesia saja, coret. Opsi E menyebut kewajiban rutin warga, padahal kegiatan ini sukarela di hari libur, coret.",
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
            "phrase": "di luar jam tugas resminya"
          }
        ],
        "option_states": {
          "A": {
            "status": "keep_candidate",
            "tag": "Simpan • Cek latar profesi",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret • Urutan terlalu dasar",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "keep_candidate",
            "tag": "Simpan • Berkorban di luar tugas",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Berhenti di simbol bahasa",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Bukan kewajiban rutin",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Cek berurutan (A sampai E)",
        "lens": "Saringan: uji empat urutan sikap dan cek pengorbanan melebihi tugas",
        "triage_log": [
          {
            "key": "A",
            "decision": "SIMPAN",
            "note": "Menyebut profesi perawat, cek batas waktunya"
          },
          {
            "key": "B",
            "decision": "CORET",
            "note": "Cinta tanah air ada di urutan paling dasar"
          },
          {
            "key": "C",
            "decision": "SIMPAN",
            "note": "Berkorban uang pribadi di luar jam tugas resmi"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Hanya menyorot unsur bahasa, lewatkan pengorbanan"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Kegiatan sukarela hari Minggu bukan kewajiban rutin"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 91.0,
      "end_sec": 116.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Sekarang bandingkan A dan C. Keduanya sama-sama melihat pengabdian nyata Salma untuk warga pulau kecil. Bedanya, A berhenti pada tugas profesinya, sedangkan C menangkap pengorbanan melampaui tugas resmi. Lihat kata kunci di soal: di luar jam tugas resminya dan memakai uang tabungan sendiri. Profesi perawat di awal cerita hanya latar kerja hari biasa. Pengorbanan uang pribadi di hari libur menaikkan sikapnya ke puncak patriotisme. Jadi A gugur. Jawabannya Opsi C.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "di luar jam tugas resminya",
            "trigger_word": "di luar"
          },
          {
            "phrase": "memakai uang tabungan sendiri",
            "trigger_word": "tabungan"
          }
        ],
        "option_states": {
          "A": {
            "status": "focus_runner_up",
            "tag": "Gugur • Hanya latar profesi",
            "trigger_word": "A gugur"
          },
          "B": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "C": {
            "status": "focus_win",
            "tag": "Kunci • Berkorban melebihi tugas",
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
        "heading": "Tahap 3 • Bandingkan A dan C",
        "focus_badge": "Kunci: pengorbanan melampaui tugas",
        "option_contrast": "Beda inti: A berhenti pada peran profesi — C menangkap pengorbanan uang dan hari libur di luar tugas.",
        "stem_keyword_anchor": "Kata kunci soal: \"di luar jam tugas resminya\" dan \"memakai uang tabungan sendiri\"",
        "trap_validation": "A terasa meyakinkan karena Salma perawat puskesmas, tetapi profesi di hari kerja hanya latar awal cerita.",
        "winner_diff": "C sesuai puncak urutan sikap: berkorban harta dan waktu pribadi melampaui tugas resmi adalah patriotisme."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 116.0,
      "end_sec": 127.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Ingat pola Nasionalisme ini untuk soal lain. Jangan terkecoh profesi di awal cerita. Jika pelaku mengorbankan uang atau waktu pribadi di luar tugas resmi, pilih patriotisme.",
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
            "status": "focus_win",
            "tag": "Kunci jawaban"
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
        "winner": "Kunci: Opsi C",
        "mnemonic": "Jangan terkecoh profesi di awal cerita. Pengorbanan uang atau waktu pribadi di luar tugas resmi selalu naik ke patriotisme.",
        "confidence_badge": "Tips Cepat",
        "primary_ref": "Urutan Empat Sikap Kebangsaan (Patriotisme dan Bela Negara) • Modul Nasionalisme botSKD"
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
