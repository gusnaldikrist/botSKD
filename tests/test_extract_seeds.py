"""Tests for src/extract_seeds.py (SKD-02)."""

from __future__ import annotations

import ast
from collections import Counter
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import extract_seeds  # noqa: E402


TWK_CIT_RE = re.compile(r"^\[Part #\d+ \| \d{2}:\d{2}\]$")
TKP_CIT_RE = re.compile(r"^\[V\d{3} \| \d{4} \| \d{2}:\d{2}\]$")


def test_stdlib_only_imports() -> None:
    source = (SRC_DIR / "extract_seeds.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])

    non_stdlib = imported - sys.stdlib_module_names
    assert not non_stdlib, f"Non-stdlib imports found: {sorted(non_stdlib)}"


def test_twk_corpus_counts_and_citations() -> None:
    twk = extract_seeds.build_twk_manifest(REPO_ROOT)
    assert twk["domain"] == "TWK"
    assert twk["counts"] == {
        "matrix_rows_raw": 134,
        "matrix_rows_unique": 130,
        "minimal_pairs": 18,
        "mini_drills": 10,
        "verification_alerts": 74,
        "mvp_total_slots": 75,
    }
    assert len(twk["matrix_seeds"]) == 134
    assert len(twk["minimal_pair_seeds"]) == 18
    assert len(twk["mini_drill_seeds"]) == 10
    assert len(twk["verification_alerts"]) == 74
    assert len(twk["dedup_log"]) == 4

    for seed in twk["matrix_seeds"]:
        assert seed["citations"], f"Empty citations on {seed['seed_id']}"
        for cit in seed["citations"]:
            assert "`" not in cit and r"\|" not in cit
            assert TWK_CIT_RE.match(cit), f"Bad TWK citation {cit!r} in {seed['seed_id']}"

    for mp in twk["minimal_pair_seeds"]:
        assert mp["citations"]
        for cit in mp["citations"]:
            assert TWK_CIT_RE.match(cit)

    for drill in twk["mini_drill_seeds"]:
        assert drill["citations"]
        for cit in drill["citations"]:
            assert TWK_CIT_RE.match(cit)


def test_tkp_corpus_counts_and_citations() -> None:
    tkp = extract_seeds.build_tkp_manifest(REPO_ROOT)
    assert tkp["domain"] == "TKP"
    assert tkp["counts"] == {
        "matrix_rows_raw": 112,
        "matrix_rows_unique": 105,
        "minimal_pairs": 18,
        "mini_drills": 10,
        "verification_alerts": 21,
        "mvp_total_slots": 75,
    }
    assert len(tkp["matrix_seeds"]) == 112
    assert len(tkp["minimal_pair_seeds"]) == 18
    assert len(tkp["mini_drill_seeds"]) == 10
    assert len(tkp["verification_alerts"]) == 21
    assert len(tkp["dedup_log"]) == 7

    for seed in tkp["matrix_seeds"]:
        assert seed["citations"], f"Empty citations on {seed['seed_id']}"
        for cit in seed["citations"]:
            assert "`" not in cit and r"\|" not in cit
            assert TKP_CIT_RE.match(cit), f"Bad TKP citation {cit!r} in {seed['seed_id']}"

    for mp in tkp["minimal_pair_seeds"]:
        assert mp["citations"]
        for cit in mp["citations"]:
            assert TKP_CIT_RE.match(cit)

    for drill in tkp["mini_drill_seeds"]:
        assert drill["citations"]
        for cit in drill["citations"]:
            assert TKP_CIT_RE.match(cit)


def test_twk_mvp_slot_allocation() -> None:
    twk = extract_seeds.build_twk_manifest(REPO_ROOT)
    slots = twk["mvp_slots"]
    assert len(slots) == 75
    assert len({s["slot_id"] for s in slots}) == 75

    sub_counts = Counter(s["subskill"] for s in slots)
    assert sub_counts == {
        "TWK-NAS": 14,
        "TWK-INT": 14,
        "TWK-BEL": 14,
        "TWK-BIN": 12,
        "TWK-PIL": 21,
    }

    mp_slots = [s for s in slots if s["item_type"] == "minimal_pair"]
    assert len(mp_slots) == 24
    pair_counts = Counter(s["pair_id"] for s in mp_slots)
    assert len(pair_counts) == 12
    assert all(cnt == 2 for cnt in pair_counts.values())
    for s in mp_slots:
        assert s["pair_id"] is not None
        assert s["pair_variable"]

    # Subskill MP pair counts
    mp_pairs_per_sub = {
        sub: len({s["pair_id"] for s in mp_slots if s["subskill"] == sub})
        for sub in ("TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-BIN", "TWK-PIL")
    }
    assert mp_pairs_per_sub == {
        "TWK-NAS": 3,
        "TWK-INT": 3,
        "TWK-BEL": 2,
        "TWK-BIN": 1,
        "TWK-PIL": 3,
    }

    # TWK-BIN: 1 MP pair (2) + 5 corpus + 5 EYD-V
    bin_slots = [s for s in slots if s["subskill"] == "TWK-BIN"]
    eyd_slots = [s for s in bin_slots if s["eyd_v_slot"]]
    assert [s["slot_id"] for s in eyd_slots] == [
        "TWK-BIN-008",
        "TWK-BIN-009",
        "TWK-BIN-010",
        "TWK-BIN-011",
        "TWK-BIN-012",
    ]
    assert [s["source_seed_id"] for s in eyd_slots] == [
        "EYD-V-NEW-01",
        "EYD-V-NEW-02",
        "EYD-V-NEW-03",
        "EYD-V-NEW-04",
        "EYD-V-NEW-05",
    ]
    assert sum(1 for s in bin_slots if s["item_type"] == "cat_5opt" and not s["eyd_v_slot"]) == 5

    # TWK-PIL breakdown: 7 Pancasila (001-007), 8 UUD-1945 (008-015), 3 NKRI (016-018), 3 Bhinneka (019-021)
    pil_slots = [s for s in slots if s["subskill"] == "TWK-PIL"]
    assert [s["topic_group"] for s in pil_slots[0:7]] == ["Pancasila"] * 7
    assert [s["topic_group"] for s in pil_slots[7:15]] == ["UUD-1945"] * 8
    assert [s["topic_group"] for s in pil_slots[15:18]] == ["NKRI"] * 3
    assert [s["topic_group"] for s in pil_slots[18:21]] == ["Bhinneka"] * 3

    # No duplicate corpus seed IDs in cat_5opt slots
    cat_sources = [s["source_seed_id"] for s in slots if s["item_type"] == "cat_5opt"]
    assert len(cat_sources) == len(set(cat_sources))


def test_tkp_mvp_slot_allocation() -> None:
    tkp = extract_seeds.build_tkp_manifest(REPO_ROOT)
    slots = tkp["mvp_slots"]
    assert len(slots) == 75
    assert len({s["slot_id"] for s in slots}) == 75

    sub_counts = Counter(s["subskill"] for s in slots)
    assert sub_counts == {
        "TKP-PP": 14,
        "TKP-JK": 12,
        "TKP-SB": 12,
        "TKP-TIK": 11,
        "TKP-PRO": 14,
        "TKP-AR": 12,
    }

    mp_slots = [s for s in slots if s["item_type"] == "minimal_pair"]
    assert len(mp_slots) == 24
    pair_counts = Counter(s["pair_id"] for s in mp_slots)
    assert len(pair_counts) == 12
    assert all(cnt == 2 for cnt in pair_counts.values())
    for sub in ("TKP-PP", "TKP-JK", "TKP-SB", "TKP-TIK", "TKP-PRO", "TKP-AR"):
        assert len({s["pair_id"] for s in mp_slots if s["subskill"] == sub}) == 2

    cat_sources = [s["source_seed_id"] for s in slots if s["item_type"] == "cat_5opt"]
    assert len(cat_sources) == len(set(cat_sources))


def test_verification_alert_auto_tagging() -> None:
    twk = extract_seeds.build_twk_manifest(REPO_ROOT)
    by_id_twk = {s["seed_id"]: s for s in twk["matrix_seeds"]}

    # Verify Diponegoro / Part #25 alert exists and matches via match_twk_alerts
    diponegoro_alerts = [
        a for a in twk["verification_alerts"] if "Diponegoro" in a["keywords"]
    ]
    assert len(diponegoro_alerts) >= 2
    assert extract_seeds.match_twk_alerts(
        ["[Part #25 | 03:59]"], "Perang Diponegoro 1825-1830", twk["verification_alerts"]
    )

    # Corpus matrix seeds touching Linggarjati (Part #45), Pasal 33, sukuisme
    linggarjati_seeds = [
        s for s in twk["matrix_seeds"]
        if "linggarjati" in (s["scenario"] + " " + s["correct_direction"] + " " + s["distractor_pattern"]).lower()
    ]
    assert linggarjati_seeds
    assert all(s["verification_required"] and s["verification_alert_ids"] for s in linggarjati_seeds)

    pasal33_seeds = [s for s in twk["matrix_seeds"] if "pasal 33" in s["scenario"].lower()]
    assert pasal33_seeds
    assert all(s["verification_required"] and s["verification_alert_ids"] for s in pasal33_seeds)

    sukuisme_seeds = [
        s for s in twk["matrix_seeds"]
        if "sukuisme" in (s["scenario"] + " " + s["correct_direction"] + " " + s["distractor_pattern"]).lower()
    ]
    assert sukuisme_seeds
    assert all(s["verification_required"] and s["verification_alert_ids"] for s in sukuisme_seeds)

    # At least some TWK matrix seeds remain clean (not 100% blindly tagged)
    assert any(not s["verification_required"] for s in by_id_twk.values())

    tkp = extract_seeds.build_tkp_manifest(REPO_ROOT)
    legacy_seeds = [
        s for s in tkp["matrix_seeds"]
        if any(code in " ".join(s["citations"]) for code in ("V085", "V093", "V068", "V071"))
    ]
    assert len(legacy_seeds) == 17
    assert all(s["verification_required"] and s["verification_alert_ids"] for s in legacy_seeds)

    # Synthetic check for [Teks opsi di layar tidak dibacakan utuh]
    alerts = tkp["verification_alerts"]
    matched = extract_seeds.match_tkp_alerts(
        ["[V003 | 2026 | 12:00]"],
        "Skenario kuis dengan [Teks opsi di layar tidak dibacakan utuh]",
        alerts,
    )
    assert matched, "Expected incomplete option text marker to match TKP alert"


def test_deduplicate_matrix_seeds_synthetic() -> None:
    seeds = [
        {
            "seed_id": "S1",
            "module_code": "M1",
            "source_file": "f1.md",
            "line_no": 10,
            "scenario": "Warga baru menyalakan musik keras saat istirahat siang.",
            "citations": ["[V010 | 2024 | 17:13]"],
        },
        {
            "seed_id": "S2",
            "module_code": "M1",
            "source_file": "f1.md",
            "line_no": 11,
            "scenario": "Warga baru menyalakan musik keras saat istirahat siang.",
            "citations": ["[V010 | 2024 | 17:13]"],
        },
        {
            "seed_id": "S3",
            "module_code": "M2",
            "source_file": "f2.md",
            "line_no": 20,
            "scenario": "Warga baru menyalakan musik keras saat istirahat siang!",
            "citations": ["[V010 | 2024 | 17:13]"],
        },
    ]
    log = extract_seeds.deduplicate_matrix_seeds(seeds)
    # Same-module row S2 is not cross-module deduplicated; cross-module S3 is deduplicated against S1
    assert not seeds[0]["is_duplicate"]
    assert not seeds[1]["is_duplicate"]
    assert seeds[2]["is_duplicate"]
    assert seeds[2]["duplicate_of"] == "S1"
    assert len(log) == 1
    assert log[0]["duplicate_seed_id"] == "S3"


def test_byte_identical_determinism_and_disk_outputs(tmp_path: Path) -> None:
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    assert extract_seeds.main(["--root", str(REPO_ROOT), "--out-dir", str(out1)]) == 0
    assert extract_seeds.main(["--root", str(REPO_ROOT), "--out-dir", str(out2)]) == 0

    for fname in ("seeds_twk.json", "seeds_tkp.json"):
        b1 = (out1 / fname).read_bytes()
        b2 = (out2 / fname).read_bytes()
        disk = (REPO_ROOT / "data" / fname).read_bytes()
        assert b1 == b2, f"Non-deterministic bytes for {fname}"
        assert b1 == disk, f"On-disk data/{fname} differs from fresh run"
        # Ensure valid JSON
        json.loads(disk.decode("utf-8"))
