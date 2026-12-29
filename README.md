# botSKD

Proyek dikembangkan menggunakan Antigravity dengan integrasi context multi-agent ke Obsidian.

## Struktur
- `src/` — Source code aplikasi
- `tests/` — File testing / unit test
- `.agents/` — Konfigurasi aturan dan workflow agent
- `AGENTS.md` — Konvensi & instruksi proyek untuk AI agent
- `.ignore` / `.rgignore` — batas pencarian agent (data/venv/binary tidak dicari default)

## Context & Log
Dokumentasi PRD, Session Log, Decisions, dan Changelog tersimpan di Obsidian Vault:
`~/vault/01-Projects/botSKD/`

- **Hub proyek**: `index.md` (BUKAN `spec.md`)
- **Format logging kanonik**: `~/dev/_template/.agents/rules/vault-logging.md`
- **Kontrak global / vault**: `~/AGENTS.md`, `~/dev/AGENTS.md`, `~/vault/AGENTS.md`

## Memulai
1. Buka folder ini di IDE/agent.
2. Baca `AGENTS.md` di repo ini dan `~/vault/AGENTS.md`.
3. Lihat hub proyek di vault untuk spesifikasi & status.
