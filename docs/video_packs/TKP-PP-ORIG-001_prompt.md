# Prompt Komprehensif Siap Eksekusi — Video Explainer TKP Pelayanan Publik (`TKP-PP-ORIG-001`)

> Dihasilkan deterministik dari `TKP-PP-ORIG-001.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `126s`, `322` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`126 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TKP-PP-ORIG-001` (TKP — Sub Tema: Pelayanan Publik)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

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
|  [● TKP • Sub tema: Pelayanan Publik]     @langittterang |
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
| **ID & Sub Tema** | `TKP-PP-ORIG-001` · **TKP — Sub Tema: Pelayanan Publik** |
| **Kompas Tetap Sub Tema** | **Ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas.** |
| **Nilai / Konsep Dominan** | Berorientasi Pelayanan |
| **Lensa & Framework** | **Tiga Saringan (`aturan, solusi, dan ketuntasan`)** dan **Duel Poin 5 dibandingkan Poin 4** (`09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md`) |
| **Sumbu & Simpul Pembeda** | `Sumbu 5 (Win-Win, Verifikasi & Pencegahan)` · Simpul: **`Klaster 1 Q2`** |
| **Kunci / Skor** | Skor A–E: **D = 5** · **B = 4** · **C = 3** · **A = 2** · **E = 1** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `UU ASN Nomor 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan dan Akuntabel)` |
| **Sitasi Sumber** | `[V003 | 2026 | 21:03], [V003 | 2026 | 22:06]` |
| **Soal Referensi Asal** | `TKP-PP-003` (dimodifikasi orisinal bebas plagiarisme) |
| **Arsitektur Opsi HOTS** | **A:** Poin 2 (Lemah/defensif) — menyalahkan kelalaian pemilik warung tanpa memberi solusi · **B:** Poin 4 (Baik tetapi kurang 1 unsur) — cepat mencetak ulang dari ucapan lisan tanpa cek data resmi · **C:** Poin 3 (Netral/kaku) — menolak perbaikan secara kaku dan menyuruh daftar antrean besok · **D:** Poin 5 (Optimal/Kunci) — ramah meminta maaf, cek catatan berkas kantor dulu, lalu betulkan sesuai data sah · **E:** Poin 1 (Kontraproduktif) — mengelak menyalahkan aplikasi kantor dan menunda hingga bulan depan |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TKP • Sub tema: Pelayanan Publik`
- **Teks Soal (`stem`):**
  > Sebagai staf layanan izin usaha mikro di kantor dinas daerah, Anda menerima pemilik warung yang tampak kesal. Pengajuan kreditnya di bank ditolak sebab alamat tempat usahanya salah cetak pada lembar izin. Tanpa membawa bukti apa pun, ia mendesak Anda segera mengganti alamat itu sesuai penuturan lisannya. Bagaimana sikap Anda?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Menjelaskan dengan tenang bahwa salah cetak alamat pasti berasal dari kelalaian pemilik warung saat mengisi formulir pendaftaran.
  - **B.** Meminta maaf atas kendala ini lalu segera mencetak ulang lembar izin memakai alamat lisan agar pengajuan kreditnya berjalan lancar.
  - **C.** Menolak perbaikan secara sopan karena layanan revisi izin mewajibkan pemohon mendaftar antrean daring baru pada hari kerja berikutnya.
  - **D.** Menyampaikan permintaan maaf, mengecek catatan berkas usaha milik kantor dulu, lalu membetulkan lembar izin bila datanya sesuai.
  - **E.** Menyebut bahwa aplikasi cetak dinas sedang bermasalah sehingga pemilik warung diminta menunggu arahan kepala bidang bulan depan.

---

