#!/usr/bin/env python3
"""Deterministic Markdown Importer & Poin-5 Key Rebalancer for TKP berASN (TB-02).

Parses the 6 TKP Markdown bank files in `bank_soal_dan_materi_tkp_berasn/`:
  - 40 `Verbatim & Skor Terverifikasi` cards (full 5-4-3-2-1 gradation table)
  - 17 `Parsial Audio` cards (5 options list + verified Poin-5 letter + notes)
  - Ignores the standalone PR question in `04_SOSIAL_BUDAYA.md` (no options/scores)

Assigns `101+` IDs per aspect, `seed_id: "BA-<OLD_ID>"`, deterministically permutes
option positions (texts + scores moved synchronously) so the Poin-5 letter is balanced
on the full 57-item set and on the 40-item full-gradation subset, and writes:
  - 8 `data/berasn_tkp_draft_*.json` files (57 drafts total)
  - `data/berasn_tkp_import_report.json`

Uses Python 3.12 standard library only.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
import json
from pathlib import Path
import random
import re
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEED = 20261230
OPTION_KEYS: tuple[str, ...] = ("A", "B", "C", "D", "E")
OPTION_INDEX = {k: i for i, k in enumerate(OPTION_KEYS)}
SOURCE_DIR_REL = "bank_soal_dan_materi_tkp_berasn"
REPORT_FILENAME = "berasn_tkp_import_report.json"

CITATION_RE = re.compile(
    r"\A\[PART #[A-Za-z0-9-]+ \| \d{2}:\d{2}[–-]\d{2}:\d{2}\]\Z"
)
CARD_HEADER_RE = re.compile(r"^### \[(TKP-[A-Z]+-\d+)\]\s+[—-]\s+(.+?)\s*$")
FULL_ROW_RE = re.compile(
    r"^\| \*\*([1-5])\*\* \| \*\*([A-E])\*\* \| (.+?) \| (.+?) \|$", re.MULTILINE
)
PARTIAL_ROW_RE = re.compile(
    r"^\| \*\*5\*\* \| \*\*([A-E])\*\* \| (.+?) \| (.+?) \|$", re.MULTILINE
)
OPTION_LINE_RE = re.compile(r"^- \*\*([A-E])\.\*\*\s*(.+?)\s*$", re.MULTILINE)
OTHER_NOTE_LETTER_RE = re.compile(r"\*\*([A-E]):\*\*")

PRIMARY_REFS: dict[str, str] = {
    "TKP-PP": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Berorientasi Pelayanan)",
    "TKP-JK": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Kolaboratif)",
    "TKP-SB": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Harmonis)",
    "TKP-TIK": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Adaptif)",
    "TKP-PRO": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Akuntabel dan Kompeten)",
    "TKP-AR": "UU ASN No. 20 Tahun 2023; BerAKHLAK (Loyal)",
}

# Raw card counts per source file (57 TKP cards total; PR in 04 is not a card).
SOURCE_FILE_TOTALS: dict[str, int] = {
    "02_PELAYANAN_PUBLIK.md": 3,
    "03_JEJARING_KERJA.md": 1,
    "04_SOSIAL_BUDAYA.md": 14,
    "05_TIK_TEKNOLOGI_INFORMASI.md": 10,
    "06_PROFESIONALISME.md": 17,
    "07_ANTI_RADIKALISME.md": 12,
}

TARGET_RANGE_PCT = (18.0, 22.0)
ACCEPTANCE_RANGE_PCT = (16.0, 24.0)


@dataclass(frozen=True)
class DraftSpec:
    rel_path: str
    subskill: str
    draft_filename: str
    id_start: int
    expected_count: int
    mode: str  # "all" | "full" | "partial"
    expected_partial: int


DRAFT_SPECS: tuple[DraftSpec, ...] = (
    DraftSpec(
        rel_path="02_PELAYANAN_PUBLIK.md",
        subskill="TKP-PP",
        draft_filename="berasn_tkp_draft_01_pelayanan_publik.json",
        id_start=101,
        expected_count=3,
        mode="all",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="03_JEJARING_KERJA.md",
        subskill="TKP-JK",
        draft_filename="berasn_tkp_draft_02_jejaring_kerja.json",
        id_start=101,
        expected_count=1,
        mode="all",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="04_SOSIAL_BUDAYA.md",
        subskill="TKP-SB",
        draft_filename="berasn_tkp_draft_03_sosial_budaya.json",
        id_start=101,
        expected_count=14,
        mode="all",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="05_TIK_TEKNOLOGI_INFORMASI.md",
        subskill="TKP-TIK",
        draft_filename="berasn_tkp_draft_04a_tik_full.json",
        id_start=101,
        expected_count=1,
        mode="full",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="06_PROFESIONALISME.md",
        subskill="TKP-PRO",
        draft_filename="berasn_tkp_draft_05a_profesionalisme_full.json",
        id_start=101,
        expected_count=9,
        mode="full",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="07_ANTI_RADIKALISME.md",
        subskill="TKP-AR",
        draft_filename="berasn_tkp_draft_06_anti_radikalisme.json",
        id_start=101,
        expected_count=12,
        mode="all",
        expected_partial=0,
    ),
    DraftSpec(
        rel_path="05_TIK_TEKNOLOGI_INFORMASI.md",
        subskill="TKP-TIK",
        draft_filename="berasn_tkp_draft_04b_tik_calibrated.json",
        id_start=102,
        expected_count=9,
        mode="partial",
        expected_partial=9,
    ),
    DraftSpec(
        rel_path="06_PROFESIONALISME.md",
        subskill="TKP-PRO",
        draft_filename="berasn_tkp_draft_05b_profesionalisme_calibrated.json",
        id_start=110,
        expected_count=8,
        mode="partial",
        expected_partial=8,
    ),
)


def normalize_text(text: str) -> str:
    """Lowercase and collapse whitespace for stem similarity comparisons."""
    return " ".join(text.strip().lower().split())


def extract_citations(raw_sumber: str) -> list[str]:
    """Extract verbatim `[PART #... | MM:SS–MM:SS]` citations from a Sumber line."""
    cleaned = raw_sumber.replace("\\|", "|")
    citations: list[str] = []
    for bracket_body in re.findall(r"\[([^\[\]]+)\]", cleaned):
        for piece in bracket_body.split(";"):
            token = piece.strip()
            if token:
                citations.append(f"[{token}]")
    return citations


def parse_other_options_note(note: str) -> dict[str, str]:
    """Split `Catatan Opsi Lain` (`**B:** ... **C:** ...`) into letter -> note text."""
    matches = list(OTHER_NOTE_LETTER_RE.finditer(note))
    result: dict[str, str] = {}
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(note)
        result[match.group(1)] = note[start:end].strip()
    return result


def parse_markdown_cards(md_path: Path, source_rel: str) -> list[dict[str, Any]]:
    """Parse all `### [TKP-...]` cards from one Markdown bank file."""
    text = md_path.read_text(encoding="utf-8")
    raw_blocks = [
        block.strip()
        for block in re.split(r"(?=^### )", text, flags=re.MULTILINE)
        if block.strip().startswith("### ")
    ]
    cards: list[dict[str, Any]] = []

    for block in raw_blocks:
        lines = block.splitlines()
        header_m = CARD_HEADER_RE.match(lines[0])
        if not header_m:
            raise ValueError(f"Malformed card header in {source_rel}: {lines[0]!r}")
        old_id, topic_raw = header_m.group(1), header_m.group(2).strip()

        sumber_m = re.search(r"^- \*\*Sumber:\*\*\s+(.+)$", block, re.MULTILINE)
        status_m = re.search(
            r"^- \*\*Status Verifikasi Layar:\*\*\s+`([^`]+)`", block, re.MULTILINE
        )
        dilema_m = re.search(r"^- \*\*Dilema Utama:\*\*\s+(.+)$", block, re.MULTILINE)
        if not (sumber_m and status_m):
            raise ValueError(f"Missing Sumber/Status metadata on {old_id} in {source_rel}")

        citations = extract_citations(sumber_m.group(1))
        if not citations or any(not CITATION_RE.fullmatch(c) for c in citations):
            raise ValueError(f"Invalid citation(s) on {old_id} in {source_rel}: {citations!r}")

        status = status_m.group(1).strip()
        if status not in ("Verbatim & Skor Terverifikasi", "Parsial Audio"):
            raise ValueError(f"Unexpected Status Verifikasi Layar {status!r} on {old_id}")

        soal_m = re.search(
            r"\*\*Soal:\*\*\s*\n(.*?)\n\n\*\*(?:Opsi Jawaban:|Gradasi Skor dan Pembahasan Opsi:)",
            block,
            re.DOTALL,
        )
        if not soal_m:
            raise ValueError(f"Missing Soal block on {old_id} in {source_rel}")
        stem = " ".join(soal_m.group(1).strip().splitlines()).strip()

        takeaway_m = re.search(
            r"^\*\*Poin Kunci \(\*Takeaway\*\):\*\*\s+(.+)$", block, re.MULTILINE
        )
        takeaway_raw = takeaway_m.group(1).strip() if takeaway_m else ""
        verification_note = None
        note_m = re.search(r"\s*\[Catatan Verifikasi:\s*(.+?)\]\s*$", takeaway_raw)
        if note_m:
            verification_note = note_m.group(1).strip()
            takeaway = takeaway_raw[: note_m.start()].strip()
        else:
            takeaway = takeaway_raw

        other_note = None
        other_note_m = re.search(
            r"^\*\*Catatan Opsi Lain:\*\*\s*(.+)$", block, re.MULTILINE
        )
        if other_note_m:
            other_note = other_note_m.group(1).strip()

        if status == "Verbatim & Skor Terverifikasi":
            rows = FULL_ROW_RE.findall(block)
            if len(rows) != 5:
                raise ValueError(f"Expected 5 gradation rows on {old_id}, got {len(rows)}")
            options: dict[str, str] = {}
            scores: dict[str, int] = {}
            reasons: dict[str, str] = {}
            for score_str, letter, opt_text, reason in rows:
                if letter in options:
                    raise ValueError(f"Duplicate option letter {letter} on {old_id}")
                options[letter] = opt_text.strip()
                scores[letter] = int(score_str)
                reasons[letter] = reason.strip()
            if set(options) != set(OPTION_KEYS) or set(scores.values()) != {1, 2, 3, 4, 5}:
                raise ValueError(f"Invalid full gradation table on {old_id}: {scores}")
            poin_5 = next(k for k, v in scores.items() if v == 5)
        else:
            options = {
                m.group(1): m.group(2).strip()
                for m in OPTION_LINE_RE.finditer(block)
            }
            if set(options) != set(OPTION_KEYS):
                raise ValueError(
                    f"Expected options A..E list on {old_id}, got {sorted(options)}"
                )
            rows = PARTIAL_ROW_RE.findall(block)
            if len(rows) != 1:
                raise ValueError(f"Expected single Poin-5 row on {old_id}, got {len(rows)}")
            poin_5, table_text, poin5_reason = rows[0][0], rows[0][1].strip(), rows[0][2].strip()
            if options[poin_5] != table_text:
                raise ValueError(
                    f"Poin-5 text mismatch on {old_id}: list={options[poin_5]!r} table={table_text!r}"
                )
            if not other_note:
                raise ValueError(f"Missing Catatan Opsi Lain on partial card {old_id}")
            note_map = parse_other_options_note(other_note)
            if set(note_map) != set(OPTION_KEYS) - {poin_5}:
                raise ValueError(
                    f"Catatan Opsi Lain letter coverage mismatch on {old_id}: {sorted(note_map)}"
                )
            reasons = dict(note_map)
            reasons[poin_5] = poin5_reason
            scores = {k: None for k in OPTION_KEYS}
            scores[poin_5] = 5

        cards.append(
            {
                "old_id": old_id,
                "topic_raw": topic_raw,
                "source_file": source_rel,
                "citations": citations,
                "status": status,
                "dilema_utama": dilema_m.group(1).strip() if dilema_m else None,
                "stem": stem,
                "options": {k: options[k] for k in OPTION_KEYS},
                "scores": {k: scores[k] for k in OPTION_KEYS},
                "reasons": {k: reasons[k] for k in OPTION_KEYS},
                "poin_5_letter": poin_5,
                "other_options_note": other_note,
                "takeaway": takeaway,
                "verification_note": verification_note,
            }
        )

    return cards


def build_draft_item(
    card: dict[str, Any],
    new_id: str,
    subskill: str,
) -> dict[str, Any]:
    """Convert a parsed card into a canonical draft JSON object with temp fields."""
    is_partial = card["status"] == "Parsial Audio"
    scores = dict(card["scores"])
    options = dict(card["options"])
    reasons = dict(card["reasons"])
    poin_5 = card["poin_5_letter"]

    if is_partial:
        score_tags = {
            k: (
                "poin_5_terverifikasi_audio"
                if k == poin_5
                else "draft_perlu_kalibrasi_tb05"
            )
            for k in OPTION_KEYS
        }
    else:
        score_tags = {
            k: f"draft_poin_{scores[k]}_perlu_kurasi" for k in OPTION_KEYS
        }

    lengths = {k: len(options[k].strip()) for k in OPTION_KEYS}
    ratio = max(lengths.values()) / min(lengths.values())
    curation_flags: list[str] = []
    if is_partial:
        curation_flags.append("parsial_audio_perlu_kalibrasi_tb05")
    if ratio > 2.2:
        curation_flags.append("rasio_panjang_opsi_gt_2_2")
    if card["old_id"] == "TKP-SB-004":
        curation_flags.append("inkonsistensi_pemotong_rumput_dan_tangga")

    option_analysis = {k: reasons[k] for k in OPTION_KEYS}
    key_reason = card["takeaway"] or reasons[poin_5]

    return {
        "id": new_id,
        "domain": "TKP",
        "subskill": subskill,
        "topic_tag": card["topic_raw"],
        "item_type": "cat_5opt",
        "pair_id": None,
        "pair_variable": None,
        "difficulty": "medium",
        "stem": card["stem"],
        "options": options,
        "scoring": {
            "scores": scores,
            "score_tags": score_tags,
        },
        "discriminator_axis": f"Draft {subskill} ({card['topic_raw']})",
        "decision_tree_node": "Draft",
        "trap_tags": ["draft_needs_curation"],
        "rule_confidence": "HEURISTIK_PEMATERI" if is_partial else "HARD_RULE",
        "grounding": {
            "source_files": [card["source_file"]],
            "citations": list(card["citations"]),
            "primary_ref": PRIMARY_REFS[subskill],
        },
        "rationale": {
            "key_reason": key_reason,
            "option_analysis": option_analysis,
            "mnemonic": "[DRAFT] Perlu jembatan keledai ringkas.",
            "point_5_vs_4_diff": None,
        },
        "seed_id": f"BA-{card['old_id']}",
        "_raw_source_status": card["status"],
        "_raw_dilema": card["dilema_utama"],
        "_raw_takeaway": card["takeaway"],
        "_raw_verification_note": card["verification_note"],
        "_raw_other_options_note": card["other_options_note"],
        "_raw_point_5_letter": poin_5,
        "_letter_map_old_to_new": {k: k for k in OPTION_KEYS},
        "_curation_flags": curation_flags,
        "_needs_curation": True,
        "_similar_to": [],
    }


def get_poin_5_letter(item: dict[str, Any]) -> str:
    """Return the option letter scored 5 (Poin 5) from a draft item."""
    scores = item["scoring"]["scores"]
    fives = [k for k in OPTION_KEYS if scores.get(k) == 5]
    if len(fives) != 1:
        raise ValueError(f"Item {item.get('id')} does not have exactly one Poin-5 letter")
    return fives[0]


def _compute_profile_distribution(n: int, rng: random.Random) -> dict[str, int]:
    """Deterministically distribute n Poin-5 slots across A..E (as even as possible)."""
    base, rem = divmod(n, len(OPTION_KEYS))
    extra_letters = list(OPTION_KEYS)
    rng.shuffle(extra_letters)
    extras = set(extra_letters[:rem])
    return {k: base + (1 if k in extras else 0) for k in OPTION_KEYS}


def apply_deterministic_permutation(
    item: dict[str, Any],
    target_poin_5: str,
) -> None:
    """Cyclically shift option labels so the Poin-5 text lands on target_poin_5.

    Texts, scores, score_tags, rationale.option_analysis, and note letter markers
    are all moved synchronously.
    """
    old_poin_5 = item["_raw_point_5_letter"]
    offset = (OPTION_INDEX[target_poin_5] - OPTION_INDEX[old_poin_5]) % len(OPTION_KEYS)
    old_to_new = {
        OPTION_KEYS[idx]: OPTION_KEYS[(idx + offset) % len(OPTION_KEYS)]
        for idx in range(len(OPTION_KEYS))
    }
    new_to_old = {new: old for old, new in old_to_new.items()}

    old_options = item["options"]
    old_scores = item["scoring"]["scores"]
    old_tags = item["scoring"]["score_tags"]
    old_analysis = item["rationale"]["option_analysis"]

    item["options"] = {nk: old_options[new_to_old[nk]] for nk in OPTION_KEYS}
    item["scoring"]["scores"] = {nk: old_scores[new_to_old[nk]] for nk in OPTION_KEYS}
    item["scoring"]["score_tags"] = {nk: old_tags[new_to_old[nk]] for nk in OPTION_KEYS}
    item["rationale"]["option_analysis"] = {
        nk: old_analysis[new_to_old[nk]] for nk in OPTION_KEYS
    }
    note = item.get("_raw_other_options_note")
    if note:
        item["_raw_other_options_note"] = OTHER_NOTE_LETTER_RE.sub(
            lambda m: f"**{old_to_new[m.group(1)]}:**", note
        )
    item["_letter_map_old_to_new"] = {k: old_to_new[k] for k in OPTION_KEYS}

    if get_poin_5_letter(item) != target_poin_5:
        raise ValueError(f"Permutation failed to place Poin 5 on {target_poin_5} for {item['id']}")


def rebalance_poin_5(
    full_items: list[dict[str, Any]],
    partial_items: list[dict[str, Any]],
    rng: random.Random,
) -> None:
    """Balance Poin-5 letters: exactly even on full subset, 18%-22% on all 57."""
    full_targets = _compute_profile_distribution(len(full_items), rng)
    total_targets = _compute_profile_distribution(len(full_items) + len(partial_items), rng)
    partial_targets = {
        k: total_targets[k] - full_targets[k] for k in OPTION_KEYS
    }
    if any(v < 0 for v in partial_targets.values()):
        raise ValueError(f"Negative partial targets: {partial_targets}")

    for items, targets in ((full_items, full_targets), (partial_items, partial_targets)):
        slots: list[str] = []
        for k in OPTION_KEYS:
            slots.extend([k] * targets[k])
        if len(slots) != len(items):
            raise ValueError("Slot count mismatch during rebalance")
        rng.shuffle(slots)
        for item, target_key in zip(items, slots):
            apply_deterministic_permutation(item, target_key)


def distribution_stats(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Poin-5 letter distribution and aggregate longest-Poin-5 length bias."""
    total = len(items)
    counts: Counter[str] = Counter()
    longest_count = 0
    for item in items:
        p5 = get_poin_5_letter(item)
        counts[p5] += 1
        lengths = {k: len(item["options"][k].strip()) for k in OPTION_KEYS}
        if lengths[p5] == max(lengths.values()):
            longest_count += 1
    return {
        "total": total,
        "counts": {k: counts[k] for k in OPTION_KEYS},
        "percentages": {
            k: round(counts[k] / total * 100.0, 2) if total else 0.0
            for k in OPTION_KEYS
        },
        "longest_poin5_count": longest_count,
        "longest_poin5_pct": round(longest_count / total * 100.0, 2) if total else 0.0,
    }


