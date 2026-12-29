# AGENTS.md — Konvensi Proyek botSKD

> Baca juga: `~/AGENTS.md` (kontrak global), `~/dev/AGENTS.md` (peta portofolio), `~/vault/AGENTS.md` (vault).
> Vault hub: `~/vault/01-Projects/botSKD/index.md` · Kode: `~/dev/botSKD/`

## 0. Konteks

Proyek `botSKD` memakai context layer multi-agent: kode di `~/dev/botSKD`, logging/dokumentasi di `~/vault/01-Projects/botSKD/`. Keduanya berpasangan. Hub vault memakai `index.md` (bukan `spec.md`).

## 1. Struktur

- `src/` — source code; `tests/` — unit test.
- `.agents/rules/` — `vault-logging.md` (format kanonik), `git-convention.md`, `code-style.md`.
- `.agents/workflows/` — `new-feature.md`.
- `docs/` (opsional) — spesifikasi/arsitektur; ringkas dan on-demand, jangan cache seluruh codebase.

## 2. Aturan Utama

1. **Logging wajib ke vault** setelah task/sesi — `.agents/rules/vault-logging.md`; format kanonik: `~/dev/_template/.agents/rules/vault-logging.md`.
2. **Frontmatter YAML** wajib di note vault (title/date/tags/status/project; `updated` untuk living doc); tag proyek lowercase.
3. **Wikilink** untuk tautan dalam vault; dilarang `file:///...`. Rujukan ke kode pakai path `~/dev/...`.
4. **Git:** Conventional Commits, branch `feat/x`/`fix/x`, atomic, jangan force push ke `main`. **Tanpa persetujuan eksplisit user, JANGAN commit/push.**
5. **Data Tier 3** (data/, artifacts/, .venv/, file >5 MB) di-ignore git & search; jangan dibaca utuh; jangan `rg -uuu`. Rahasia (`.env`, `*.session`) tidak pernah dibaca/dicetak.
6. **Simplicity:** minimum code; tanpa abstraksi spekulatif; perubahan surgical.

## 3. Perintah

```bash
# sesuaikan dengan stack proyek
pytest -q            # atau perintah tes lain
```

## 4. Rujukan

| Tujuan | Lokasi |
|---|---|
| Kontrak global | `~/AGENTS.md` |
| Peta portofolio | `~/dev/AGENTS.md` |
| Aturan vault | `~/vault/AGENTS.md` |
| Hub proyek (vault) | `~/vault/01-Projects/botSKD/index.md` |
| Session log / ADR / changelog | `~/vault/01-Projects/botSKD/` |
| Logging kanonik | `.agents/rules/vault-logging.md` |
