# Prompt Komprehensif Siap Eksekusi — Video Explainer TWK Bela Negara (`TWK-BEL-ORIG-001`)

> Dihasilkan deterministik dari `TWK-BEL-ORIG-001.json` (`schema_version: "3.6"`, Badge: `Aturan Baku`, Durasi: `125s`, `321` kata).  
> Salin seluruh dokumen di bawah garis pemisah untuk langsung dieksekusi di **Gemini Task** atau **Remotion**.

---

# PERAN & TUJUAN EKSEKUSI
Anda bertindak sebagai **Expert Video Educator, Instructional Designer CPNS SKD, dan Motion Video Engineer**. Tugas Anda adalah menghasilkan **1 file video MP4 final** format **Portrait 9:16 (`1080×1920`, `30fps`, durasi ~`125 detik`)** untuk TikTok / YouTube Shorts / Instagram Reels yang membahas soal **`TWK-BEL-ORIG-001` (TWK — Sub Tema: Bela Negara)** menggunakan metode **Active Framework Study-Board (`schema_version: "3.6"`)**.

---

## 1. FILOSOFI & 6 ATURAN KERAS (WAJIB DIPATUHI 100%)
1. **Tanpa Karakter / Tanpa Gimmick:** Fokus penuh pada papan belajar editorial yang bersih (*Clean Study-Board*). Tidak ada ilustrasi tokoh manusia.
2. **Pembuka Sub Tema + Baca `stem` Utuh, DILARANG Membacakan Semua Opsi `A–E`:**
   - `S1` dibuka dengan narasi sub tema (`"Soal TWK, sub tema Bela Negara."`), lalu membacakan **100% teks `stem` secara verbatim** tanpa dipotong.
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
|  [● TWK • Sub Tema: Bela Negara]     @langittterang |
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
| **ID & Sub Tema** | `TWK-BEL-ORIG-001` · **TWK — Sub Tema: Bela Negara** |
| **Kompas Tetap Sub Tema** | **Cek urutan lima nilai dasar dari yang paling tinggi: korban harta atau waktu (rela berkorban), bela ideologi (setia pada Pancasila), fisik atau keahlian (kemampuan awal), wilayah atau produk lokal (cinta tanah air), lalu kewajiban normal (kesadaran berbangsa).** |
| **Nilai / Konsep Dominan** | Lima Nilai Dasar Bela Negara (Rela Berkorban untuk Bangsa dan Negara) |
| **Lensa & Framework** | **Sapu 3 Jebakan Struktural** (kata absolut, racun klausa akhir, salah konsep/level) dan **6 Sumbu Diskriminator / Pohon Keputusan** (`08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md`) |
| **Sumbu & Simpul Pembeda** | `Klaster 3 Q1 (Pengorbanan Nyata Pribadi dibandingkan Kewajiban Warga Normal)` · Simpul: **`Klaster 3 Q1`** |
| **Kunci / Skor** | Kunci Jawaban: **Opsi E** |
| **Status Kepercayaan** | **`Aturan Baku`** · Rujukan: `UU Nomor 3 Tahun 2002 jo. UU Nomor 23 Tahun 2019 (Lima Nilai Dasar Bela Negara)` |
| **Sitasi Sumber** | `Soal Orisinal Langit Terang (modifikasi pola TWK-BEL-002 / Klaster 3 Q1)` |
| **Soal Referensi Asal** | `TWK-BEL-002` (dimodifikasi orisinal bebas plagiarisme) |
| **Arsitektur Opsi HOTS** | **A:** Salah kamar nilai — Cinta tanah air fokus pada pelestarian wilayah atau produk dalam negeri · **B:** Salah level nilai (Pengecoh kuat) — Kesadaran berbangsa hanya memotret tanggung jawab sosial normal tanpa pengorbanan pribadi · **C:** Nilai positif tanpa syarat mutlak — Setia pada Pancasila fokus membela ideologi, bukan sekadar bantuan bencana umum · **D:** Efek samping / sarana — Kemampuan awal fokus melatih fisik dan keahlian, sedangkan keahlian medis di cerita cuma sarana · **E:** Kunci — Rela berkorban tepat memotret pelepasan liburan berbayar dan pengeluaran dana pribadi |