def check_distribution_range(
    stats: dict[str, Any],
    label: str,
    range_pct: tuple[float, float],
) -> None:
    lo, hi = range_pct
    if stats["total"] == 0:
        return
    for k in OPTION_KEYS:
        pct = stats["percentages"][k]
        if pct < lo or pct > hi:
            raise ValueError(
                f"{label}: Poin-5 {k} share {pct:.2f}% outside {lo:.1f}%-{hi:.1f}%"
            )


def load_v1_tkp_items(v1_bank_path: Path) -> list[dict[str, Any]]:
    """Load reference TKP v1.0 items (exclude any BA-* v2.1 items if merged later)."""
    if not v1_bank_path.is_file():
        return []
    parsed = json.loads(v1_bank_path.read_text(encoding="utf-8"))
    if not isinstance(parsed, list):
        return []
    return [
        item
        for item in parsed
        if isinstance(item, dict)
        and item.get("domain") == "TKP"
        and isinstance(item.get("stem"), str)
        and not str(item.get("seed_id") or "").startswith("BA-")
    ]


def detect_stem_overlap(
    draft_items: list[dict[str, Any]],
    reference_items: list[dict[str, Any]],
    threshold: float = 0.65,
) -> dict[str, Any]:
    """Compare draft stems against reference TKP v1.0 stems; attach `_similar_to`."""
    ref_norm = [
        (str(it.get("id")), normalize_text(str(it["stem"]))) for it in reference_items
    ]
    best_per_draft: list[dict[str, Any]] = []
    hits: list[dict[str, Any]] = []

    for item in draft_items:
        draft_stem = normalize_text(item["stem"])
        matches: list[dict[str, Any]] = []
        best: dict[str, Any] | None = None
        for ref_id, ref_stem in ref_norm:
            ratio = SequenceMatcher(None, draft_stem, ref_stem).ratio()
            rounded = round(ratio, 4)
            candidate = {
                "draft_id": item["id"],
                "draft_seed_id": item["seed_id"],
                "target_id": ref_id,
                "similarity": rounded,
            }
            if best is None or (rounded, ref_id) > (best["similarity"], best["target_id"]):
                best = candidate
            if ratio >= threshold:
                matches.append(
                    {
                        "target_id": ref_id,
                        "corpus": "v1.0",
                        "similarity": rounded,
                    }
                )
        matches.sort(key=lambda m: (-m["similarity"], m["target_id"]))
        item["_similar_to"] = matches
        if matches:
            for m in matches:
                hits.append(
                    {
                        "draft_id": item["id"],
                        "draft_seed_id": item["seed_id"],
                        "target_id": m["target_id"],
                        "similarity": m["similarity"],
                    }
                )
        if best is not None:
            best_per_draft.append(best)

    best_per_draft.sort(key=lambda m: (-m["similarity"], m["draft_id"], m["target_id"]))
    hits.sort(key=lambda m: (-m["similarity"], m["draft_id"], m["target_id"]))
    return {
        "reference_count": len(reference_items),
        "threshold": threshold,
        "hits_count": len(hits),
        "hits": hits,
        "max_similarity": best_per_draft[0] if best_per_draft else None,
        "top_matches": best_per_draft[:5],
    }


