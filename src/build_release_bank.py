#!/usr/bin/env python3
"""Release builder for botSKD MVP v1.0.

Uses Python 3.12 standard library only.
1. Reads modular batch banks (bank_soal/twk_01..05 and tkp_01..06).
2. Runs strict validation via validate_bank.py and aborts on any error.
3. Deterministically selects 22 challenging items (~15%: 11 TWK + 11 TKP) for
   human spot-check and writes data/spot_check_sample.md.
4. Compiles and freezes bank_soal/bank_twk_v1.json (75 items),
   bank_soal/bank_tkp_v1.json (75 items), and bank_soal/manifest_v1.json,
   re-validating the compiled release bundles before completion.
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


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _load_batch_files(bank_dir: Path) -> tuple[list[Path], list[Path], list[dict[str, Any]], list[dict[str, Any]]]:
    twk_paths = sorted(bank_dir.glob("twk_0[1-5]_*.json"))
    tkp_paths = sorted(bank_dir.glob("tkp_0[1-6]_*.json"))

    if len(twk_paths) != 5:
        raise RuntimeError(f"Expected 5 TWK batch files (twk_01..05), found {len(twk_paths)} in {bank_dir}")
    if len(tkp_paths) != 6:
        raise RuntimeError(f"Expected 6 TKP batch files (tkp_01..06), found {len(tkp_paths)} in {bank_dir}")

    twk_items: list[dict[str, Any]] = []
    for p in twk_paths:
        twk_items.extend(json.loads(p.read_text(encoding="utf-8")))

    tkp_items: list[dict[str, Any]] = []
    for p in tkp_paths:
        tkp_items.extend(json.loads(p.read_text(encoding="utf-8")))

    if len(twk_items) != 75:
        raise RuntimeError(f"Expected 75 TWK items, found {len(twk_items)}")
    if len(tkp_items) != 75:
        raise RuntimeError(f"Expected 75 TKP items, found {len(tkp_items)}")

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


def select_spot_check_items(
    twk_items: list[dict[str, Any]],
    tkp_items: list[dict[str, Any]],
    per_domain: int = 11,
) -> tuple[list[dict[str, Any]], dict[str, list[str]]]:
    twk_selected, twk_reasons = _select_domain_spot_check(twk_items, SKD10_FLAGGED_TWK, target_count=per_domain)
    tkp_selected, tkp_reasons = _select_domain_spot_check(tkp_items, SKD10_FLAGGED_TKP, target_count=per_domain)
    reasons = {**twk_reasons, **tkp_reasons}
    return twk_selected + tkp_selected, reasons


def render_spot_check_markdown(
    selected_items: list[dict[str, Any]],
    reasons: dict[str, list[str]],
    created_at: str,
) -> str:
    twk_count = sum(1 for it in selected_items if it["domain"] == "TWK")
    tkp_count = sum(1 for it in selected_items if it["domain"] == "TKP")
    lines: list[str] = [
        "# Spot-Check Pack 15% (`SKD-11` — Release `v1.0`)",
        "",
        f"- **Dibuat pada:** `{created_at}`",
        f"- **Jumlah Sampel:** `{len(selected_items)}` soal (`{twk_count}` TWK + `{tkp_count}` TKP = ~14,7% dari 150 soal)",
        "- **Status Review:** `pending_user_review`",
        "- **Kriteria Seleksi Deterministik:** Prioritas item temuan/revisi `SKD-10`, soal EYD V / KBBI VI, pasangan *minimal-pair* representatif lintas subskill, serta cakupan penuh seluruh 5 pilar TWK dan 6 aspek TKP.",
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

    for domain_label, section_title in (("TWK", "Bagian I — Sampel TWK (11 Soal)"), ("TKP", "Bagian II — Sampel TKP (11 Soal)")):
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


def build_manifest(
    twk_items: list[dict[str, Any]],
    tkp_items: list[dict[str, Any]],
    twk_v1_path: Path,
    tkp_v1_path: Path,
    release_validation: Any,
    batch_validation: Any,
    spot_check_ids: list[str],
    created_at: str,
) -> dict[str, Any]:
    all_items = twk_items + tkp_items
    subskill_counts = dict(Counter(it["subskill"] for it in all_items))

    twk_metrics = release_validation.domain_metrics["TWK"]
    tkp_metrics = release_validation.domain_metrics["TKP"]
    eyd_ids = [it["id"] for it in twk_items if _is_eyd_v(it)]

    total_longest = twk_metrics["longest_correct_count"] + tkp_metrics["longest_correct_count"]

    return {
        "version": "1.0",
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
        "spot_check_sample_path": "data/spot_check_sample.md",
        "spot_check_count": len(spot_check_ids),
        "spot_check_ids": spot_check_ids,
        "spot_check_status": "pending_user_review",
        "qa_report_path": "data/qa_blind_solver_report.md",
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

    selected_items, reasons = select_spot_check_items(twk_items, tkp_items, per_domain=11)
    spot_md = render_spot_check_markdown(selected_items, reasons, timestamp)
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

    manifest = build_manifest(
        twk_items=twk_items,
        tkp_items=tkp_items,
        twk_v1_path=twk_v1_path,
        tkp_v1_path=tkp_v1_path,
        release_validation=release_validation,
        batch_validation=batch_validation,
        spot_check_ids=[it["id"] for it in selected_items],
        created_at=timestamp,
    )
    _write_json(manifest_path, manifest)
    return manifest


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build frozen v1.0 TWK & TKP release banks and spot-check pack.")
    parser.add_argument(
        "--bank-dir",
        type=Path,
        default=REPO_ROOT / "bank_soal",
        help="Directory containing batch JSON files and target v1 release files.",
    )
    parser.add_argument(
        "--spot-check-out",
        type=Path,
        default=REPO_ROOT / "data" / "spot_check_sample.md",
        help="Output Markdown path for the 15%% spot-check sample.",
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
