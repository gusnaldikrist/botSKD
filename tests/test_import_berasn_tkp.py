"""Tests for src/import_berasn_tkp.py (TB-02)."""

from __future__ import annotations

import ast
from collections import Counter
import json
from pathlib import Path
import re
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import import_berasn_tkp  # noqa: E402
import validate_bank  # noqa: E402


EXPECTED_DRAFT_SPECS = [
    (
        "berasn_tkp_draft_01_pelayanan_publik.json",
        "TKP-PP",
        3,
        0,
        "TKP-PP-101",
        "TKP-PP-103",
    ),
    (
        "berasn_tkp_draft_02_jejaring_kerja.json",
        "TKP-JK",
        1,
        0,
        "TKP-JK-101",
        "TKP-JK-101",
    ),
    (
        "berasn_tkp_draft_03_sosial_budaya.json",
        "TKP-SB",
        14,
        0,
        "TKP-SB-101",
        "TKP-SB-114",
    ),
    (
        "berasn_tkp_draft_04a_tik_full.json",
        "TKP-TIK",
        1,
        0,
        "TKP-TIK-101",
        "TKP-TIK-101",
    ),
    (
        "berasn_tkp_draft_05a_profesionalisme_full.json",
        "TKP-PRO",
        9,
        0,
        "TKP-PRO-101",
        "TKP-PRO-109",
    ),
    (
        "berasn_tkp_draft_06_anti_radikalisme.json",
        "TKP-AR",
        12,
        0,
        "TKP-AR-101",
        "TKP-AR-112",
    ),
    (
        "berasn_tkp_draft_04b_tik_calibrated.json",
        "TKP-TIK",
        9,
        9,
        "TKP-TIK-102",
        "TKP-TIK-110",
    ),
    (
        "berasn_tkp_draft_05b_profesionalisme_calibrated.json",
        "TKP-PRO",
        8,
        8,
        "TKP-PRO-110",
        "TKP-PRO-117",
    ),
]

EXPECTED_RATIO_GT_2_2_SEEDS = {
    "BA-TKP-AR-001",
    "BA-TKP-PRO-005",
    "BA-TKP-SB-003",
    "BA-TKP-AR-011",
    "BA-TKP-PRO-006",
    "BA-TKP-PRO-009",
}


def _run_import(out_dir: Path, seed: int | None = None) -> int:
    argv = [
        "--input-dir",
        str(REPO_ROOT / "bank_soal_dan_materi_tkp_berasn"),
        "--out-dir",
        str(out_dir),
        "--v1-bank",
        str(REPO_ROOT / "bank_soal" / "bank_tkp_v1.json"),
    ]
    if seed is not None:
        argv.extend(["--seed", str(seed)])
    return import_berasn_tkp.main(argv)


