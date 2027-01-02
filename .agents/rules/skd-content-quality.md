# Invarian Kualitas Soal & Pembahasan SKD (`botSKD`)

Aturan ini berlaku untuk seluruh pembuatan, modifikasi, dan evaluasi soal maupun naskah pembahasan TWK dan TKP di repositori `botSKD`.

## 1. Wajib Berpedoman pada Korpus Knowledge (*Knowledge-First*)

Sebelum menyusun, memodifikasi, atau menilai soal, baca rujukan primer sesuai sub tema:
- **TWK:** `twk_skd_cpns_berasn/08_PLAYBOOK_DISKRIMINATOR_OPSI_TWK.md` + `bank_soal_twk_dhedi_ghazali/01_RINGKASAN_POLA_SOAL_DAN_KUNCI_PEMBEDA.md` + modul pilar terkait:
  - `TWK-NAS` → `twk_skd_cpns_berasn/02_NASIONALISME.md`
  - `TWK-INT` → `twk_skd_cpns_berasn/03_INTEGRITAS.md`
  - `TWK-BEL` → `twk_skd_cpns_berasn/04_BELA_NEGARA.md`
  - `TWK-PIL` → `twk_skd_cpns_berasn/05_PILAR_NEGARA.md`
  - `TWK-BIN` → `twk_skd_cpns_berasn/06_BAHASA_INDONESIA.md`
- **TKP:** `tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md` + `bank_soal_dan_materi_tkp_berasn/01_PANDUAN_CORE_VALUES_DAN_STRATEGI_TKP.md` + modul aspek terkait:
  - `TKP-PP` → `tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md`
  - `TKP-JK` → `tkp_skd_cpns_fandiap/03_JEJARING_KERJA.md`
  - `TKP-SB` → `tkp_skd_cpns_fandiap/04_SOSIAL_BUDAYA.md`
  - `TKP-TIK` → `tkp_skd_cpns_fandiap/05_TIK_TEKNOLOGI_INFORMASI.md`
  - `TKP-PRO` → `tkp_skd_cpns_fandiap/06_PROFESIONALISME.md`
  - `TKP-AR` → `tkp_skd_cpns_fandiap/07_ANTI_RADIKALISME.md`
- **Rubrik & Kalibrasi Fakta:** `docs/SCHEMA_AND_RUBRIC.md` (termasuk daftar koreksi `[Catatan Verifikasi]` — jangan mengulang slip historis seperti Perang Diponegoro `1925–1930`, `PKI` saat membahas `PPKI`, `UU No. 3 Tahun 2022`, `Pasal 33` 4 ayat, atau `18 provinsi`).

## 2. Standar Soal HOTS & Pengecoh Realistis (*Story-Grounded*)

- **Nol premis fiktif pada TWK:** seluruh 5 opsi A sampai E wajib menempel pada fakta atau dilema yang benar-benar ada di cerita soal. Kesalahan pengecoh harus datang dari salah konsep, salah level, racun klausa akhir, atau sikap ekstrem — bukan mengarang kejadian baru.
- **Pengecoh TKP bergradasi 5–4–3–2–1:** petakan setiap opsi ke pola pengecoh resmi (12 pola TKP). Pada Poin 1–2 TKP, alasan mengelak atau palsu yang diucapkan ASN boleh muncul sebagai *perilaku salah ASN*, bukan mengubah premis cerita.
- **Anti-bias & anti-plagiarisme:** rasio panjang opsi `max/min <= 1,6x`; kunci jawaban (atau Poin 5) dilarang menjadi opsi terpanjang; soal modifikasi orisinal memakai ID `<SUB>-ORIG-NNN` dengan kemiripan kata rendah dan 0 salinan 5 kata berurutan.

## 3. Isolasi Konten Publik

Soal modifikasi orisinal (`*-ORIG-*`) hanya disimpan di `docs/video_packs/`. Dilarang memasukkannya ke `bank_soal/`, `web/`, atau `~/.gemini/config/skills/skd-twk-tkp-drill/`.

## 4. Pembahasan Polos (`bahasa-indonesia-plain` + RASA) & Anti-Skip Konsep

- Wajib mengajarkan syarat mutlak / ciri konsep sub tema secara eksplisit, lalu mengadu 2 finalis melalui **titik beda 2 opsi ↔ kata kunci penentu di teks soal**.
- Kode taksonomi internal (`Klaster 1..8`, `Q1..Q8`, `Sumbu 1..6`, `Uji Inklusi`, `hilirisasi`, `telos`, `tail-clause`, `robot SOP`, `pingpong`, `one man show`, `stage 1..4`) hanya disimpan di metadata JSON — terjemahkan 100% ke bahasa Indonesia polos saat tampil di layar atau dibacakan.