---

## 4. KONTEN SOAL & PILIHAN JAWABAN PERSISTEN (100% VERBATIM — JANGAN DIUBAH)
- **Badge Sub Tema:** `TWK • Sub Tema: Bela Negara`
- **Teks Soal (`stem`):**
  > Saat banjir bandang memutus akses jalan menuju desa tetangga, dokter Dimas membatalkan liburan keluarga yang sudah dibayar jauh hari dan mengeluarkan dana pribadinya untuk membeli obat darurat guna melayani pengungsi selama tiga hari penuh. Prinsip bela negara apa yang paling kuat ditunjukkan dokter Dimas?
- **Pilihan Jawaban (`A–E`, tampil urut, warna netral seragam di `S2`):**
  - **A.** Cinta tanah air sebab ia menjaga keselamatan wilayah permukiman warga yang dilanda banjir bandang.
  - **B.** Kesadaran berbangsa dan bernegara sebab ia ikut membantu warga terdampak bencana sebagai tanggung jawab sosial.
  - **C.** Setia pada Pancasila sebab ia mengamalkan nilai kemanusiaan menolong pengungsi banjir bandang.
  - **D.** Kemampuan awal bela negara sebab ia memanfaatkan keahlian profesi medis dan stamina fisik di lokasi bencana.
  - **E.** Rela berkorban dengan melepas agenda liburan berbayar sekaligus memakai tabungan pribadi membeli obat warga.

---

## 5. NASKAH VOICE OVER FINAL (`125 Detik` | `321 Kata` | `~150 wpm`) & KOREOGRAFI PER SCENE

| Fase & Scene | Timecode | Durasi | Naskah VO Final | Kata |
| :--- | :--- | :---: | :--- | :---: |
| **Fase 1 · S1. Sub Tema + Baca Soal Utuh** | `00:00–00:21` | `21s` | *"Soal TWK, sub tema Bela Negara. Saat banjir bandang memutus akses jalan menuju desa tetangga, dokter Dimas membatalkan liburan keluarga yang sudah dibayar jauh hari dan mengeluarkan dana pribadinya untuk membeli obat darurat guna melayani pengungsi selama tiga hari penuh. Prinsip bela negara apa yang paling kuat ditunjukkan dokter Dimas?"* | 50 |
| **Fase 1 · S2. Tampil Opsi A–E + Jeda** | `00:21–00:32` | `11s` | *"Baca pilihan A sampai E di layar. Jeda video bila butuh waktu, lalu kunci pilihanmu dalam empat detik."* | 18 |
| **Fase 2 · S3. Tahap 1: Kompas 2 Lapis** | `00:32–00:55` | `23s` | *"Kunci arah Bela Negara menguji Gerbang Lima Nilai Dasar dari puncak. Korban harta atau waktu masuk Rela Berkorban, sedangkan bela ideologi masuk Setia Pancasila. Olah fisik atau kompetensi masuk Kemampuan Awal, sementara wilayah dan produk lokal masuk Cinta Tanah Air. Di soal ini, dokter Dimas membatalkan liburan berbayar dan mengeluarkan dana pribadi. Target kita jelas: pilih nilai yang memotret pengorbanan pribadi nyata."* | 62 |
| **Fase 2 · S4. Tahap 2: Scan Sekali Jalan (A → E)** | `00:55–01:29` | `34s` | *"Sekarang cek berurutan dari A sampai E memakai ciri tiap nilai dasar. Opsi A cinta tanah air fokus pada wilayah atau produk dalam negeri — bukan inti cerita, coret. Opsi B kesadaran berbangsa mencakup tanggung jawab sosial warga — simpan dulu sebagai pembanding. Opsi C setia pada Pancasila fokus membela ideologi dari ancaman paham lain — cerita tidak membahas konflik ideologi, coret. Opsi D kemampuan awal fokus melatih fisik atau keahlian diri — keahlian medis cuma sarana, coret. Opsi E rela berkorban menuntut pengorbanan waktu atau dana pribadi — syarat terpenuhi penuh, simpan sebagai kandidat kuat."* | 96 |
| **Fase 2 · S5. Tahap 3: Duel 2 Finalis** | `01:29–01:53` | `24s` | *"Sekarang bandingkan beda inti B dan E. Kesadaran Berbangsa memotret tanggung jawab sosial biasa, sedangkan Rela Berkorban menuntut pengorbanan pribadi yang nyata. Lihat kata kunci di soal: membatalkan liburan keluarga yang sudah dibayar dan mengeluarkan dana pribadinya. Kedua bukti itu menunjukkan korban waktu dan biaya melebihi kewajiban warga normal. Karena syarat pengorbanan pribadi terpenuhi penuh, jawabannya naik kelas ke Opsi E, Rela Berkorban."* | 63 |
| **Fase 2 · S6. Tahap 4: Pola Transfer & Kunci** | `01:53–02:05` | `12s` | *"Bawa aturan baku Bela Negara ini ke soal lain: cek dulu pengorbanan pribadi dari puncak gerbang. Bila ada dana atau waktu pribadi dikorbankan bagi bangsa, pilih Rela Berkorban, bukan sekadar Kesadaran Berbangsa."* | 32 |

