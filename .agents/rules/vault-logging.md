# Vault Logging Rule

Setiap selesai task/sesi di proyek botSKD, agent mencatat ringkasan ke `~/vault/01-Projects/botSKD/`.
Kontrak global: `~/AGENTS.md`; konvensi vault: `~/vault/AGENTS.md`.

## File Target & Format

### 1. Session Log (`session-log.md`)
Entri terbaru di **atas** (setelah `---`):

```markdown
### [YYYY-MM-DD HH:MM] — [Ringkasan 1 Baris Task]

**Task:** [Apa yang diminta user]
**Hasil:** [Apa yang berhasil dikerjakan]
**Files changed:** [Daftar file yang dibuat/diubah]
**Blocker:** [Jika ada kendala / -]
**Next:** [Langkah lanjutan yang disarankan / -]
```

### 2. Changelog (`changelog.md`)
1 baris terbaru di atas: `- [YYYY-MM-DD] \`[feat/fix/refactor/docs]\` — [Deskripsi ringkas]`.

### 3. Decisions Log (`decisions.md`)
Hanya untuk keputusan penting:
```markdown
### [YYYY-MM-DD] — [Judul Keputusan]
**Konteks:** [Masalah]
**Keputusan:** [Solusi]
**Alasan:** [Mengapa]
```

### 4. Index / Hub (`index.md`)
Hub proyek (bukan `spec.md`), semua dokumen menunjuk balik `> Kembali ke: [[index|📁 Ringkasan Proyek]]`.

## Frontmatter standar (note vault)
```yaml
---
title: ...
date: YYYY-MM-DD
updated: YYYY-MM-DD     # untuk living doc/index
tags:
  - session-log          # atau changelog / decision
  - project/botskd
status: active
project: botSKD
---
```

## Aturan
- Jangan lewatkan logging setelah menyelesaikan tugas.
- Tulis ringkas, padat (bukan copy-paste transkrip).
- Wikilink untuk tautan dalam vault; frontmatter YAML wajib; hub = `index.md`.
