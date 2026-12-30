#!/usr/bin/env python3
"""Build & verify web simulation assets for botSKD v1.1.

Python 3.12 standard library only. Reads the canonical question banks from
``bank_soal/``, verifies their SHA-256 checksums against ``manifest_v1.json``,
then writes compact JSON copies plus ``web_meta.json`` into ``web/data/``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BANK_DIR = REPO_ROOT / "bank_soal"
DEFAULT_OUT_DIR = REPO_ROOT / "web" / "data"

BANK_FILES = ("bank_twk_v1.json", "bank_tkp_v1.json")


class BuildError(Exception):
    """Raised when the build cannot proceed safely."""


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise BuildError(f"File tidak ditemukan: {path}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise BuildError(f"Gagal membaca JSON {path}: {exc}") from exc


def load_and_verify(bank_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], bytes, bytes]:
    """Verify manifest checksums and return manifest + both bank item lists."""
    manifest_path = bank_dir / "manifest_v1.json"
    manifest = _read_json(manifest_path)
    if not isinstance(manifest, dict):
        raise BuildError(f"Manifest harus berupa objek JSON: {manifest_path}")

    expected_hashes = manifest.get("sha256")
    if not isinstance(expected_hashes, dict):
        raise BuildError(f"Manifest tidak memiliki blok sha256 yang valid: {manifest_path}")

    raw_bytes: dict[str, bytes] = {}
    for name in BANK_FILES:
        path = bank_dir / name
        if not path.is_file():
            raise BuildError(f"Bank soal hilang: {path}")
        data = path.read_bytes()
        expected = expected_hashes.get(name)
        if not isinstance(expected, str) or not expected:
            raise BuildError(f"Checksum untuk {name} tidak ada di manifest: {manifest_path}")
        actual = _sha256_bytes(data)
        if actual != expected:
            raise BuildError(
                f"Checksum tidak cocok untuk {name}: manifest={expected} aktual={actual}"
            )
        raw_bytes[name] = data

    twk = json.loads(raw_bytes["bank_twk_v1.json"].decode("utf-8"))
    tkp = json.loads(raw_bytes["bank_tkp_v1.json"].decode("utf-8"))
    if not isinstance(twk, list) or not isinstance(tkp, list):
        raise BuildError("Bank soal harus berupa array JSON (list item).")

    return manifest, twk, tkp, raw_bytes["bank_twk_v1.json"], raw_bytes["bank_tkp_v1.json"]


def build_meta(manifest: dict[str, Any], twk: list[dict[str, Any]], tkp: list[dict[str, Any]]) -> dict[str, Any]:
    combined = _sha256_bytes(
        (str(manifest["sha256"]["bank_twk_v1.json"]) + ":" + str(manifest["sha256"]["bank_tkp_v1.json"])).encode("utf-8")
    )[:12]

    subskill_counts: dict[str, int] = {}
    for item in (*twk, *tkp):
        sub = str(item["subskill"])
        subskill_counts[sub] = subskill_counts.get(sub, 0) + 1

    pair_ids: set[str] = set()
    for item in (*twk, *tkp):
        if item.get("item_type") == "minimal_pair" and item.get("pair_id"):
            pair_ids.add(str(item["pair_id"]))

    source_counts = manifest.get("source_counts") or {
        "berasn_v1": sum(1 for it in twk if not str(it.get("seed_id") or "").startswith("DG-")),
        "dhedi_ghazali_v2": sum(1 for it in twk if str(it.get("seed_id") or "").startswith("DG-")),
    }

    return {
        "version": str(manifest.get("version", "1.0")),
        "bank_hash": combined,
        "total_items": len(twk) + len(tkp),
        "domain_counts": {"TWK": len(twk), "TKP": len(tkp)},
        "source_counts": source_counts,
        "subskill_counts": subskill_counts,
        "minimal_pair_count": len(pair_ids),
    }


def _compact_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"


def _pretty_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build_outputs(bank_dir: Path) -> dict[str, str]:
    """Return mapping filename -> exact text content for web/data/."""
    manifest, twk, tkp, _twk_raw, _tkp_raw = load_and_verify(bank_dir)
    meta = build_meta(manifest, twk, tkp)
    return {
        "bank_twk_v1.json": _compact_json(twk),
        "bank_tkp_v1.json": _compact_json(tkp),
        "web_meta.json": _pretty_json(meta),
    }


def write_outputs(out_dir: Path, outputs: dict[str, str]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        (out_dir / name).write_text(content, encoding="utf-8")


def check_outputs(out_dir: Path, outputs: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for name, expected in outputs.items():
        path = out_dir / name
        if not path.is_file():
            problems.append(f"Berkas output belum ada: {path}")
            continue
        actual = path.read_text(encoding="utf-8")
        if actual != expected:
            problems.append(f"Berkas output tidak sinkron: {path}")
    return problems


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="build_web_assets.py",
        description="Verifikasi SHA-256 bank soal dan bangun aset web/data/.",
    )
    parser.add_argument("--bank-dir", default=str(DEFAULT_BANK_DIR), help="Direktori bank_soal/")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Direktori output web/data/")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verifikasi output yang sudah ada tanpa menulis ulang berkas.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    bank_dir = Path(args.bank_dir).expanduser()
    out_dir = Path(args.out_dir).expanduser()

    try:
        outputs = build_outputs(bank_dir)
        if args.check:
            problems = check_outputs(out_dir, outputs)
            if problems:
                for problem in problems:
                    print(f"ERROR: {problem}", file=sys.stderr)
                return 1
            print(f"OK: aset web sinkron di {out_dir}")
            return 0
        write_outputs(out_dir, outputs)
        print(f"OK: {len(outputs)} berkas aset ditulis ke {out_dir}")
        return 0
    except BuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