### Rincian Koreografi Visual Sinkron VO (`S1`–`S6`)

#### **S1 (`00:00–00:21`) — Pembuka Sub Tema + Baca Soal Utuh**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Tampilkan badge `TWK • Sub Tema: Bela Negara` + teks `stem` utuh. Opsi `A–E` belum dimunculkan agar penonton fokus menyimak skenario soal.
- **Zona Bawah:** Heading `TWK • Bela Negara` — *"Simak konteks soal secara utuh terlebih dahulu."*.

#### **S2 (`00:21–00:32`) — Tampil Opsi `A–E` + Jeda Mandiri `4` Detik**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Munculkan seluruh 5 kartu opsi `A–E` berwarna netral seragam (tanpa spoiler warna). **Papan ini tetap bertahan dari `S2` sampai `S6`.**
- **Zona Bawah:** Heading `Pilih Jawabanmu (A–E)`, instruksi *"Jeda video bila perlu waktu membaca lebih lama."*, dan bar hitung mundur tenang `4` detik mulai detik `28`.

#### **S3 (`00:32–00:55`) — Tahap 1: Kompas 2 Lapis (Sub Tema + Sinyal Soal)**
- **Alat:** `SOFT_HIGHLIGHT`
- **Zona Atas:** Nyalakan stabilo lembut `#FDE591` secara bertahap pada frasa `stem`: `"membatalkan liburan keluarga yang sudah dibayar"` (saat VO mengucap `"liburan"`), `"mengeluarkan dana pribadinya"` (saat VO mengucap `"dana"`). Opsi `A–E` tetap netral.
- **Zona Bawah (`Tahap 1 • Kompas 5 Nilai Bela Negara`):**
  - **Lapis 1 (Kompas Tetap Sub Tema):** `Urutan nilai dasar: rela berkorban (korban harta atau waktu), setia Pancasila (bela ideologi), kemampuan awal (fisik atau keahlian), cinta tanah air (wilayah atau produk), lalu kesadaran berbangsa (kewajiban normal).`
  - **Lapis 2 (Sinyal Soal Ini):**
  - **Korban Waktu:** Membatalkan liburan keluarga berbayar
  - **Korban Harta:** Mengeluarkan dana pribadi beli obat
  - **Target Aksi:** `Target: Pilih nilai bela negara yang tepat memotret pengorbanan pribadi nyata.`

#### **S4 (`00:55–01:29`) — Tahap 2: *Single-Pass Triage* Berurutan `A → B → C → D → E`**
- **Alat:** `DIM_AND_TAG` + `FOCUS_OUTLINE`
- **Lensa Universal:** `Lensa: Syarat Mutlak 5 Nilai Dasar Bela Negara`
- **Zona Atas & Bawah (bergerak mulus 1 arah dari A sampai E mengikuti ucapan VO):**