## 5. NASKAH VOICE OVER FINAL (`126 Detik` | `322 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:22` | `22s` | *"Soal TKP, sub tema Pelayanan Publik. Sebagai staf layanan izin usaha mikro di kantor dinas daerah, Anda menerima pemilik warung yang tampak kesal. Pengajuan kreditnya di bank ditolak sebab alamat tempat usahanya salah cetak pada lembar izin. Tanpa membawa bukti apa pun, ia mendesak Anda segera mengganti alamat itu sesuai penuturan lisannya. Bagaimana sikap Anda?"* | 55 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:22–00:35` | `13s` | *"Baca pilihan A sampai E di layar. Jeda video jika butuh waktu lebih lama, lalu pilih jawabanmu dalam empat detik."* | 20 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:35–00:55` | `20s` | *"Kunci Pelayanan Publik sederhana: ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas. Layanan cepat tetap harus menjaga kebenaran data resmi. Di soal ini, alamat izin salah cetak. Pemohon tidak membawa bukti, lalu mendesak ganti alamat dari ucapannya saja. Targetmu jelas: cek data pendaftaran dulu sebelum memperbaiki izin."* | 52 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:55–01:25` | `30s` | *"Sekarang cek berurutan dari A sampai E memakai tiga saringan: aturan, solusi, dan ketuntasan. Opsi A menyalahkan pemilik warung tanpa memberi jalan keluar — coret. Opsi B langsung mencetak ulang dari ucapan lisan agar cepat — simpan dulu sebagai pembanding. Opsi C kaku menunda sampai besok tanpa membantu — warga tetap buntu, coret. Opsi D meminta maaf, mengecek catatan berkas kantor dulu, lalu membetulkan izin jika sesuai — simpan kandidat kuat. Opsi E menyalahkan aplikasi dan menunda bulan depan — lepas tangan, coret."* | 83 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:25–01:55` | `30s` | *"Sekarang bandingkan B dan D. Keduanya sama-sama ramah dan mau membantu. Bedanya, B langsung mencetak izin dari ucapan lisan, sedangkan D mengecek catatan berkas kantor dulu. Lihat kata kunci di soal: tanpa membawa bukti apa pun dan sesuai penuturan lisannya. Dalam Pelayanan Publik, layanan cepat tetap tidak boleh melanggar kebenaran dokumen resmi. Mengubah alamat hanya dari lisan berisiko salah catat, jadi B turun ke Poin 4. Opsi D tetap ramah sekaligus memastikan kebenaran data resmi sebelum membetulkan izin, jadi D meraih Poin 5."* | 83 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:55–02:06` | `11s` | *"Ingat pola Pelayanan Publik ini untuk soal lain. Layanan cepat tetap harus menjaga kebenaran data resmi. Jika ada klaim salah cetak tanpa bukti, cek data pendaftaran dulu sebelum memperbaiki."* | 29 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:22`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TKP • Sub tema: Pelayanan Publik` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TKP • Pelayanan Publik` — *"Simak kasus soal ini secara utuh lebih dulu."*.

#### **S2 (`00:22–00:35`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih jawabanmu (A sampai E)`, instruksi *"Jeda video jika kamu butuh waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `31`.

#### **S3 (`00:35–00:55`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"salah cetak pada lembar izin"` (saat VO mengucap `"salah"`), `"Tanpa membawa bukti apa pun"` (saat VO mengucap `"bukti"`), `"sesuai penuturan lisannya"` (saat VO mengucap `"ucapannya"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas Pelayanan Publik`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Kunci arah: ramah, ikut aturan dan batas tugas, cek data dulu, layani sampai tuntas.`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Masalah:** Alamat izin salah cetak tanpa berkas bukti
  - **Desakan:** Minta ganti alamat dari ucapan lisan
  - **Aturan utama:** Tetap ramah dan cek data resmi lebih dulu
  - **Target Aksi:** `Target: tenangkan pemohon, cek data pendaftaran resmi, lalu perbaiki izinnya.`

#### **S4 (`00:55–01:25`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Saringan: aturan, solusi, dan ketuntasan`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `CORET` | Menyalahkan pemilik warung tanpa solusi | Redup `opacity: 0.38` + garis coret tipis (`Coret • Menyalahkan warga`) | `Opsi A` |
| **Opsi B** | `SIMPAN` | Cepat membantu, cek kebenaran data | Bingkai Biru Langit `#0F6CBD` (`Simpan • Pembanding`) | `Opsi B` |
| **Opsi C** | `CORET` | Kaku menunda antrean sampai besok | Redup `opacity: 0.38` + garis coret tipis (`Coret • Kaku menunda`) | `Opsi C` |
| **Opsi D** | `SIMPAN` | Ramah dan mengecek data resmi dulu | Bingkai Biru Langit `#0F6CBD` (`Simpan • Kandidat kuat`) | `Opsi D` |
| **Opsi E** | `CORET` | Lepas tangan tanpa kepastian waktu | Redup `opacity: 0.38` + garis coret tipis (`Coret • Lepas tangan`) | `Opsi E` |