def _all_draft_items(out_dir: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for fname, *_ in EXPECTED_DRAFT_SPECS:
        items.extend(json.loads((out_dir / fname).read_text(encoding="utf-8")))
    return items


def _load_source_cards() -> dict[str, dict[str, Any]]:
    cards: dict[str, dict[str, Any]] = {}
    for fname in import_berasn_tkp.SOURCE_FILE_TOTALS:
        parsed = import_berasn_tkp.parse_markdown_cards(
            REPO_ROOT / "bank_soal_dan_materi_tkp_berasn" / fname,
            f"bank_soal_dan_materi_tkp_berasn/{fname}",
        )
        for card in parsed:
            cards[card["old_id"]] = card
    return cards


def test_stdlib_only_imports() -> None:
    source = (SRC_DIR / "import_berasn_tkp.py").read_text(encoding="utf-8")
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


def test_full_corpus_import_counts_ids_seed_ids_and_distribution(tmp_path: Path) -> None:
    assert _run_import(tmp_path) == 0

    all_items: list[dict[str, Any]] = []
    all_ids: list[str] = []
    for fname, subskill, count, expected_partial, first_id, last_id in EXPECTED_DRAFT_SPECS:
        fpath = tmp_path / fname
        assert fpath.is_file(), f"Missing {fname}"
        items = json.loads(fpath.read_text(encoding="utf-8"))
        assert len(items) == count, f"{fname}: expected {count}, got {len(items)}"
        assert items[0]["id"] == first_id
        assert items[-1]["id"] == last_id

        partial_count = sum(
            1 for it in items if it["_raw_source_status"] == "Parsial Audio"
        )
        assert partial_count == expected_partial, f"{fname}: partial count mismatch"

        for it in items:
            assert validate_bank.REQUIRED_TOP_LEVEL_KEYS and set(
                validate_bank.REQUIRED_TOP_LEVEL_KEYS
            ).issubset(it.keys())
            assert it["domain"] == "TKP"
            assert it["subskill"] == subskill
            assert it["item_type"] == "cat_5opt"
            assert it["pair_id"] is None and it["pair_variable"] is None
            assert it["seed_id"].startswith("BA-")
            assert it["grounding"]["source_files"]
            for sf in it["grounding"]["source_files"]:
                assert sf.startswith("bank_soal_dan_materi_tkp_berasn/")
                assert (REPO_ROOT / sf).is_file()
            assert it["grounding"]["citations"]
            for cit in it["grounding"]["citations"]:
                assert validate_bank.TKP_CITATION_RE.fullmatch(
                    cit
                ), f"Invalid cit {cit!r} in {it['id']}"

            scores = it["scoring"]["scores"]
            assert set(scores.keys()) == set(import_berasn_tkp.OPTION_KEYS)
            assert set(it["options"].keys()) == set(import_berasn_tkp.OPTION_KEYS)
            assert len(set(it["options"].values())) == 5
            if it["_raw_source_status"] == "Parsial Audio":
                assert it["rule_confidence"] == "HEURISTIK_PEMATERI"
                assert isinstance(it["_raw_other_options_note"], str)
                assert it["_raw_other_options_note"]
                assert sorted(v for v in scores.values() if v is not None) == [5]
                assert it["_letter_map_old_to_new"][it["_raw_point_5_letter"]] == (
                    import_berasn_tkp.get_poin_5_letter(it)
                )
            else:
                assert it["rule_confidence"] == "HARD_RULE"
                assert it["_raw_other_options_note"] is None
                assert sorted(scores.values()) == [1, 2, 3, 4, 5]
                assert all(isinstance(v, int) for v in scores.values())
            all_ids.append(it["id"])
        all_items.extend(items)

    assert len(all_items) == 57
    assert len(set(all_ids)) == 57
    full_items = [
        it for it in all_items if it["_raw_source_status"] != "Parsial Audio"
    ]
    partial_items = [
        it for it in all_items if it["_raw_source_status"] == "Parsial Audio"
    ]
    assert len(full_items) == 40
    assert len(partial_items) == 17

    # PR latihan mandiri in 04_SOSIAL_BUDAYA.md is ignored (no card, no options).
    assert _load_source_cards() and len(_load_source_cards()) == 57
    assert not any("besok melahirkan" in it["stem"] for it in all_items)

    # Distribution: total 57 and full 40 both inside 18%-22% (acceptance 16%-24%).
    for subset in (all_items, full_items):
        counts = Counter(import_berasn_tkp.get_poin_5_letter(it) for it in subset)
        for k in import_berasn_tkp.OPTION_KEYS:
            pct = counts[k] / len(subset) * 100.0
            assert 18.0 <= pct <= 22.0, f"{len(subset)} Poin-5 {k}={pct:.2f}% outside 18%-22%"
            assert 16.0 <= pct <= 24.0
    full_counts = Counter(
        import_berasn_tkp.get_poin_5_letter(it) for it in full_items
    )
    assert full_counts == {k: 8 for k in import_berasn_tkp.OPTION_KEYS}

    # Report checks
    report = json.loads(
        (tmp_path / "berasn_tkp_import_report.json").read_text(encoding="utf-8")
    )
    assert report["summary"]["total_cards"] == 57
    assert report["summary"]["full_gradation"] == 40
    assert report["summary"]["partial_audio"] == 17
    assert report["summary"]["draft_files"] == 8
    assert report["summary"]["distribution_passed"] is True
    assert report["summary"]["ignored_pr_sections"]

    raw = report["distribution_poin_5"]["raw"]
    assert raw["all_57"]["counts"] == {"A": 7, "B": 15, "C": 10, "D": 14, "E": 11}
    assert raw["full_40"]["counts"] == {"A": 3, "B": 12, "C": 8, "D": 9, "E": 8}
    assert raw["partial_17"]["counts"] == {"A": 4, "B": 3, "C": 2, "D": 5, "E": 3}
    assert raw["all_57"]["longest_poin5_count"] == 20
    assert raw["all_57"]["longest_poin5_pct"] == 35.09
    assert raw["full_40"]["longest_poin5_count"] == 16
    assert raw["full_40"]["longest_poin5_pct"] == 40.0

    after = report["distribution_poin_5"]["after_rebalance"]
    for key in ("all_57", "full_40"):
        for k in import_berasn_tkp.OPTION_KEYS:
            pct = after[key]["percentages"][k]
            assert 18.0 <= pct <= 22.0

    assert report["parsial_audio_count"] == 17
    assert len(report["parsial_audio"]) == 17
    assert all(entry["has_other_options_note"] for entry in report["parsial_audio"])

    assert report["length_bias"]["raw_all_57_longest_poin5_pct"] == 35.09
    assert report["length_bias"]["raw_full_40_longest_poin5_pct"] == 40.0
    assert report["length_bias"]["items_ratio_gt_2_2_count"] == 6
    ratio_seeds = {
        entry["seed_id"] for entry in report["length_bias"]["items_ratio_gt_2_2"]
    }
    assert ratio_seeds == EXPECTED_RATIO_GT_2_2_SEEDS

    flag = report["flags"]["TKP-SB-004"]
    assert flag["new_id"] == "TKP-SB-104"
    assert flag["seed_id"] == "BA-TKP-SB-004"
    assert "pemotong rumput" in flag["issue"]
    assert "tangga" in flag["issue"]

    overlap = report["overlap_check_v1"]
    assert overlap["reference_bank"] == "bank_soal/bank_tkp_v1.json"
    assert overlap["reference_count"] == 75
    assert overlap["hits_count"] == 0
    assert overlap["max_similarity"]["similarity"] < 0.65


def test_parsing_specific_cards_and_permutation_alignment(tmp_path: Path) -> None:
    assert _run_import(tmp_path) == 0
    draft_items = _all_draft_items(tmp_path)
    by_seed = {it["seed_id"]: it for it in draft_items}
    source_cards = _load_source_cards()

    # Exact seed_id mapping covers all 57 source cards.
    assert set(by_seed) == {f"BA-{old_id}" for old_id in source_cards}

    # Specific ID assignments called out in the ticket.
    assert by_seed["BA-TKP-TIK-010"]["id"] == "TKP-TIK-101"
    assert by_seed["BA-TKP-TIK-010"]["_raw_source_status"] == "Verbatim & Skor Terverifikasi"
    assert by_seed["BA-TKP-TIK-001"]["id"] == "TKP-TIK-102"
    assert by_seed["BA-TKP-TIK-001"]["_raw_source_status"] == "Parsial Audio"
    assert by_seed["BA-TKP-PRO-001"]["id"] == "TKP-PRO-101"
    assert by_seed["BA-TKP-PRO-015"]["id"] == "TKP-PRO-107"
    assert by_seed["BA-TKP-PRO-014"]["id"] == "TKP-PRO-117"

    # TKP-SB-004 flag retained verbatim in draft.
    sb004 = by_seed["BA-TKP-SB-004"]
    assert sb004["id"] == "TKP-SB-104"
    assert "pemotong rumput" in sb004["stem"]
    assert any("tangga" in v for v in sb004["options"].values())
    assert "inkonsistensi_pemotong_rumput_dan_tangga" in sb004["_curation_flags"]
    assert sb004["_raw_verification_note"]

    # Every permutation synchronizes option texts, scores, analysis, and notes.
    for item in draft_items:
        card = source_cards[item["seed_id"][3:]]
        mapping = item["_letter_map_old_to_new"]
        assert set(mapping.keys()) == set(import_berasn_tkp.OPTION_KEYS)
        assert set(mapping.values()) == set(import_berasn_tkp.OPTION_KEYS)
        for old_key, new_key in mapping.items():
            assert item["options"][new_key] == card["options"][old_key]
            assert item["rationale"]["option_analysis"][new_key] == card["reasons"][old_key]
            assert item["scoring"]["scores"][new_key] == card["scores"][old_key]
        assert mapping[card["poin_5_letter"]] == import_berasn_tkp.get_poin_5_letter(item)

        if card["status"] == "Parsial Audio":
            note = item["_raw_other_options_note"]
            new_note_letters = set(
                re.findall(r"\*\*([A-E]):\*\*", note)
            )
            new_non_p5 = set(import_berasn_tkp.OPTION_KEYS) - {
                import_berasn_tkp.get_poin_5_letter(item)
            }
            assert new_note_letters == new_non_p5


def test_determinism_across_runs_and_seeds(tmp_path: Path) -> None:
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    out3 = tmp_path / "run3"

    assert _run_import(out1) == 0
    assert _run_import(out2) == 0
    assert _run_import(out3, seed=999) == 0

    all_files = [spec[0] for spec in EXPECTED_DRAFT_SPECS] + [
        "berasn_tkp_import_report.json"
    ]
    for fname in all_files:
        assert (out1 / fname).read_bytes() == (out2 / fname).read_bytes(), (
            f"Non-deterministic: {fname}"
        )

    # Different seed still yields balanced distributions and same IDs.
    items_1 = _all_draft_items(out1)
    items_3 = _all_draft_items(out3)
    assert [it["id"] for it in items_1] == [it["id"] for it in items_3]
    assert any(
        (out1 / fname).read_bytes() != (out3 / fname).read_bytes()
        for fname in all_files
    )
    for subset_label, predicate in (
        ("all", lambda it: True),
        ("full", lambda it: it["_raw_source_status"] != "Parsial Audio"),
    ):
        subset = [it for it in items_3 if predicate(it)]
        counts = Counter(import_berasn_tkp.get_poin_5_letter(it) for it in subset)
        for k in import_berasn_tkp.OPTION_KEYS:
            pct = counts[k] / len(subset) * 100.0
            assert 18.0 <= pct <= 22.0, f"seed=999 {subset_label} {k}={pct:.2f}%"
