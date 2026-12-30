from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "src" / "build_web_assets.py"
BANK_DIR = REPO_ROOT / "bank_soal"


def run_build(*args: str, expect_ok: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if expect_ok:
        assert proc.returncode == 0, f"Build failed: {proc.stderr}\n{proc.stdout}"
    else:
        assert proc.returncode != 0
    return proc


def copy_bank(tmp_path: Path) -> Path:
    bank = tmp_path / "bank_soal"
    bank.mkdir()
    for name in ("manifest_v1.json", "bank_twk_v1.json", "bank_tkp_v1.json"):
        shutil.copy2(BANK_DIR / name, bank / name)
    return bank


def test_success_generates_expected_assets(tmp_path: Path) -> None:
    out = tmp_path / "web_data"
    proc = run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out))
    assert "OK" in proc.stdout

    twk = json.loads((out / "bank_twk_v1.json").read_text(encoding="utf-8"))
    tkp = json.loads((out / "bank_tkp_v1.json").read_text(encoding="utf-8"))
    meta = json.loads((out / "web_meta.json").read_text(encoding="utf-8"))

    assert len(twk) == 484
    assert len(tkp) == 132
    assert meta["version"] == "2.1"
    assert meta["total_items"] == 616
    assert meta["domain_counts"] == {"TWK": 484, "TKP": 132}
    assert meta["source_counts"] == {
        "berasn_v1": 75,
        "dhedi_ghazali_v2": 409,
        "fandiap_v1": 75,
        "berasn_tkp_v21": 57,
    }
    assert len(meta["bank_hash"]) == 12
    assert meta["minimal_pair_count"] == 24
    assert sum(meta["subskill_counts"].values()) == 616
    assert meta["subskill_counts"]["TWK-NAS"] == 84
    assert meta["subskill_counts"]["TKP-SB"] == 26

    # Compact output is valid UTF-8 JSON with no ASCII escaping.
    raw_twk = (out / "bank_twk_v1.json").read_text(encoding="utf-8")
    assert "\\u" not in raw_twk


def test_build_is_deterministic(tmp_path: Path) -> None:
    out1 = tmp_path / "out1"
    out2 = tmp_path / "out2"
    run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out1))
    run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out2))
    for name in ("bank_twk_v1.json", "bank_tkp_v1.json", "web_meta.json"):
        assert (out1 / name).read_bytes() == (out2 / name).read_bytes()


def test_check_mode_passes_when_synced(tmp_path: Path) -> None:
    out = tmp_path / "out"
    run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out))
    proc = run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out), "--check")
    assert "sinkron" in proc.stdout


def test_check_mode_fails_when_missing_or_stale(tmp_path: Path) -> None:
    out = tmp_path / "out"
    proc = run_build("--check", "--bank-dir", str(BANK_DIR), "--out-dir", str(out), expect_ok=False)
    assert "belum ada" in proc.stderr

    run_build("--bank-dir", str(BANK_DIR), "--out-dir", str(out))
    (out / "web_meta.json").write_text("{}", encoding="utf-8")
    proc2 = run_build("--check", "--bank-dir", str(BANK_DIR), "--out-dir", str(out), expect_ok=False)
    assert "tidak sinkron" in proc2.stderr


def test_bad_checksum_fails(tmp_path: Path) -> None:
    bank = copy_bank(tmp_path)
    twk_path = bank / "bank_twk_v1.json"
    twk_path.write_text(twk_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    out = tmp_path / "out"
    proc = run_build("--bank-dir", str(bank), "--out-dir", str(out), expect_ok=False)
    assert "Checksum tidak cocok" in proc.stderr
    assert not out.exists()


def test_missing_bank_file_fails(tmp_path: Path) -> None:
    bank = copy_bank(tmp_path)
    (bank / "bank_tkp_v1.json").unlink()
    out = tmp_path / "out"
    proc = run_build("--bank-dir", str(bank), "--out-dir", str(out), expect_ok=False)
    assert "hilang" in proc.stderr


def test_script_uses_stdlib_only() -> None:
    source = SCRIPT.read_text(encoding="utf-8")
    for module in ("requests", "click", "pydantic", "numpy", "pandas"):
        assert f"import {module}" not in source
        assert f"from {module}" not in source


@pytest.mark.parametrize("flag", ["--bank-dir", "--out-dir", "--check"])
def test_cli_flags_recognized(flag: str) -> None:
    proc = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, check=True)
    assert flag in proc.stdout