#### **S5 (`01:25–01:55`) — Tahap 3: Adu 2 Finalis (`Opsi D` dibandingkan `Opsi B`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"Tanpa membawa bukti apa pun"`, `"sesuai penuturan lisannya"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi B** (`Poin 4 • Tanpa cek data`) dan bingkai Emerald `#059669` pada **Opsi D** (`Poin 5 • Cek data dulu`).
- **Zona Bawah (`Tahap 3 • Bandingkan B dan D` · Pill Kanan: `Kunci: cek data sumber`):**
  - **Titik Beda 2 Opsi:** `Beda inti: B langsung cetak dari lisan — D cek data pendaftaran dulu.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "Tanpa membawa bukti apa pun" dan "sesuai penuturan lisannya"`
  - **Validasi Jebakan (Kotak Amber):** `B terasa ramah dan cepat, tetapi mengubah dokumen resmi hanya dari lisan berisiko salah data.`
  - **Pembeda Pemenang (Kotak Emerald):** `D tetap ramah sekaligus memastikan kebenaran data pendaftaran resmi sebelum memperbaiki izin.`

#### **S6 (`01:55–02:06`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Poin 2`, `B: Poin 4`, `C: Poin 3`, `D: Poin 5 • Kunci`, `E: Poin 1`.
- **Zona Bawah (`Tahap 4 • Pola Pelayanan Publik`):**
  - **Pemenang:** `Kunci: Opsi D (Poin 5)`
  - **Jembatan Keledai (`Mnemonic`):** `"Ada klaim salah cetak tanpa bukti? Cek data pendaftaran dulu sebelum memperbaiki."`
  - **Badge & Rujukan:** `Aturan Baku` · `UU ASN Nomor 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan dan Akuntabel)`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TKP-PP-ORIG-001",
  "domain": "TKP",
  "subskill": "TKP-PP",
  "sub_theme_name": "Pelayanan Publik",
  "subskill_label": "TKP • Pelayanan Publik",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 126,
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
    "vo_file": "audio/TKP-PP-ORIG-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TKP-PP-ORIG-001_words.json",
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
    "theme_compass": "Ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas.",
    "dominant_value": "Berorientasi Pelayanan",
    "discriminator_axis": "Sumbu 5 (Win-Win, Verifikasi & Pencegahan)",
    "decision_tree_node": "Klaster 1 Q2",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "UU ASN Nomor 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan dan Akuntabel)",
    "source_question_id": "TKP-PP-003",
    "distractor_design": {
      "A": "Poin 2 (Lemah/defensif) — menyalahkan kelalaian pemilik warung tanpa memberi solusi",
      "B": "Poin 4 (Baik tetapi kurang 1 unsur) — cepat mencetak ulang dari ucapan lisan tanpa cek data resmi",
      "C": "Poin 3 (Netral/kaku) — menolak perbaikan secara kaku dan menyuruh daftar antrean besok",
      "D": "Poin 5 (Optimal/Kunci) — ramah meminta maaf, cek catatan berkas kantor dulu, lalu betulkan sesuai data sah",
      "E": "Poin 1 (Kontraproduktif) — mengelak menyalahkan aplikasi kantor dan menunda hingga bulan depan"
    },
    "citations": [
      "[V003 | 2026 | 21:03]",
      "[V003 | 2026 | 22:06]"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TKP • Sub tema: Pelayanan Publik",
    "stem": "Sebagai staf layanan izin usaha mikro di kantor dinas daerah, Anda menerima pemilik warung yang tampak kesal. Pengajuan kreditnya di bank ditolak sebab alamat tempat usahanya salah cetak pada lembar izin. Tanpa membawa bukti apa pun, ia mendesak Anda segera mengganti alamat itu sesuai penuturan lisannya. Bagaimana sikap Anda?",
    "options": [
      {
        "key": "A",
        "text": "Menjelaskan dengan tenang bahwa salah cetak alamat pasti berasal dari kelalaian pemilik warung saat mengisi formulir pendaftaran.",
        "score": 2
      },
      {
        "key": "B",
        "text": "Meminta maaf atas kendala ini lalu segera mencetak ulang lembar izin memakai alamat lisan agar pengajuan kreditnya berjalan lancar.",
        "score": 4
      },
      {
        "key": "C",
        "text": "Menolak perbaikan secara sopan karena layanan revisi izin mewajibkan pemohon mendaftar antrean daring baru pada hari kerja berikutnya.",
        "score": 3
      },
      {
        "key": "D",
        "text": "Menyampaikan permintaan maaf, mengecek catatan berkas usaha milik kantor dulu, lalu membetulkan lembar izin bila datanya sesuai.",
        "score": 5
      },
      {
        "key": "E",
        "text": "Menyebut bahwa aplikasi cetak dinas sedang bermasalah sehingga pemilik warung diminta menunggu arahan kepala bidang bulan depan.",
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
      "end_sec": 22.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Soal TKP, sub tema Pelayanan Publik. Sebagai staf layanan izin usaha mikro di kantor dinas daerah, Anda menerima pemilik warung yang tampak kesal. Pengajuan kreditnya di bank ditolak sebab alamat tempat usahanya salah cetak pada lembar izin. Tanpa membawa bukti apa pun, ia mendesak Anda segera mengganti alamat itu sesuai penuturan lisannya. Bagaimana sikap Anda?",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TKP • Pelayanan Publik",
        "body": "Simak kasus soal ini secara utuh lebih dulu."
      }
    },
    {
      "id": "S2",
      "phase": "soal_dan_opsi",
      "type": "show_options_pause",
      "start_sec": 22.0,
      "end_sec": 35.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Baca pilihan A sampai E di layar. Jeda video jika butuh waktu lebih lama, lalu pilih jawabanmu dalam empat detik.",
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
        "body": "Jeda video jika kamu butuh waktu membaca lebih lama.",
        "countdown_sec": 4,
        "countdown_start_sec": 31.0
      }
    },
    {
      "id": "S3",
      "phase": "eksekusi_framework",
      "type": "stage1_compass",
      "start_sec": 35.0,
      "end_sec": 55.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci Pelayanan Publik sederhana: ramah, ikut aturan dan batas tugas, cek data dulu, lalu layani sampai tuntas. Layanan cepat tetap harus menjaga kebenaran data resmi. Di soal ini, alamat izin salah cetak. Pemohon tidak membawa bukti, lalu mendesak ganti alamat dari ucapannya saja. Targetmu jelas: cek data pendaftaran dulu sebelum memperbaiki izin.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "salah cetak pada lembar izin",
            "trigger_word": "salah"
          },
          {
            "phrase": "Tanpa membawa bukti apa pun",
            "trigger_word": "bukti"
          },
          {
            "phrase": "sesuai penuturan lisannya",
            "trigger_word": "ucapannya"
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
        "theme_compass": "Kunci arah: ramah, ikut aturan dan batas tugas, cek data dulu, layani sampai tuntas.",
        "question_signals": [
          {
            "label": "Masalah",
            "value": "Alamat izin salah cetak tanpa berkas bukti"
          },
          {
            "label": "Desakan",
            "value": "Minta ganti alamat dari ucapan lisan"
          },
          {
            "label": "Aturan utama",
            "value": "Tetap ramah dan cek data resmi lebih dulu"
          }
        ],
        "action_target": "Target: tenangkan pemohon, cek data pendaftaran resmi, lalu perbaiki izinnya."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 55.0,
      "end_sec": 85.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang cek berurutan dari A sampai E memakai tiga saringan: aturan, solusi, dan ketuntasan. Opsi A menyalahkan pemilik warung tanpa memberi jalan keluar — coret. Opsi B langsung mencetak ulang dari ucapan lisan agar cepat — simpan dulu sebagai pembanding. Opsi C kaku menunda sampai besok tanpa membantu — warga tetap buntu, coret. Opsi D meminta maaf, mengecek catatan berkas kantor dulu, lalu membetulkan izin jika sesuai — simpan kandidat kuat. Opsi E menyalahkan aplikasi dan menunda bulan depan — lepas tangan, coret.",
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
            "phrase": "Tanpa membawa bukti apa pun"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret • Menyalahkan warga",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "keep_candidate",
            "tag": "Simpan • Pembanding",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret • Kaku menunda",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "keep_candidate",
            "tag": "Simpan • Kandidat kuat",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret • Lepas tangan",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Cek berurutan (A sampai E)",
        "lens": "Saringan: aturan, solusi, dan ketuntasan",
        "triage_log": [
          {
            "key": "A",
            "decision": "CORET",
            "note": "Menyalahkan pemilik warung tanpa solusi"
          },
          {
            "key": "B",
            "decision": "SIMPAN",
            "note": "Cepat membantu, cek kebenaran data"
          },
          {
            "key": "C",
            "decision": "CORET",
            "note": "Kaku menunda antrean sampai besok"
          },
          {
            "key": "D",
            "decision": "SIMPAN",
            "note": "Ramah dan mengecek data resmi dulu"
          },
          {
            "key": "E",
            "decision": "CORET",
            "note": "Lepas tangan tanpa kepastian waktu"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 85.0,
      "end_sec": 115.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Sekarang bandingkan B dan D. Keduanya sama-sama ramah dan mau membantu. Bedanya, B langsung mencetak izin dari ucapan lisan, sedangkan D mengecek catatan berkas kantor dulu. Lihat kata kunci di soal: tanpa membawa bukti apa pun dan sesuai penuturan lisannya. Dalam Pelayanan Publik, layanan cepat tetap tidak boleh melanggar kebenaran dokumen resmi. Mengubah alamat hanya dari lisan berisiko salah catat, jadi B turun ke Poin 4. Opsi D tetap ramah sekaligus memastikan kebenaran data resmi sebelum membetulkan izin, jadi D meraih Poin 5.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "Tanpa membawa bukti apa pun",
            "trigger_word": "bukti"
          },
          {
            "phrase": "sesuai penuturan lisannya",
            "trigger_word": "lisannya"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "B": {
            "status": "focus_near_miss",
            "tag": "Poin 4 • Tanpa cek data",
            "trigger_word": "Poin 4"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "D": {
            "status": "focus_win",
            "tag": "Poin 5 • Cek data dulu",
            "trigger_word": "Poin 5"
          },
          "E": {
            "status": "dimmed",
            "tag": "Coret"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 3 • Bandingkan B dan D",
        "focus_badge": "Kunci: cek data sumber",
        "option_contrast": "Beda inti: B langsung cetak dari lisan — D cek data pendaftaran dulu.",
        "stem_keyword_anchor": "Kata kunci soal: \"Tanpa membawa bukti apa pun\" dan \"sesuai penuturan lisannya\"",
        "trap_validation": "B terasa ramah dan cepat, tetapi mengubah dokumen resmi hanya dari lisan berisiko salah data.",
        "winner_diff": "D tetap ramah sekaligus memastikan kebenaran data pendaftaran resmi sebelum memperbaiki izin."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 115.0,
      "end_sec": 126.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Ingat pola Pelayanan Publik ini untuk soal lain. Layanan cepat tetap harus menjaga kebenaran data resmi. Jika ada klaim salah cetak tanpa bukti, cek data pendaftaran dulu sebelum memperbaiki.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Poin 2"
          },
          "B": {
            "status": "focus_near_miss",
            "tag": "Poin 4"
          },
          "C": {
            "status": "dimmed",
            "tag": "Poin 3"
          },
          "D": {
            "status": "focus_win",
            "tag": "Poin 5 • Kunci"
          },
          "E": {
            "status": "dimmed",
            "tag": "Poin 1"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 4 • Pola Pelayanan Publik",
        "winner": "Kunci: Opsi D (Poin 5)",
        "mnemonic": "Ada klaim salah cetak tanpa bukti? Cek data pendaftaran dulu sebelum memperbaiki.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "UU ASN Nomor 20 Tahun 2023 • BerAKHLAK (Berorientasi Pelayanan dan Akuntabel)"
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