| Opsi | Keputusan | Alasan Prinsip | Perubahan Visual di Zona Atas | Kata Pemicu VO |
| :--- | :---: | :--- | :--- | :--- |
| **Opsi A** | `CORET` | Cinta Tanah Air fokus wilayah/produk lokal | Redup `opacity: 0.38` + garis coret tipis (`Coret • Bukan wilayah/produk`) | `Opsi A` |
| **Opsi B** | `SIMPAN` | Kesadaran Berbangsa = tanggung jawab normal | Bingkai Biru Langit `#0F6CBD` (`Simpan • Pembanding`) | `Opsi B` |
| **Opsi C** | `CORET` | Setia Pancasila butuh isu bela ideologi | Redup `opacity: 0.38` + garis coret tipis (`Coret • Tanpa konflik ideologi`) | `Opsi C` |
| **Opsi D** | `CORET` | Kemampuan Awal fokus latih fisik/kompetensi | Redup `opacity: 0.38` + garis coret tipis (`Coret • Medis hanya sarana`) | `Opsi D` |
| **Opsi E** | `SIMPAN` | Rela berkorban mencakup waktu dan dana pribadi | Bingkai Biru Langit `#0F6CBD` (`Simpan • Korban nyata`) | `Opsi E` |

#### **S5 (`01:29–01:53`) — Tahap 3: Adu 2 Finalis (`Opsi E` dibandingkan `Opsi B`)**
- **Alat:** `FOCUS_OUTLINE` + `SOFT_HIGHLIGHT` (sinkron ke kata kunci soal)
- **Zona Atas:** Opsi gugur tetap redup (`0.38`). Nyalakan stabilo kuning matahari `#FDE591` pada kata kunci penentu di `stem`: `"membatalkan liburan keluarga yang sudah dibayar"`, `"mengeluarkan dana pribadinya"` tepat saat VO merujuknya. Beri bingkai Amber `#D97706` pada **Opsi B** (`Gugur • Kewajiban normal`) dan bingkai Emerald `#059669` pada **Opsi E** (`Kunci • Rela Berkorban`).
- **Zona Bawah (`Tahap 3 • Bandingkan E dan B` · Pill Kanan: `Kunci: pengorbanan nyata`):**
  - **Titik Beda 2 Opsi:** `Beda inti: B tanggung jawab sosial biasa — E korbankan waktu dan dana pribadi.`
  - **Rujukan Kata Kunci Soal:** `Kata kunci soal: "membatalkan liburan berbayar" dan "mengeluarkan dana pribadinya"`
  - **Validasi Jebakan (Kotak Amber):** `Kesadaran berbangsa (B) terasa cocok, tetapi hanya memotret bantuan umum tanpa menghitung korban pribadi.`
  - **Pembeda Pemenang (Kotak Emerald):** `Rela berkorban (E) tepat karena melepas liburan berbayar dan dana pribadi demi pengungsi.`

#### **S6 (`01:53–02:05`) — Tahap 4: Pola Transfer & Kunci**
- **Alat:** `CROSSFADE_PANEL`
- **Zona Atas:** Papan lengkap tetap tampil dengan status akhir di tiap kartu: `A: Gugur`, `B: Pengecoh Kuat`, `C: Gugur`, `D: Gugur`, `E: Kunci Jawaban`.
- **Zona Bawah (`Tahap 4 • Pola 5 Nilai Bela Negara`):**
  - **Pemenang:** `Kunci: Opsi E (Rela Berkorban)`
  - **Jembatan Keledai (`Mnemonic`):** `"Ada dana atau waktu pribadi dikorbankan demi sesama warga langsung naik kelas ke Rela Berkorban."`
  - **Badge & Rujukan:** `Aturan Baku` · `UU No. 3/2002 jo. UU No. 23/2019 • 5 Nilai Dasar Bela Negara`

---

## 6. PAYLOAD STRUKTUR DATA TERVALIDASI (`episode_spec.json` — `schema_version: "3.6"`)

