#!/usr/bin/env python3
"""Release builder for botSKD v2.1.

Uses Python 3.12 standard library only.
1. Reads modular batch banks (bank_soal/twk_01..05, optional twk_dg_*, and
   tkp_01..06 plus optional tkp_ba_* berASN v2.1 batches).
2. Runs strict validation via validate_bank.py and aborts on any error.
3. Deterministically selects challenging new TKP v2.1 items (prioritizing
   Parsial Audio calibrated items + TKP-SB-104) for human spot-check and
   writes data/spot_check_sample_tkp_v21.md.
4. Compiles and freezes bank_soal/bank_twk_v1.json (484 items),
   bank_soal/bank_tkp_v1.json (132 items: 75 Fandi AP + 57 berASN v2.1),
   and bank_soal/manifest_v1.json (version 2.1), re-validating the compiled
   release bundles before completion.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from validate_bank import (  # noqa: E402
    EYD_PREFIX,
    OPTION_KEYS,
    format_text_report,
    get_best_key,
    validate_banks,
)

# SKD-10 flagged or revised items prioritized in spot-check sampling
SKD10_FLAGGED_TWK: tuple[str, ...] = (
    "TWK-NAS-003",
    "TWK-INT-006",
    "TWK-BEL-007",
    "TWK-BEL-010",
    "TWK-PIL-008",
    "TWK-PIL-016",
)
SKD10_FLAGGED_TKP: tuple[str, ...] = (
    "TKP-PP-005",
    "TKP-PP-012",
    "TKP-AR-001",
)

# Dhedi R Ghazali corpus Catatan Verifikasi items mapped to TWK-*-101+ IDs (31 items)
DHEDI_VERIFICATION_IDS: tuple[str, ...] = (
    "TWK-BEL-117",
    "TWK-BEL-122",
    "TWK-BEL-123",
    "TWK-BEL-127",
    "TWK-BEL-143",
    "TWK-BEL-146",
    "TWK-BIN-124",
    "TWK-INT-120",
    "TWK-INT-126",
    "TWK-NAS-138",
    "TWK-NAS-150",
    "TWK-NAS-163",
    "TWK-NAS-169",
    "TWK-PIL-111",
    "TWK-PIL-112",
    "TWK-PIL-124",
    "TWK-PIL-133",
    "TWK-PIL-154",
    "TWK-PIL-162",
    "TWK-PIL-163",
    "TWK-PIL-164",
    "TWK-PIL-165",
    "TWK-PIL-174",
    "TWK-PIL-192",
    "TWK-PIL-193",
    "TWK-PIL-234",
    "TWK-PIL-249",
    "TWK-PIL-254",
    "TWK-PIL-259",
    "TWK-PIL-272",
    "TWK-PIL-313",
)

# DG-08 Blind-Solver & Fact-Check flagged/revised items (20 items)
DG08_FLAGGED_TWK: tuple[str, ...] = (
    "TWK-BEL-134",
    "TWK-BEL-147",
    "TWK-BIN-109",
    "TWK-INT-103",
    "TWK-INT-118",
    "TWK-INT-127",
    "TWK-NAS-108",
    "TWK-NAS-116",
    "TWK-NAS-149",
    "TWK-NAS-154",
    "TWK-NAS-159",
    "TWK-NAS-168",
    "TWK-NAS-170",
    "TWK-PIL-201",
    "TWK-PIL-210",
    "TWK-PIL-217",
    "TWK-PIL-267",
    "TWK-PIL-271",
    "TWK-PIL-313",
    "TWK-PIL-314",
)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _load_batch_files(bank_dir: Path) -> tuple[list[Path], list[Path], list[dict[str, Any]], list[dict[str, Any]]]:
    twk_v1_paths = sorted(bank_dir.glob("twk_0[1-5]_*.json"))
    twk_dg_paths = sorted(bank_dir.glob("twk_dg_*.json"))
    tkp_paths = sorted(bank_dir.glob("tkp_0[1-6]_*.json"))
    tkp_ba_paths = sorted(bank_dir.glob("tkp_ba_*.json"))

    if len(twk_v1_paths) != 5:
        raise RuntimeError(f"Expected 5 TWK v1 batch files (twk_01..05), found {len(twk_v1_paths)} in {bank_dir}")
    if twk_dg_paths and len(twk_dg_paths) != 7:
        raise RuntimeError(f"Expected 7 TWK v2 batch files (twk_dg_*), found {len(twk_dg_paths)} in {bank_dir}")
    if len(tkp_paths) != 6:
        raise RuntimeError(f"Expected 6 TKP batch files (tkp_01..06), found {len(tkp_paths)} in {bank_dir}")

    twk_v1_items: list[dict[str, Any]] = []
    for p in twk_v1_paths:
        twk_v1_items.extend(json.loads(p.read_text(encoding="utf-8")))
    if len(twk_v1_items) != 75:
        raise RuntimeError(f"Expected 75 TWK v1 items, found {len(twk_v1_items)}")

    twk_dg_items: list[dict[str, Any]] = []
    for p in twk_dg_paths:
        twk_dg_items.extend(json.loads(p.read_text(encoding="utf-8")))
    if twk_dg_paths and len(twk_dg_items) != 409:
        raise RuntimeError(f"Expected 409 TWK v2 (Dhedi) items, found {len(twk_dg_items)}")

    tkp_items: list[dict[str, Any]] = []
    for p in tkp_paths:
        tkp_items.extend(json.loads(p.read_text(encoding="utf-8")))
    tkp_fandiap_count = len(tkp_items)
    if tkp_fandiap_count != 75:
        raise RuntimeError(f"Expected 75 TKP v1 items, found {tkp_fandiap_count}")

    tkp_ba_items: list[dict[str, Any]] = []
    for p in tkp_ba_paths:
        tkp_ba_items.extend(json.loads(p.read_text(encoding="utf-8")))
    if tkp_ba_paths and len(tkp_ba_items) != 57:
        raise RuntimeError(f"Expected 57 TKP berASN v2.1 items, found {len(tkp_ba_items)}")

    twk_paths = [*twk_v1_paths, *twk_dg_paths]
    twk_items = [*twk_v1_items, *twk_dg_items]
    tkp_items = [*tkp_items, *tkp_ba_items]
    tkp_paths = [*tkp_paths, *tkp_ba_paths]

    if len(twk_items) < 75:
        raise RuntimeError(f"Expected at least 75 TWK items, found {len(twk_items)}")
    expected_tkp = 75 + (57 if tkp_ba_paths else 0)
    if len(tkp_items) != expected_tkp:
        raise RuntimeError(f"Expected {expected_tkp} TKP items, found {len(tkp_items)}")

    return twk_paths, tkp_paths, twk_items, tkp_items


def _is_eyd_v(item: dict[str, Any]) -> bool:
    grounding = item.get("grounding")
    return (
        item.get("domain") == "TWK"
        and isinstance(grounding, dict)
        and isinstance(grounding.get("primary_ref"), str)
        and grounding["primary_ref"].startswith(EYD_PREFIX)
    )


def _select_domain_spot_check(
    items: list[dict[str, Any]],
    flagged_ids: tuple[str, ...],
    target_count: int = 11,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    """Deterministically select challenging items for one domain (~15%)."""
    order_idx = {item["id"]: idx for idx, item in enumerate(items)}
    by_id = {item["id"]: item for item in items}
    pair_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        pid = item.get("pair_id")
        if isinstance(pid, str):
            pair_map[pid].append(item)

    selected_ids: set[str] = set()
    reasons: dict[str, list[str]] = defaultdict(list)

    def add_item(qid: str, reason: str) -> None:
        if qid not in by_id:
            return
        selected_ids.add(qid)
        if reason not in reasons[qid]:
            reasons[qid].append(reason)

    # Tier 1: SKD-10 flagged/revised items + complete their minimal-pair couple
    for qid in flagged_ids:
        if qid in by_id and len(selected_ids) < target_count:
            tag = "SKD-10 Revised/Fact-Checked" if by_id[qid]["domain"] == "TWK" else "SKD-10 Flagged Poin-4 Trap"
            add_item(qid, tag)
            pid = by_id[qid].get("pair_id")
            if isinstance(pid, str):
                for sibling in pair_map[pid]:
                    if sibling["id"] not in selected_ids and len(selected_ids) < target_count:
                        add_item(sibling["id"], f"Minimal-Pair Sibling ({pid})")

    def covered_subskills() -> set[str]:
        return {by_id[qid]["subskill"] for qid in selected_ids}

    all_subskills = list(dict.fromkeys(item["subskill"] for item in items))

    # Tier 2: EYD V / KBBI VI items (prioritizing uncovered subskills, e.g. TWK-BIN)
    eyd_candidates = sorted(
        [it for it in items if _is_eyd_v(it) and it["id"] not in selected_ids],
        key=lambda it: (
            0 if it["subskill"] not in covered_subskills() else 1,
            0 if it.get("difficulty") == "hard" else 1,
            order_idx[it["id"]],
        ),
    )
    if eyd_candidates and len(selected_ids) < target_count:
        # Select up to 2 EYD V items when uncovered slots allow
        slots_left = target_count - len(selected_ids)
        eyd_quota = min(2, slots_left, len(eyd_candidates))
        for it in eyd_candidates[:eyd_quota]:
            add_item(it["id"], "EYD-V/KBBI-VI HOTS")

    # Tier 3: Representative minimal-pair couples for uncovered subskills (preferring hard couples)
    uncovered = [s for s in all_subskills if s not in covered_subskills()]
    candidate_couples: list[tuple[int, int, str, list[dict[str, Any]]]] = []
    for pid, members in pair_map.items():
        if len(members) != 2:
            continue
        if any(m["id"] in selected_ids for m in members):
            continue
        sub = members[0]["subskill"]
        is_uncovered = 0 if sub in uncovered else 1
        hard_count = sum(1 for m in members if m.get("difficulty") == "hard")
        first_pos = min(order_idx[m["id"]] for m in members)
        candidate_couples.append((is_uncovered, -hard_count, first_pos, pid))

    for _, _, _, pid in sorted(candidate_couples):
        if len(selected_ids) + 2 > target_count:
            continue
        sub = pair_map[pid][0]["subskill"]
        # Reserve at least 1 slot per still-uncovered subskill if needed
        remaining_uncovered_other = [
            s for s in all_subskills if s not in covered_subskills() and s != sub
        ]
        if len(selected_ids) + 2 + len(remaining_uncovered_other) > target_count:
            continue
        for member in pair_map[pid]:
            add_item(member["id"], f"Minimal-Pair Couple ({pid})")

    # Tier 4: Ensure every remaining uncovered subskill gets its hardest item
    for sub in all_subskills:
        if len(selected_ids) >= target_count:
            break
        if sub in covered_subskills():
            continue
        sub_candidates = sorted(
            [it for it in items if it["subskill"] == sub and it["id"] not in selected_ids],
            key=lambda it: (0 if it.get("difficulty") == "hard" else 1, order_idx[it["id"]]),
        )
        if sub_candidates:
            add_item(sub_candidates[0]["id"], "Hard Subskill Representative")

    # Tier 5: Fill any remaining slots with hardest unselected items deterministically
    if len(selected_ids) < target_count:
        rest = sorted(
            [it for it in items if it["id"] not in selected_ids],
            key=lambda it: (
                0 if it.get("difficulty") == "hard" else 1,
                0 if it.get("item_type") == "minimal_pair" else 1,
                order_idx[it["id"]],
            ),
        )
        for it in rest:
            if len(selected_ids) >= target_count:
                break
            add_item(it["id"], "Hard Challenge Item")

    ordered = sorted((by_id[qid] for qid in selected_ids), key=lambda it: order_idx[it["id"]])
    return ordered, dict(reasons)


def _select_v2_twk_spot_check(
    dg_items: list[dict[str, Any]],
    target_count: int,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    """Deterministically select ~10% challenging items from dhedi_ghazali_v2 TWK items."""
    order_idx = {item["id"]: idx for idx, item in enumerate(dg_items)}
    by_id = {item["id"]: item for item in dg_items}
    verif_set = set(DHEDI_VERIFICATION_IDS)
    all_subskills = list(dict.fromkeys(item["subskill"] for item in dg_items))

    selected_ids: set[str] = set()
    reasons: dict[str, list[str]] = defaultdict(list)

    def add_item(qid: str, reason: str) -> None:
        if qid not in by_id:
            return
        selected_ids.add(qid)
        if reason not in reasons[qid]:
            reasons[qid].append(reason)

    def covered_subskills() -> set[str]:
        return {by_id[qid]["subskill"] for qid in selected_ids}

    # Tier 1: DG-08 Blind-Solver & Fact-Check flagged/revised items
    for qid in DG08_FLAGGED_TWK:
        if qid in by_id and len(selected_ids) < target_count:
            add_item(qid, "DG-08 Flagged/Revised")
            if qid in verif_set:
                add_item(qid, "Dhedi Catatan Verifikasi")

    # Tier 2: Ensure every subskill has representation before filling remaining slots
    for sub in all_subskills:
        if len(selected_ids) >= target_count:
            break
        if sub in covered_subskills():
            continue
        sub_candidates = sorted(
            [it for it in dg_items if it["subskill"] == sub and it["id"] not in selected_ids],
            key=lambda it: (
                0 if it["id"] in verif_set else 1,
                0 if it.get("difficulty") == "hard" else 1,
                order_idx[it["id"]],
            ),
        )
        if sub_candidates:
            it = sub_candidates[0]
            tag = "Dhedi Catatan Verifikasi" if it["id"] in verif_set else "Hard Subskill Representative"
            add_item(it["id"], tag)

    # Tier 3: Remaining DHEDI_VERIFICATION_IDS prioritized by difficulty (hard first)
    verif_candidates = sorted(
        [by_id[qid] for qid in DHEDI_VERIFICATION_IDS if qid in by_id and qid not in selected_ids],
        key=lambda it: (0 if it.get("difficulty") == "hard" else 1, order_idx[it["id"]]),
    )
    for it in verif_candidates:
        if len(selected_ids) >= target_count:
            break
        add_item(it["id"], "Dhedi Catatan Verifikasi")

    # Tier 4: Fill any remaining slots with hardest unselected items deterministically
    if len(selected_ids) < target_count:
        rest = sorted(
            [it for it in dg_items if it["id"] not in selected_ids],
            key=lambda it: (0 if it.get("difficulty") == "hard" else 1, order_idx[it["id"]]),
        )
        for it in rest:
            if len(selected_ids) >= target_count:
                break
            add_item(it["id"], "Hard Challenge Item")

    ordered = sorted((by_id[qid] for qid in selected_ids), key=lambda it: order_idx[it["id"]])
    return ordered, dict(reasons)


def select_spot_check_items(
    twk_items: list[dict[str, Any]],
    tkp_items: list[dict[str, Any]],
    per_domain: int = 11,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    dg_items = [it for it in twk_items if str(it.get("seed_id") or "").startswith("DG-")]
    if dg_items:
        target_count = max(1, (len(dg_items) + 9) // 10)
        return _select_v2_twk_spot_check(dg_items, target_count=target_count)
    twk_selected, twk_reasons = _select_domain_spot_check(twk_items, SKD10_FLAGGED_TWK, target_count=per_domain)
    tkp_selected, tkp_reasons = _select_domain_spot_check(tkp_items, SKD10_FLAGGED_TKP, target_count=per_domain)
    reasons = {**twk_reasons, **tkp_reasons}
    return twk_selected + tkp_selected, reasons


def render_spot_check_markdown(
    selected_items: list[dict[str, Any]],
    reasons: dict[str, list[str]],
    created_at: str,
    source_pool_count: int | None = None,
    total_bank_count: int | None = None,
) -> str:
    twk_count = sum(1 for it in selected_items if it["domain"] == "TWK")
    tkp_count = sum(1 for it in selected_items if it["domain"] == "TKP")
    is_v2 = tkp_count == 0 or any(str(it.get("seed_id") or "").startswith("DG-") for it in selected_items)
    pool_count = source_pool_count or len(selected_items)
    pct = round((len(selected_items) / pool_count) * 100.0, 1) if pool_count else 0.0
    pct_str = f"{pct:.1f}".replace(".", ",")

    if is_v2:
        title = "# Spot-Check Pack 10% (`DG-09` — Release `v2.0`)"
        total_note = f"; total bank `v2.0`: `{total_bank_count}` soal" if total_bank_count else ""
        sample_summary = (
            f"- **Jumlah Sampel:** `{len(selected_items)}` soal (`{twk_count}` TWK `dhedi_ghazali_v2` = "
            f"~{pct_str}% dari `{pool_count}` soal baru{total_note})"
        )
        criteria_line = (
            "- **Kriteria Seleksi Deterministik:** Prioritas item temuan/revisi `DG-08`, "
            "item `Catatan Verifikasi` corpus `dhedi_ghazali_v2`, tingkat kesulitan `hard`, "
            "serta cakupan penuh seluruh 5 subskill TWK."
        )
    else:
        title = "# Spot-Check Pack (`SKD-11` — Release `v1.0`)"
        sample_summary = (
            f"- **Jumlah Sampel:** `{len(selected_items)}` soal (`{twk_count}` TWK + `{tkp_count}` TKP = "
            f"~{pct_str}% dari `{pool_count}` soal)"
        )
        criteria_line = (
            "- **Kriteria Seleksi Deterministik:** Prioritas item temuan/revisi `SKD-10`, soal EYD V / KBBI VI, "
            "pasangan *minimal-pair* representatif lintas subskill, serta cakupan penuh seluruh 5 pilar TWK dan 6 aspek TKP."
        )

    lines: list[str] = [
        title,
        "",
        f"- **Dibuat pada:** `{created_at}`",
        sample_summary,
        "- **Status Review:** `pending_user_review`",
        criteria_line,
        "",
        "---",
        "",
        "## Ringkasan Daftar Sampel",
        "",
        "| # | ID | Domain | Subskill | Tipe | Pair ID | Kesulitan | Alasan Terpilih |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- |",
    ]

    for idx, item in enumerate(selected_items, start=1):
        pid = item["pair_id"] or "—"
        reason_str = "; ".join(reasons.get(item["id"], ["Spot-Check Sample"]))
        lines.append(
            f"| {idx} | `{item['id']}` | {item['domain']} | `{item['subskill']}` | "
            f"`{item['item_type']}` | `{pid}` | `{item['difficulty']}` | {reason_str} |"
        )

    lines.extend(["", "---", ""])

    sections: list[tuple[str, str]] = []
    if twk_count > 0:
        sections.append(("TWK", f"Bagian I — Sampel TWK ({twk_count} Soal)"))
    if tkp_count > 0:
        sections.append(("TKP", f"Bagian II — Sampel TKP ({tkp_count} Soal)"))

    for domain_label, section_title in sections:
        lines.append(f"## {section_title}")
        lines.append("")
        dom_items = [it for it in selected_items if it["domain"] == domain_label]
        for item in dom_items:
            qid = item["id"]
            reason_str = "; ".join(reasons.get(qid, ["Spot-Check Sample"]))
            lines.append(f"### `{qid}` — {item['topic_tag']}")
            lines.append("")
            lines.append(
                f"- **Subskill:** `{item['subskill']}` · **Tipe:** `{item['item_type']}` · "
                f"**Kesulitan:** `{item['difficulty']}` · **Seleksi:** {reason_str}"
            )
            if item["pair_id"]:
                lines.append(f"- **Minimal-Pair:** `{item['pair_id']}` — Variabel: *{item['pair_variable']}*")
            lines.append(
                f"- **Sumbu / Node:** `{item['discriminator_axis']}` (`{item['decision_tree_node']}`) · "
                f"**Referensi:** `{item['grounding']['primary_ref']}`"
            )
            lines.append("")
            lines.append(f"**Soal:** {item['stem']}")
            lines.append("")
            lines.append("**Opsi Jawaban:**")
            for k in OPTION_KEYS:
                lines.append(f"- **{k}.** {item['options'][k]}")
            lines.append("")

            if domain_label == "TWK":
                ck = item["scoring"]["correct_key"]
                lines.append(f"- **Kunci Jawaban:** **{ck}**")
            else:
                scores = item["scoring"]["scores"]
                score_tags = item["scoring"]["score_tags"]
                ordered_keys = sorted(OPTION_KEYS, key=lambda k: -scores[k])
                gradasi = " | ".join(f"**Poin {scores[k]}: {k}** (`{score_tags[k]}`)" for k in ordered_keys)
                lines.append(f"- **Kunci & Gradasi Skor (5-4-3-2-1):** {gradasi}")

            lines.append(f"- **Alasan Kunci (`key_reason`):** {item['rationale']['key_reason']}")
            if domain_label == "TKP":
                lines.append(f"- **Pembeda Poin 5 vs Poin 4 (`point_5_vs_4_diff`):** {item['rationale']['point_5_vs_4_diff']}")
            lines.append("")
            lines.append("---")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


TKP_V21_SPECIAL_IDS: tuple[tuple[str, str], ...] = (
    ("TKP-SB-104", "Perbaikan Inkonsistensi Istilah (TB-03/06)"),
    ("TKP-SB-103", "Verifikasi Frame Permutasi (TB-03/06)"),
    ("TKP-PP-103", "Employer Branding (TB-03/06)"),
)

TKP_V21_CALIBRATED_PRIORITY: tuple[str, ...] = (
    "TKP-TIK-105",
    "TKP-TIK-108",
    "TKP-TIK-107",
    "TKP-TIK-110",
    "TKP-TIK-102",
    "TKP-TIK-103",
    "TKP-TIK-104",
    "TKP-TIK-106",
    "TKP-PRO-113",
    "TKP-PRO-110",
    "TKP-PRO-111",
    "TKP-PRO-112",
)


def _select_tkp_v21_spot_check(
    tkp_ba_items: list[dict[str, Any]],
    target_count: int = 15,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    """Deterministically select 12-15 challenging new TKP berASN v2.1 items."""
    order_idx = {item["id"]: idx for idx, item in enumerate(tkp_ba_items)}
    by_id = {item["id"]: item for item in tkp_ba_items}
    selected_ids: set[str] = set()
    reasons: dict[str, list[str]] = defaultdict(list)

    def add_item(qid: str, reason: str) -> None:
        if qid not in by_id or len(selected_ids) >= target_count:
            return
        selected_ids.add(qid)
        if reason not in reasons[qid]:
            reasons[qid].append(reason)

    for qid, reason in TKP_V21_SPECIAL_IDS:
        add_item(qid, reason)

    for qid in TKP_V21_CALIBRATED_PRIORITY:
        if by_id.get(qid, {}).get("rule_confidence") == "HEURISTIK_PEMATERI":
            add_item(qid, "Kalibrasi Parsial Audio (HEURISTIK_PEMATERI)")

    if len(selected_ids) < target_count:
        rest = sorted(
            [
                it
                for it in tkp_ba_items
                if it["id"] not in selected_ids
                and it.get("rule_confidence") == "HEURISTIK_PEMATERI"
            ],
            key=lambda it: order_idx[it["id"]],
        )
        for it in rest:
            add_item(it["id"], "Kalibrasi Parsial Audio (HEURISTIK_PEMATERI)")

    if len(selected_ids) < target_count:
        rest = sorted(
            (it for it in tkp_ba_items if it["id"] not in selected_ids),
            key=lambda it: order_idx[it["id"]],
        )
        for it in rest:
            add_item(it["id"], "Hard Challenge Item")

    ordered = sorted((by_id[qid] for qid in selected_ids), key=lambda it: order_idx[it["id"]])
    return ordered, dict(reasons)


def render_tkp_v21_spot_check_markdown(
    selected_items: list[dict[str, Any]],
    reasons: dict[str, list[str]],
    created_at: str,
    source_pool_count: int = 57,
    total_bank_count: int = 616,
) -> str:
    pct = round((len(selected_items) / source_pool_count) * 100.0, 1) if source_pool_count else 0.0
    pct_str = f"{pct:.1f}".replace(".", ",")
    calibrated_count = sum(1 for it in selected_items if it.get("rule_confidence") == "HEURISTIK_PEMATERI")
    lines: list[str] = [
        "# Spot-Check Pack TKP `berASN` (`TB-07` — Release `v2.1`)",
        "",
        f"- **Dibuat pada:** `{created_at}`",
        (
            f"- **Jumlah Sampel:** `{len(selected_items)}` soal TKP `berASN` = "
            f"~{pct_str}% dari `{source_pool_count}` soal baru; total bank `v2.1`: `{total_bank_count}` soal"
        ),
        f"- **Komposisi:** `{calibrated_count}` soal kalibrasi `Parsial Audio` (`HEURISTIK_PEMATERI`) + "
        f"`{len(selected_items) - calibrated_count}` soal gradasi penuh temuan khusus",
        "- **Status Review:** `pending_user_review`",
        (
            "- **Kriteria Seleksi Deterministik:** Prioritas 17 soal kalibrasi `Parsial Audio` "
            "(`TB-05`), `TKP-SB-104` (perbaikan istilah `pemotong rumput`), `TKP-SB-103` (verifikasi frame), "
            "dan `TKP-PP-103` (*Employer Branding*)."
        ),
        "",
        "---",
        "",
        "## Ringkasan Daftar Sampel",
        "",
        "| # | ID | Domain | Subskill | Tipe | Pair ID | Kesulitan | Rule Confidence | Alasan Terpilih |",
        "| :---: | :--- | :---: | :--- | :--- | :--- | :---: | :--- | :--- |",
    ]

    for idx, item in enumerate(selected_items, start=1):
        pid = item["pair_id"] or "—"
        reason_str = "; ".join(reasons.get(item["id"], ["Spot-Check Sample"]))
        lines.append(
            f"| {idx} | `{item['id']}` | {item['domain']} | `{item['subskill']}` | "
            f"`{item['item_type']}` | `{pid}` | `{item['difficulty']}` | "
            f"`{item.get('rule_confidence', 'HARD_RULE')}` | {reason_str} |"
        )

    lines.extend(["", "---", "", f"## Bagian I — Sampel TKP `berASN` ({len(selected_items)} Soal)", ""])

    for item in selected_items:
        qid = item["id"]
        reason_str = "; ".join(reasons.get(qid, ["Spot-Check Sample"]))
        lines.append(f"### `{qid}` — {item['topic_tag']}")
        lines.append("")
        lines.append(
            f"- **Subskill:** `{item['subskill']}` · **Tipe:** `{item['item_type']}` · "
            f"**Kesulitan:** `{item['difficulty']}` · **Rule Confidence:** `{item.get('rule_confidence', 'HARD_RULE')}` · "
            f"**Seleksi:** {reason_str}"
        )
        if item["pair_id"]:
            lines.append(f"- **Minimal-Pair:** `{item['pair_id']}` — Variabel: *{item['pair_variable']}*")
        lines.append(
            f"- **Sumbu / Node:** `{item['discriminator_axis']}` (`{item['decision_tree_node']}`) · "
            f"**Referensi:** `{item['grounding']['primary_ref']}`"
        )
        citations = ", ".join(f"`{c}`" for c in item["grounding"].get("citations", []))
        if citations:
            lines.append(f"- **Sitasi:** {citations}")
        lines.append("")
        lines.append(f"**Soal:** {item['stem']}")
        lines.append("")
        lines.append("**Opsi Jawaban:**")
        for k in OPTION_KEYS:
            lines.append(f"- **{k}.** {item['options'][k]}")
        lines.append("")

        scores = item["scoring"]["scores"]
        score_tags = item["scoring"]["score_tags"]
        ordered_keys = sorted(OPTION_KEYS, key=lambda k: -scores[k])
        gradasi = " | ".join(f"**Poin {scores[k]}: {k}** (`{score_tags[k]}`)" for k in ordered_keys)
        lines.append(f"- **Kunci & Gradasi Skor (5-4-3-2-1):** {gradasi}")
        lines.append(f"- **Alasan Kunci (`key_reason`):** {item['rationale']['key_reason']}")
        lines.append(f"- **Pembeda Poin 5 vs Poin 4 (`point_5_vs_4_diff`):** {item['rationale']['point_5_vs_4_diff']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_manifest(
    twk_items: list[dict[str, Any]],
    tkp_items: list[dict[str, Any]],
    twk_v1_path: Path,
    tkp_v1_path: Path,
    release_validation: Any,
    batch_validation: Any,
    spot_check_ids: list[str],
    created_at: str,
    spot_check_sample_path: str = "data/spot_check_sample_tkp_v21.md",
) -> dict[str, Any]:
    all_items = twk_items + tkp_items
    subskill_counts = dict(Counter(it["subskill"] for it in all_items))

    twk_metrics = release_validation.domain_metrics["TWK"]
    tkp_metrics = release_validation.domain_metrics["TKP"]
    eyd_ids = [it["id"] for it in twk_items if _is_eyd_v(it)]
    berasn_v1_count = sum(1 for it in twk_items if not str(it.get("seed_id") or "").startswith("DG-"))
    dhedi_v2_count = sum(1 for it in twk_items if str(it.get("seed_id") or "").startswith("DG-"))
    fandiap_v1_count = sum(1 for it in tkp_items if not str(it.get("seed_id") or "").startswith("BA-"))
    berasn_tkp_v21_count = sum(1 for it in tkp_items if str(it.get("seed_id") or "").startswith("BA-"))

    total_longest = twk_metrics["longest_correct_count"] + tkp_metrics["longest_correct_count"]

    return {
        "version": "2.1",
        "created_at": created_at,
        "sha256": {
            twk_v1_path.name: _sha256_file(twk_v1_path),
            tkp_v1_path.name: _sha256_file(tkp_v1_path),
        },
        "total_items": len(all_items),
        "domain_counts": {
            "TWK": len(twk_items),
            "TKP": len(tkp_items),
        },
        "source_counts": {
            "berasn_v1": berasn_v1_count,
            "dhedi_ghazali_v2": dhedi_v2_count,
            "fandiap_v1": fandiap_v1_count,
            "berasn_tkp_v21": berasn_tkp_v21_count,
        },
        "subskill_counts": subskill_counts,
        "key_distribution": {
            "TWK": {
                "counts": twk_metrics["key_counts"],
                "percentages": twk_metrics["key_percentages"],
            },
            "TKP": {
                "counts": tkp_metrics["key_counts"],
                "percentages": tkp_metrics["key_percentages"],
            },
        },
        "length_bias": {
            "TWK": {
                "longest_correct_count": twk_metrics["longest_correct_count"],
                "longest_correct_pct": twk_metrics["longest_correct_pct"],
            },
            "TKP": {
                "longest_correct_count": tkp_metrics["longest_correct_count"],
                "longest_correct_pct": tkp_metrics["longest_correct_pct"],
            },
            "overall": {
                "longest_correct_count": total_longest,
                "longest_correct_pct": round(total_longest / len(all_items) * 100.0, 2),
            },
        },
        "minimal_pair_count": twk_metrics["minimal_pair_pairs"] + tkp_metrics["minimal_pair_pairs"],
        "minimal_pair_items": twk_metrics["minimal_pair_items"] + tkp_metrics["minimal_pair_items"],
        "minimal_pair_by_domain": {
            "TWK": {
                "pairs": twk_metrics["minimal_pair_pairs"],
                "items": twk_metrics["minimal_pair_items"],
            },
            "TKP": {
                "pairs": tkp_metrics["minimal_pair_pairs"],
                "items": tkp_metrics["minimal_pair_items"],
            },
        },
        "eyd_v_count": len(eyd_ids),
        "eyd_v_ids": eyd_ids,
        "spot_check_sample_path": spot_check_sample_path,
        "spot_check_count": len(spot_check_ids),
        "spot_check_ids": spot_check_ids,
        "spot_check_status": "pending_user_review",
        "qa_report_path": "data/qa_blind_solver_tkp_berasn_report.md",
        "validation": {
            "batch_errors": len(batch_validation.errors),
            "batch_warnings": len(batch_validation.warnings),
            "release_errors": len(release_validation.errors),
            "release_warnings": len(release_validation.warnings),
        },
    }


def build_release(
    bank_dir: Path,
    spot_check_out: Path,
    repo_root: Path = REPO_ROOT,
    created_at: str | None = None,
) -> dict[str, Any]:
    timestamp = created_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    twk_paths, tkp_paths, twk_items, tkp_items = _load_batch_files(bank_dir)

    batch_validation = validate_banks([*twk_paths, *tkp_paths], repo_root=repo_root)
    if batch_validation.errors:
        raise RuntimeError(
            "Batch validation failed:\n" + format_text_report(batch_validation, include_metrics=True)
        )

    dg_count = sum(1 for it in twk_items if str(it.get("seed_id") or "").startswith("DG-"))
    tkp_ba_items = [it for it in tkp_items if str(it.get("seed_id") or "").startswith("BA-")]
    if tkp_ba_items:
        selected_items, reasons = _select_tkp_v21_spot_check(tkp_ba_items, target_count=15)
        spot_md = render_tkp_v21_spot_check_markdown(
            selected_items,
            reasons,
            timestamp,
            source_pool_count=len(tkp_ba_items),
            total_bank_count=len(twk_items) + len(tkp_items),
        )
    else:
        selected_items, reasons = select_spot_check_items(twk_items, tkp_items, per_domain=11)
        spot_md = render_spot_check_markdown(
            selected_items,
            reasons,
            timestamp,
            source_pool_count=dg_count if dg_count else (len(twk_items) + len(tkp_items)),
            total_bank_count=len(twk_items) + len(tkp_items),
        )
    spot_check_out.parent.mkdir(parents=True, exist_ok=True)
    spot_check_out.write_text(spot_md, encoding="utf-8")

    twk_v1_path = bank_dir / "bank_twk_v1.json"
    tkp_v1_path = bank_dir / "bank_tkp_v1.json"
    manifest_path = bank_dir / "manifest_v1.json"

    _write_json(twk_v1_path, twk_items)
    _write_json(tkp_v1_path, tkp_items)

    release_validation = validate_banks([twk_v1_path, tkp_v1_path], repo_root=repo_root)
    if release_validation.errors:
        raise RuntimeError(
            "Compiled release validation failed:\n"
            + format_text_report(release_validation, include_metrics=True)
        )

    # Verify every non-eyd item has non-empty best key
    for item in twk_items + tkp_items:
        if get_best_key(item) not in OPTION_KEYS:
            raise RuntimeError(f"Missing valid best key for {item.get('id')}")

    try:
        spot_rel_path = spot_check_out.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        spot_rel_path = "data/spot_check_sample_tkp_v21.md"

    manifest = build_manifest(
        twk_items=twk_items,
        tkp_items=tkp_items,
        twk_v1_path=twk_v1_path,
        tkp_v1_path=tkp_v1_path,
        release_validation=release_validation,
        batch_validation=batch_validation,
        spot_check_ids=[it["id"] for it in selected_items],
        created_at=timestamp,
        spot_check_sample_path=spot_rel_path,
    )
    _write_json(manifest_path, manifest)
    return manifest


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build frozen v2.1 TWK & TKP release banks and spot-check pack.")
    parser.add_argument(
        "--bank-dir",
        type=Path,
        default=REPO_ROOT / "bank_soal",
        help="Directory containing batch JSON files and target release files.",
    )
    parser.add_argument(
        "--spot-check-out",
        type=Path,
        default=REPO_ROOT / "data" / "spot_check_sample_tkp_v21.md",
        help="Output Markdown path for the spot-check sample.",
    )
    parser.add_argument(
        "--created-at",
        type=str,
        default=None,
        help="Optional ISO-8601 UTC timestamp override for deterministic builds.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        manifest = build_release(
            bank_dir=args.bank_dir,
            spot_check_out=args.spot_check_out,
            repo_root=REPO_ROOT,
            created_at=args.created_at,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