def run_import(
    input_dir: Path,
    out_dir: Path,
    v1_bank_path: Path,
    seed: int = DEFAULT_SEED,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Execute the deterministic TKP berASN import pipeline and write artifacts."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)

    # Parse each source file once and enforce expected card totals.
    parsed_by_file: dict[str, list[dict[str, Any]]] = {}
    for rel_name, expected_total in SOURCE_FILE_TOTALS.items():
        md_path = input_dir / rel_name
        source_rel = f"{SOURCE_DIR_REL}/{rel_name}"
        cards = parse_markdown_cards(md_path, source_rel)
        if len(cards) != expected_total:
            raise ValueError(
                f"{rel_name}: expected {expected_total} cards, got {len(cards)}"
            )
        parsed_by_file[rel_name] = cards

    # Build draft batches pre-permutation.
    spec_items: list[list[dict[str, Any]]] = []
    all_items: list[dict[str, Any]] = []
    for spec in DRAFT_SPECS:
        cards = parsed_by_file[spec.rel_path]
        if spec.mode == "full":
            selected = [c for c in cards if c["status"] != "Parsial Audio"]
        elif spec.mode == "partial":
            selected = [c for c in cards if c["status"] == "Parsial Audio"]
        else:
            selected = list(cards)

        if len(selected) != spec.expected_count:
            raise ValueError(
                f"{spec.draft_filename}: expected {spec.expected_count} cards, got {len(selected)}"
            )
        partial_count = sum(1 for c in selected if c["status"] == "Parsial Audio")
        if partial_count != spec.expected_partial:
            raise ValueError(
                f"{spec.draft_filename}: expected {spec.expected_partial} partial, got {partial_count}"
            )

        batch: list[dict[str, Any]] = []
        for offset, card in enumerate(selected):
            new_id = f"{spec.subskill}-{spec.id_start + offset:03d}"
            batch.append(build_draft_item(card, new_id=new_id, subskill=spec.subskill))
        spec_items.append(batch)
        all_items.extend(batch)

    if len(all_items) != 57:
        raise ValueError(f"Expected 57 total drafts, got {len(all_items)}")
    if len({it["id"] for it in all_items}) != 57:
        raise ValueError("Duplicate draft IDs produced")

    full_items = [it for it in all_items if it["_raw_source_status"] != "Parsial Audio"]
    partial_items = [it for it in all_items if it["_raw_source_status"] == "Parsial Audio"]
    if len(full_items) != 40 or len(partial_items) != 17:
        raise ValueError(
            f"Expected 40 full + 17 partial, got {len(full_items)} + {len(partial_items)}"
        )

    # Raw metrics before permutation.
    raw_all_stats = distribution_stats(all_items)
    raw_full_stats = distribution_stats(full_items)
    raw_partial_stats = distribution_stats(partial_items)

    # Deterministic Poin-5 key rebalance.
    rebalance_poin_5(full_items, partial_items, rng=rng)

    after_all_stats = distribution_stats(all_items)
    after_full_stats = distribution_stats(full_items)
    after_partial_stats = distribution_stats(partial_items)
    check_distribution_range(after_all_stats, "all_57", TARGET_RANGE_PCT)
    check_distribution_range(after_full_stats, "full_40", TARGET_RANGE_PCT)
    check_distribution_range(after_all_stats, "all_57_acceptance", ACCEPTANCE_RANGE_PCT)
    check_distribution_range(after_full_stats, "full_40_acceptance", ACCEPTANCE_RANGE_PCT)

    # Length-ratio > 2.2x diagnostics (same after permutation since text lengths move with option).
    ratio_items: list[dict[str, Any]] = []
    for item in all_items:
        lengths = {k: len(item["options"][k].strip()) for k in OPTION_KEYS}
        max_len, min_len = max(lengths.values()), min(lengths.values())
        ratio = max_len / min_len
        if ratio > 2.2:
            ratio_items.append(
                {
                    "id": item["id"],
                    "seed_id": item["seed_id"],
                    "source_id": item["seed_id"][3:],
                    "ratio": round(ratio, 4),
                    "max_len": max_len,
                    "min_len": min_len,
                    "option_lengths": lengths,
                }
            )
    ratio_items.sort(key=lambda x: (-x["ratio"], x["id"]))

    # Overlap check against TKP v1.0 reference bank.
    v1_items = load_v1_tkp_items(v1_bank_path)
    try:
        v1_rel = v1_bank_path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        v1_rel = v1_bank_path.as_posix()
    overlap = detect_stem_overlap(all_items, v1_items, threshold=0.65)

    # Write 8 draft files.
    file_reports: list[dict[str, Any]] = []
    for spec, batch in zip(DRAFT_SPECS, spec_items):
        dest = out_dir / spec.draft_filename
        dest.write_text(
            json.dumps(batch, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        stats = distribution_stats(batch)
        file_reports.append(
            {
                "draft_filename": spec.draft_filename,
                "subskill": spec.subskill,
                "source_file": f"{SOURCE_DIR_REL}/{spec.rel_path}",
                "count": len(batch),
                "full_count": sum(
                    1 for it in batch if it["_raw_source_status"] != "Parsial Audio"
                ),
                "partial_count": sum(
                    1 for it in batch if it["_raw_source_status"] == "Parsial Audio"
                ),
                "id_range": f"{batch[0]['id']}..{batch[-1]['id']}" if batch else "",
                "seed_id_range": (
                    f"{batch[0]['seed_id']}..{batch[-1]['seed_id']}" if batch else ""
                ),
                "poin_5_counts": stats["counts"],
                "poin_5_percentages": stats["percentages"],
            }
        )

    # Partial Audio listing (17 items).
    partial_report: list[dict[str, Any]] = []
    for item in sorted(partial_items, key=lambda x: x["id"]):
        partial_report.append(
            {
                "id": item["id"],
                "seed_id": item["seed_id"],
                "source_id": item["seed_id"][3:],
                "source_file": item["grounding"]["source_files"][0],
                "citation": item["grounding"]["citations"][0],
                "raw_point_5_letter": item["_raw_point_5_letter"],
                "point_5_letter": get_poin_5_letter(item),
                "letter_map_old_to_new": item["_letter_map_old_to_new"],
                "has_other_options_note": bool(item["_raw_other_options_note"]),
            }
        )

    sb004 = next((it for it in all_items if it["seed_id"] == "BA-TKP-SB-004"), None)
    if sb004 is None:
        raise ValueError("Expected card TKP-SB-004 not found")

    report: dict[str, Any] = {
        "generated_by": "src/import_berasn_tkp.py",
        "ticket": "TB-02",
        "seed": seed,
        "source_dir": SOURCE_DIR_REL,
        "summary": {
            "total_cards": len(all_items),
            "full_gradation": len(full_items),
            "partial_audio": len(partial_items),
            "draft_files": len(DRAFT_SPECS),
            "source_files_parsed": len(SOURCE_FILE_TOTALS),
            "ignored_pr_sections": [
                {
                    "source_file": f"{SOURCE_DIR_REL}/04_SOSIAL_BUDAYA.md",
                    "description": "Latihan Mandiri (PR) PART #9 tanpa opsi dan tanpa skor diabaikan",
                }
            ],
            "target_range_pct": list(TARGET_RANGE_PCT),
            "acceptance_range_pct": list(ACCEPTANCE_RANGE_PCT),
            "distribution_passed": True,
        },
        "distribution_poin_5": {
            "raw": {
                "all_57": raw_all_stats,
                "full_40": raw_full_stats,
                "partial_17": raw_partial_stats,
            },
            "after_rebalance": {
                "all_57": after_all_stats,
                "full_40": after_full_stats,
                "partial_17": after_partial_stats,
            },
        },
        "length_bias": {
            "raw_all_57_longest_poin5_pct": raw_all_stats["longest_poin5_pct"],
            "raw_full_40_longest_poin5_pct": raw_full_stats["longest_poin5_pct"],
            "items_ratio_gt_2_2_count": len(ratio_items),
            "items_ratio_gt_2_2": ratio_items,
        },
        "parsial_audio_count": len(partial_report),
        "parsial_audio": partial_report,
        "flags": {
            "TKP-SB-004": {
                "new_id": sb004["id"],
                "seed_id": sb004["seed_id"],
                "source_file": sb004["grounding"]["source_files"][0],
                "citation": sb004["grounding"]["citations"][0],
                "issue": "stem menyebut 'pemotong rumput' sedangkan opsi A-E menyebut 'tangga'",
                "verification_note": sb004["_raw_verification_note"],
                "action_required_in": "TB-03",
            }
        },
        "overlap_check_v1": {
            "reference_bank": v1_rel,
            "reference_version": "v1.0",
            **overlap,
        },
        "file_reports": file_reports,
    }

    report_path = out_dir / REPORT_FILENAME
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return report


def format_summary(report: dict[str, Any]) -> str:
    """Render a concise human-readable summary for CLI output."""
    summary = report["summary"]
    dist = report["distribution_poin_5"]
    lines = [
        "=== berASN TKP Importer Summary (TB-02) ===",
        f"Parsed: {summary['total_cards']} | Full: {summary['full_gradation']} | "
        f"Partial Audio: {summary['partial_audio']} | Draft files: {summary['draft_files']}",
        "\n-- Per-File Draft Metrics --",
    ]
    for fr in report["file_reports"]:
        counts = fr["poin_5_counts"]
        n = fr["count"]
        dist_str = " ".join(
            f"{k}:{counts[k]}({counts[k] / n * 100:.1f}%)" for k in OPTION_KEYS
        )
        lines.append(
            f"  {fr['draft_filename']} ({fr['id_range']}): {n} items "
            f"(full={fr['full_count']}, partial={fr['partial_count']}) | Poin5=[{dist_str}]"
        )

    for label, key in (("all_57", "all_57"), ("full_40", "full_40"), ("partial_17", "partial_17")):
        raw = dist["raw"][key]
        after = dist["after_rebalance"][key]
        raw_str = " ".join(
            f"{k}:{raw['counts'][k]}({raw['percentages'][k]:.1f}%)" for k in OPTION_KEYS
        )
        after_str = " ".join(
            f"{k}:{after['counts'][k]}({after['percentages'][k]:.1f}%)" for k in OPTION_KEYS
        )
        lines.append(f"\nPoin-5 {label} raw:   [{raw_str}]")
        lines.append(f"Poin-5 {label} after: [{after_str}]")

    lb = report["length_bias"]
    lines.append(
        f"\nLength bias raw: all_57={lb['raw_all_57_longest_poin5_pct']:.1f}%, "
        f"full_40={lb['raw_full_40_longest_poin5_pct']:.1f}% | "
        f"ratio > 2.2x items: {lb['items_ratio_gt_2_2_count']}"
    )
    for item in lb["items_ratio_gt_2_2"]:
        lines.append(f"  {item['id']} ({item['seed_id']}): {item['ratio']:.2f}x")

    flag = report["flags"]["TKP-SB-004"]
    lines.append(
        f"\nFlag {flag['seed_id']} -> {flag['new_id']}: {flag['issue']}"
    )
    ov = report["overlap_check_v1"]
    max_sim = ov["max_similarity"]
    max_txt = (
        f"{max_sim['similarity']:.4f} ({max_sim['draft_id']} vs {max_sim['target_id']})"
        if max_sim
        else "n/a"
    )
    lines.append(
        f"Overlap vs TKP v1.0 ({ov['reference_count']} items, threshold {ov['threshold']:.2f}): "
        f"{ov['hits_count']} hit(s) | max similarity {max_txt}"
    )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Import TKP berASN Markdown bank into 8 draft JSONs and a report."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=REPO_ROOT / SOURCE_DIR_REL,
        help="Input directory containing TKP berASN Markdown bank files.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "data",
        help="Output directory for draft JSON and report files.",
    )
    parser.add_argument(
        "--v1-bank",
        type=Path,
        default=REPO_ROOT / "bank_soal" / "bank_tkp_v1.json",
        help="Path to TKP v1.0 reference bank JSON for stem overlap detection.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Deterministic PRNG seed for Poin-5 option permutation.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    report = run_import(
        input_dir=args.input_dir,
        out_dir=args.out_dir,
        v1_bank_path=args.v1_bank,
        seed=args.seed,
        repo_root=REPO_ROOT,
    )
    print(format_summary(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