Gunakan spesifikasi JSON berikut sebagai sumber kebenaran tunggal untuk koordinat *safe zone*, timing, `trigger_word` sinkronisasi VO, dan perubahan *state* papan tiap scene:

```json
{
  "schema_version": "3.6",
  "episode_id": "TWK-BEL-ORIG-001",
  "domain": "TWK",
  "subskill": "TWK-BEL",
  "sub_theme_name": "Bela Negara",
  "subskill_label": "TWK • Bela Negara",
  "format": {
    "aspect_ratio": "9:16",
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "duration_sec": 125,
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
    "vo_file": "audio/TWK-BEL-ORIG-001_portrait_vo.wav",
    "word_timestamps_file": "audio/TWK-BEL-ORIG-001_words.json",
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
    "theme_compass": "Cek urutan lima nilai dasar dari yang paling tinggi: korban harta atau waktu (rela berkorban), bela ideologi (setia pada Pancasila), fisik atau keahlian (kemampuan awal), wilayah atau produk lokal (cinta tanah air), lalu kewajiban normal (kesadaran berbangsa).",
    "dominant_value": "Lima Nilai Dasar Bela Negara (Rela Berkorban untuk Bangsa dan Negara)",
    "discriminator_axis": "Klaster 3 Q1 (Pengorbanan Nyata Pribadi dibandingkan Kewajiban Warga Normal)",
    "decision_tree_node": "Klaster 3 Q1",
    "confidence_badge": "Aturan Baku",
    "primary_ref": "UU Nomor 3 Tahun 2002 jo. UU Nomor 23 Tahun 2019 (Lima Nilai Dasar Bela Negara)",
    "source_question_id": "TWK-BEL-002",
    "distractor_design": {
      "A": "Salah kamar nilai — Cinta tanah air fokus pada pelestarian wilayah atau produk dalam negeri",
      "B": "Salah level nilai (Pengecoh kuat) — Kesadaran berbangsa hanya memotret tanggung jawab sosial normal tanpa pengorbanan pribadi",
      "C": "Nilai positif tanpa syarat mutlak — Setia pada Pancasila fokus membela ideologi, bukan sekadar bantuan bencana umum",
      "D": "Efek samping / sarana — Kemampuan awal fokus melatih fisik dan keahlian, sedangkan keahlian medis di cerita cuma sarana",
      "E": "Kunci — Rela berkorban tepat memotret pelepasan liburan berbayar dan pengeluaran dana pribadi"
    },
    "citations": [
      "Soal Orisinal Langit Terang (modifikasi pola TWK-BEL-002 / Klaster 3 Q1)"
    ]
  },
  "persistent_board": {
    "always_visible_from_scene": "S2",
    "sub_theme_badge": "TWK • Sub Tema: Bela Negara",
    "stem": "Saat banjir bandang memutus akses jalan menuju desa tetangga, dokter Dimas membatalkan liburan keluarga yang sudah dibayar jauh hari dan mengeluarkan dana pribadinya untuk membeli obat darurat guna melayani pengungsi selama tiga hari penuh. Prinsip bela negara apa yang paling kuat ditunjukkan dokter Dimas?",
    "options": [
      {
        "key": "A",
        "text": "Cinta tanah air sebab ia menjaga keselamatan wilayah permukiman warga yang dilanda banjir bandang.",
        "is_correct": false
      },
      {
        "key": "B",
        "text": "Kesadaran berbangsa dan bernegara sebab ia ikut membantu warga terdampak bencana sebagai tanggung jawab sosial.",
        "is_correct": false
      },
      {
        "key": "C",
        "text": "Setia pada Pancasila sebab ia mengamalkan nilai kemanusiaan menolong pengungsi banjir bandang.",
        "is_correct": false
      },
      {
        "key": "D",
        "text": "Kemampuan awal bela negara sebab ia memanfaatkan keahlian profesi medis dan stamina fisik di lokasi bencana.",
        "is_correct": false
      },
      {
        "key": "E",
        "text": "Rela berkorban dengan melepas agenda liburan berbayar sekaligus memakai tabungan pribadi membeli obat warga.",
        "is_correct": true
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
      "vo_text": "Soal TWK, sub tema Bela Negara. Saat banjir bandang memutus akses jalan menuju desa tetangga, dokter Dimas membatalkan liburan keluarga yang sudah dibayar jauh hari dan mengeluarkan dana pribadinya untuk membeli obat darurat guna melayani pengungsi selama tiga hari penuh. Prinsip bela negara apa yang paling kuat ditunjukkan dokter Dimas?",
      "board_state": {
        "show_stem": true,
        "show_options": false,
        "stem_highlights": [],
        "option_states": {}
      },
      "analysis_panel": {
        "heading": "TWK • Bela Negara",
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
      "end_sec": 55.0,
      "tool": "SOFT_HIGHLIGHT",
      "vo_text": "Kunci arah Bela Negara menguji Gerbang Lima Nilai Dasar dari puncak. Korban harta atau waktu masuk Rela Berkorban, sedangkan bela ideologi masuk Setia Pancasila. Olah fisik atau kompetensi masuk Kemampuan Awal, sementara wilayah dan produk lokal masuk Cinta Tanah Air. Di soal ini, dokter Dimas membatalkan liburan berbayar dan mengeluarkan dana pribadi. Target kita jelas: pilih nilai yang memotret pengorbanan pribadi nyata.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "membatalkan liburan keluarga yang sudah dibayar",
            "trigger_word": "liburan"
          },
          {
            "phrase": "mengeluarkan dana pribadinya",
            "trigger_word": "dana"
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
        "heading": "Tahap 1 • Kompas 5 Nilai Bela Negara",
        "theme_compass": "Urutan nilai dasar: rela berkorban (korban harta atau waktu), setia Pancasila (bela ideologi), kemampuan awal (fisik atau keahlian), cinta tanah air (wilayah atau produk), lalu kesadaran berbangsa (kewajiban normal).",
        "question_signals": [
          {
            "label": "Korban Waktu",
            "value": "Membatalkan liburan keluarga berbayar"
          },
          {
            "label": "Korban Harta",
            "value": "Mengeluarkan dana pribadi beli obat"
          }
        ],
        "action_target": "Target: Pilih nilai bela negara yang tepat memotret pengorbanan pribadi nyata."
      }
    },
    {
      "id": "S4",
      "phase": "eksekusi_framework",
      "type": "stage2_single_pass_triage",
      "start_sec": 55.0,
      "end_sec": 89.0,
      "tool": "DIM_AND_TAG",
      "vo_text": "Sekarang cek berurutan dari A sampai E memakai ciri tiap nilai dasar. Opsi A cinta tanah air fokus pada wilayah atau produk dalam negeri — bukan inti cerita, coret. Opsi B kesadaran berbangsa mencakup tanggung jawab sosial warga — simpan dulu sebagai pembanding. Opsi C setia pada Pancasila fokus membela ideologi dari ancaman paham lain — cerita tidak membahas konflik ideologi, coret. Opsi D kemampuan awal fokus melatih fisik atau keahlian diri — keahlian medis cuma sarana, coret. Opsi E rela berkorban menuntut pengorbanan waktu atau dana pribadi — syarat terpenuhi penuh, simpan sebagai kandidat kuat.",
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
            "phrase": "mengeluarkan dana pribadinya"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret • Bukan wilayah/produk",
            "trigger_word": "Opsi A"
          },
          "B": {
            "status": "keep_candidate",
            "tag": "Simpan • Pembanding",
            "trigger_word": "Opsi B"
          },
          "C": {
            "status": "dimmed",
            "tag": "Coret • Tanpa konflik ideologi",
            "trigger_word": "Opsi C"
          },
          "D": {
            "status": "dimmed",
            "tag": "Coret • Medis hanya sarana",
            "trigger_word": "Opsi D"
          },
          "E": {
            "status": "keep_candidate",
            "tag": "Simpan • Korban nyata",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 2 • Uji 5 Nilai Dasar (A → E)",
        "lens": "Lensa: Syarat Mutlak 5 Nilai Dasar Bela Negara",
        "triage_log": [
          {
            "key": "A",
            "decision": "CORET",
            "note": "Cinta Tanah Air fokus wilayah/produk lokal"
          },
          {
            "key": "B",
            "decision": "SIMPAN",
            "note": "Kesadaran Berbangsa = tanggung jawab normal"
          },
          {
            "key": "C",
            "decision": "CORET",
            "note": "Setia Pancasila butuh isu bela ideologi"
          },
          {
            "key": "D",
            "decision": "CORET",
            "note": "Kemampuan Awal fokus latih fisik/kompetensi"
          },
          {
            "key": "E",
            "decision": "SIMPAN",
            "note": "Rela berkorban mencakup waktu dan dana pribadi"
          }
        ]
      }
    },
    {
      "id": "S5",
      "phase": "eksekusi_framework",
      "type": "stage3_duel_finalists",
      "start_sec": 89.0,
      "end_sec": 113.0,
      "tool": "FOCUS_OUTLINE",
      "vo_text": "Sekarang bandingkan beda inti B dan E. Kesadaran Berbangsa memotret tanggung jawab sosial biasa, sedangkan Rela Berkorban menuntut pengorbanan pribadi yang nyata. Lihat kata kunci di soal: membatalkan liburan keluarga yang sudah dibayar dan mengeluarkan dana pribadinya. Kedua bukti itu menunjukkan korban waktu dan biaya melebihi kewajiban warga normal. Karena syarat pengorbanan pribadi terpenuhi penuh, jawabannya naik kelas ke Opsi E, Rela Berkorban.",
      "board_state": {
        "show_stem": true,
        "show_options": true,
        "stem_highlights": [
          {
            "phrase": "membatalkan liburan keluarga yang sudah dibayar",
            "trigger_word": "liburan"
          },
          {
            "phrase": "mengeluarkan dana pribadinya",
            "trigger_word": "dana"
          }
        ],
        "option_states": {
          "A": {
            "status": "dimmed",
            "tag": "Coret"
          },
          "B": {
            "status": "focus_runner_up",
            "tag": "Gugur • Kewajiban normal",
            "trigger_word": "Kesadaran"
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
            "status": "focus_win",
            "tag": "Kunci • Rela Berkorban",
            "trigger_word": "Opsi E"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 3 • Bandingkan E dan B",
        "focus_badge": "Kunci: pengorbanan nyata",
        "option_contrast": "Beda inti: B tanggung jawab sosial biasa — E korbankan waktu dan dana pribadi.",
        "stem_keyword_anchor": "Kata kunci soal: \"membatalkan liburan berbayar\" dan \"mengeluarkan dana pribadinya\"",
        "trap_validation": "Kesadaran berbangsa (B) terasa cocok, tetapi hanya memotret bantuan umum tanpa menghitung korban pribadi.",
        "winner_diff": "Rela berkorban (E) tepat karena melepas liburan berbayar dan dana pribadi demi pengungsi."
      }
    },
    {
      "id": "S6",
      "phase": "eksekusi_framework",
      "type": "transfer_pattern_summary",
      "start_sec": 113.0,
      "end_sec": 125.0,
      "tool": "CROSSFADE_PANEL",
      "vo_text": "Bawa aturan baku Bela Negara ini ke soal lain: cek dulu pengorbanan pribadi dari puncak gerbang. Bila ada dana atau waktu pribadi dikorbankan bagi bangsa, pilih Rela Berkorban, bukan sekadar Kesadaran Berbangsa.",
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
            "status": "focus_win",
            "tag": "Kunci Jawaban"
          }
        }
      },
      "analysis_panel": {
        "heading": "Tahap 4 • Pola 5 Nilai Bela Negara",
        "winner": "Kunci: Opsi E (Rela Berkorban)",
        "mnemonic": "Ada dana atau waktu pribadi dikorbankan demi sesama warga langsung naik kelas ke Rela Berkorban.",
        "confidence_badge": "Aturan Baku",
        "primary_ref": "UU No. 3/2002 jo. UU No. 23/2019 • 5 Nilai Dasar Bela Negara"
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
