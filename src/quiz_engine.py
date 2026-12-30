#!/usr/bin/env python3
"""Deterministic SKD (TWK & TKP) Quiz Engine for botSKD v2.1.

Python 3.12 standard library only — runs standalone both from ~/dev/botSKD/src/
and when deployed to ~/.gemini/config/skills/skd-twk-tkp-drill/scripts/.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import random
import re
import sqlite3
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_STATE_PATH = Path.home() / ".local" / "state" / "skd-twk-tkp-drill" / "state.sqlite"

SRS_INTERVALS_DAYS: tuple[int, ...] = (1, 3, 7, 16, 35)
TWK_SUBSKILLS: tuple[str, ...] = ("TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-BIN", "TWK-PIL")
TKP_SUBSKILLS: tuple[str, ...] = ("TKP-PP", "TKP-JK", "TKP-SB", "TKP-TIK", "TKP-PRO", "TKP-AR")
ALL_SUBSKILLS: set[str] = set(TWK_SUBSKILLS) | set(TKP_SUBSKILLS)
OPTION_KEYS: tuple[str, ...] = ("A", "B", "C", "D", "E")

TWK_PASSING_GRADE = 65
TWK_MAX_SCORE = 150
TKP_PASSING_GRADE = 166
TKP_MAX_SCORE = 225
CAT_TRIAGE_SEC = 45

CORPUS_FOLDERS: dict[str, tuple[str, ...]] = {
    "twk": ("twk_skd_cpns_berasn", "bank_soal_twk_dhedi_ghazali"),
    "tkp": ("tkp_skd_cpns_fandiap", "bank_soal_dan_materi_tkp_berasn"),
}

FORBIDDEN_NEXT_KEYS: frozenset[str] = frozenset(
    {
        "correct_key",
        "scores",
        "score_tags",
        "scoring",
        "rationale",
        "explanation_mode",
        "pair_comparison",
        "pair_variable",
        "grounding",
        "discriminator_axis",
        "decision_tree_node",
        "trap_tags",
        "key_reason",
        "option_analysis",
        "mnemonic",
        "point_5_vs_4_diff",
    }
)


class EngineError(Exception):
    """Domain or CLI usage error emitted cleanly as JSON to stderr."""


def _parse_now(now_str: str | None) -> datetime:
    raw = now_str if now_str is not None else os.environ.get("SKD_NOW")
    if raw:
        try:
            dt = datetime.fromisoformat(raw.strip())
        except ValueError as exc:
            raise EngineError(f"Invalid --now/SKD_NOW ISO8601 timestamp: {raw!r}") from exc
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    return datetime.now(timezone.utc)


def _parse_iso(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _resolve_state_path(state_arg: str | None) -> Path:
    raw = state_arg if state_arg is not None else os.environ.get("SKD_STATE_PATH")
    if raw:
        return Path(raw).expanduser()
    return DEFAULT_STATE_PATH


def _resolve_data_dir(data_arg: str | None) -> Path:
    raw = data_arg if data_arg is not None else os.environ.get("SKD_DATA_DIR")
    if raw:
        p = Path(raw).expanduser()
        if not p.is_dir():
            raise EngineError(f"Data directory does not exist: {p}")
        return p

    candidates = [
        SCRIPT_DIR / "data",
        SCRIPT_DIR.parent / "bank_soal",
        SCRIPT_DIR.parent / "data",
    ]
    for cand in candidates:
        if (cand / "bank_twk_v1.json").is_file():
            return cand
    for cand in candidates:
        if cand.is_dir():
            return cand
    raise EngineError(
        "Could not locate question bank directory (expected bank_twk_v1.json in "
        f"{candidates[0]}, {candidates[1]}, or {candidates[2]})."
    )


def _resolve_corpus_base(corpus_arg: str | None) -> Path | None:
    raw = corpus_arg if corpus_arg is not None else os.environ.get("SKD_CORPUS_DIR")
    if raw:
        return Path(raw).expanduser()
    return None


def _resolve_overrides(overrides_arg: str | None) -> dict[str, Any]:
    env_val = os.environ.get("SKD_OVERRIDES_PATH")
    explicit = overrides_arg is not None or bool(env_val)
    if overrides_arg is not None:
        path = Path(overrides_arg).expanduser()
    elif env_val:
        path = Path(env_val).expanduser()
    else:
        path = SCRIPT_DIR.parent / "references" / "question_overrides.json"

    if not path.is_file():
        if explicit:
            raise EngineError(f"Overrides file not found: {path}")
        return {}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EngineError(f"Failed to parse overrides file {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise EngineError(f"Overrides file must contain a JSON object: {path}")
    return data


def _deep_shallow_merge_dict(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    """Shallow-update dict keys, preserving nested sub-dicts (e.g. option_analysis, scores)."""
    merged = dict(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            sub = dict(merged[k])
            sub.update(v)
            merged[k] = sub
        else:
            merged[k] = v
    return merged


def _apply_override(item: dict[str, Any], ov: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    if not isinstance(ov, dict):
        return dict(item), False
    skipped = bool(ov.get("skip", False))
    merged = dict(item)
    nested_keys = {"options", "scoring", "rationale", "grounding"}
    for key, val in ov.items():
        if key in ("skip", "reason"):
            continue
        if key in nested_keys and isinstance(val, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_shallow_merge_dict(merged[key], val)
        else:
            merged[key] = val
    return merged, skipped


def _load_bank(
    data_dir: Path, overrides: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], set[str]]:
    twk_path = data_dir / "bank_twk_v1.json"
    tkp_path = data_dir / "bank_tkp_v1.json"
    if not twk_path.is_file():
        raise EngineError(f"Missing TWK release bank: {twk_path}")
    if not tkp_path.is_file():
        raise EngineError(f"Missing TKP release bank: {tkp_path}")

    raw_items: list[dict[str, Any]] = []
    for path in (twk_path, tkp_path):
        try:
            chunk = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise EngineError(f"Failed to read bank {path}: {exc}") from exc
        if not isinstance(chunk, list):
            raise EngineError(f"Question bank must be a JSON list: {path}")
        raw_items.extend(chunk)

    active_items: list[dict[str, Any]] = []
    all_by_id: dict[str, dict[str, Any]] = {}
    skipped_ids: set[str] = set()

    for raw in raw_items:
        qid = raw["id"]
        ov = overrides.get(qid, {})
        merged, skipped = _apply_override(raw, ov)
        all_by_id[qid] = merged
        if skipped:
            skipped_ids.add(qid)
        else:
            active_items.append(merged)

    return active_items, all_by_id, skipped_ids


def _connect_db(state_path: Path) -> sqlite3.Connection:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(state_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS card_state (
            question_id TEXT PRIMARY KEY,
            domain TEXT NOT NULL,
            subskill TEXT NOT NULL,
            reps INTEGER NOT NULL DEFAULT 0,
            lapses INTEGER NOT NULL DEFAULT 0,
            near_miss_count INTEGER NOT NULL DEFAULT 0,
            interval_days INTEGER NOT NULL DEFAULT 0,
            due_at TEXT NOT NULL,
            last_chosen TEXT,
            last_score INTEGER,
            last_answered_at TEXT
        );
        CREATE TABLE IF NOT EXISTS attempt_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            domain TEXT NOT NULL,
            subskill TEXT NOT NULL,
            mode TEXT NOT NULL,
            chosen TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            score INTEGER NOT NULL,
            used_probe INTEGER NOT NULL DEFAULT 0,
            was_review INTEGER NOT NULL DEFAULT 0,
            latency_sec REAL,
            answered_at TEXT NOT NULL
        );
        """
    )
    conn.commit()
    return conn


def _get_meta(conn: sqlite3.Connection, key: str, default: Any = None) -> Any:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    if row is None:
        return default
    return json.loads(row["value"])


def _set_meta(conn: sqlite3.Connection, key: str, value: Any) -> None:
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, json.dumps(value, ensure_ascii=False)),
    )
    conn.commit()


def _next_session_id(conn: sqlite3.Connection) -> str:
    counter = int(_get_meta(conn, "session_counter", 0)) + 1
    _set_meta(conn, "session_counter", counter)
    return f"S{counter:04d}"


def _best_key(item: dict[str, Any]) -> str:
    if item["domain"] == "TWK":
        return str(item["scoring"]["correct_key"])
    scores = item["scoring"]["scores"]
    return next(k for k in OPTION_KEYS if scores[k] == 5)


def _format_options_list(item: dict[str, Any]) -> list[str]:
    opts = item["options"]
    return [f"{k}. {opts[k]}" for k in OPTION_KEYS]


def _resolve_source_file(
    rel_path: str, corpus_dir: Path | None, data_dir: Path
) -> Path | None:
    rel = Path(rel_path)
    if rel.is_absolute():
        return rel if rel.is_file() else None

    probes: list[Path] = []
    if corpus_dir is not None:
        probes.append(corpus_dir / rel)
    probes.append(data_dir / rel)
    probes.append(SCRIPT_DIR.parent / rel)
    probes.append(SCRIPT_DIR / rel)

    for cand in probes:
        if cand.is_file():
            return cand
    return None


def _discover_corpus_files(
    domain_filter: str | None, corpus_dir: Path | None, data_dir: Path
) -> list[tuple[str, Path]]:
    keys = [domain_filter.lower()] if domain_filter else ["twk", "tkp"]
    discovered: list[tuple[str, Path]] = []
    seen_rel: set[str] = set()

    base_probes: list[Path] = []
    if corpus_dir is not None:
        base_probes.append(corpus_dir)
    base_probes.append(data_dir)
    base_probes.append(SCRIPT_DIR.parent)

    for dk in keys:
        for folder_name in CORPUS_FOLDERS[dk]:
            for base in base_probes:
                folder = base / folder_name
                if folder.is_dir():
                    for md_path in sorted(folder.rglob("*.md")):
                        rel = f"{folder_name}/{md_path.relative_to(folder).as_posix()}"
                        if rel not in seen_rel:
                            seen_rel.add(rel)
                            discovered.append((rel, md_path))
                    break
    return discovered


def _compute_cat_projection(
    twk_count: int, twk_correct: int, tkp_count: int, tkp_score_sum: int
) -> dict[str, Any]:
    twk_proj: float | None = None
    twk_acc: float | None = None
    twk_passed: bool | None = None
    if twk_count > 0:
        twk_acc = round((twk_correct / twk_count) * 100.0, 1)
        twk_proj = round((twk_correct / twk_count) * TWK_MAX_SCORE, 1)
        twk_passed = twk_proj >= TWK_PASSING_GRADE

    tkp_proj: float | None = None
    tkp_avg: float | None = None
    tkp_passed: bool | None = None
    if tkp_count > 0:
        tkp_avg = round(tkp_score_sum / tkp_count, 2)
        tkp_proj = round((tkp_score_sum / (tkp_count * 5)) * TKP_MAX_SCORE, 1)
        tkp_passed = tkp_proj >= TKP_PASSING_GRADE

    return {
        "twk": {
            "count": twk_count,
            "correct": twk_correct,
            "accuracy_pct": twk_acc,
            "projected_score": twk_proj,
            "max_score": TWK_MAX_SCORE,
            "passing_grade": TWK_PASSING_GRADE,
            "passed": twk_passed,
        },
        "tkp": {
            "count": tkp_count,
            "score_sum": tkp_score_sum,
            "avg_score": tkp_avg,
            "projected_score": tkp_proj,
            "max_score": TKP_MAX_SCORE,
            "passing_grade": TKP_PASSING_GRADE,
            "passed": tkp_passed,
        },
    }


def _build_session_summary(
    conn: sqlite3.Connection, session: dict[str, Any], skipped_ids: set[str]
) -> dict[str, Any]:
    sid = session["session_id"]
    rows = conn.execute(
        "SELECT question_id, domain, subskill, is_correct, score, used_probe, latency_sec "
        "FROM attempt_log WHERE session_id = ? ORDER BY id ASC",
        (sid,),
    ).fetchall()

    twk_count = 0
    twk_correct = 0
    tkp_count = 0
    tkp_score_sum = 0
    over_triage_count = 0
    latencies: list[float] = []

    for r in rows:
        if r["question_id"] in skipped_ids:
            continue
        if r["domain"] == "TWK":
            twk_count += 1
            twk_correct += int(r["is_correct"])
        else:
            tkp_count += 1
            tkp_score_sum += int(r["score"])
        if r["latency_sec"] is not None:
            lat = float(r["latency_sec"])
            latencies.append(lat)
            if session.get("mode") == "cat-timed" and lat > CAT_TRIAGE_SEC:
                over_triage_count += 1

    cat_proj = _compute_cat_projection(twk_count, twk_correct, tkp_count, tkp_score_sum)
    return {
        "session_id": sid,
        "mode": session["mode"],
        "domain": session["domain"],
        "answered": len(session["answered_ids"]),
        "target": session["target"],
        "over_triage_count": over_triage_count,
        "avg_latency_sec": round(sum(latencies) / len(latencies), 2) if latencies else None,
        "cat_bkn_projection": cat_proj,
    }


def _next_due_after(
    conn: sqlite3.Connection, now: datetime, skipped_ids: set[str]
) -> str | None:
    rows = conn.execute("SELECT question_id, due_at FROM card_state ORDER BY due_at ASC").fetchall()
    for r in rows:
        if r["question_id"] in skipped_ids:
            continue
        if _parse_iso(r["due_at"]) > now:
            return str(r["due_at"])
    return None


def _item_source(item: dict[str, Any]) -> str:
    seed_id = str(item.get("seed_id") or "")
    source_files = [str(sf) for sf in item.get("grounding", {}).get("source_files", [])]
    if seed_id.startswith("DG-") or any(
        sf.startswith("bank_soal_twk_dhedi_ghazali/") for sf in source_files
    ):
        return "dhedi"
    if (
        seed_id.startswith("BA-")
        or any(sf.startswith("bank_soal_dan_materi_tkp_berasn/") for sf in source_files)
        or any(sf.startswith("twk_skd_cpns_berasn/") for sf in source_files)
    ):
        return "berasn"
    if any(sf.startswith("tkp_skd_cpns_fandiap/") for sf in source_files):
        return "fandiap"
    return "fandiap" if item.get("domain") == "TKP" else "berasn"


def _eligible_items(
    active_items: list[dict[str, Any]],
    domain: str,
    subskill: str | None,
    answered_ids: set[str],
    source: str = "all",
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for item in active_items:
        if item["id"] in answered_ids:
            continue
        if domain == "twk" and item["domain"] != "TWK":
            continue
        if domain == "tkp" and item["domain"] != "TKP":
            continue
        if subskill and item["subskill"] != subskill:
            continue
        if source != "all" and _item_source(item) != source:
            continue
        out.append(item)
    return out


def _select_balanced_unseen(
    candidates: list[dict[str, Any]],
    card_states: dict[str, sqlite3.Row],
    domain_mode: str,
    rotation_state: dict[str, Any],
    seed: int | None,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    unseen = [it for it in candidates if it["id"] not in card_states]
    if not unseen:
        return None, rotation_state

    rng = random.Random(seed) if seed is not None else None
    rot = dict(rotation_state)

    if domain_mode == "mix":
        has_twk = any(it["domain"] == "TWK" for it in unseen)
        has_tkp = any(it["domain"] == "TKP" for it in unseen)
        last_dom = rot.get("last_domain")
        if has_twk and has_tkp:
            target_dom = "TKP" if last_dom == "TWK" else "TWK"
        elif has_twk:
            target_dom = "TWK"
        else:
            target_dom = "TKP"
    elif domain_mode == "twk":
        target_dom = "TWK"
    else:
        target_dom = "TKP"

    dom_pool = [it for it in unseen if it["domain"] == target_dom]
    sub_order = TWK_SUBSKILLS if target_dom == "TWK" else TKP_SUBSKILLS
    cursor_key = f"{target_dom}_cursor"
    cursor = int(rot.get(cursor_key, 0)) % len(sub_order)

    by_sub: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in dom_pool:
        by_sub[it["subskill"]].append(it)

    chosen_item: dict[str, Any] | None = None
    for offset in range(len(sub_order)):
        idx = (cursor + offset) % len(sub_order)
        sub = sub_order[idx]
        bucket = by_sub.get(sub)
        if bucket:
            bucket_sorted = sorted(bucket, key=lambda x: x["id"])
            if rng is not None:
                rng.shuffle(bucket_sorted)
            chosen_item = bucket_sorted[0]
            rot[cursor_key] = (idx + 1) % len(sub_order)
            rot["last_domain"] = target_dom
            break

    if chosen_item is None and dom_pool:
        chosen_item = sorted(dom_pool, key=lambda x: x["id"])[0]
        rot["last_domain"] = target_dom

    return chosen_item, rot


def _compute_weakness_profile(
    conn: sqlite3.Connection,
    all_by_id: dict[str, dict[str, Any]],
    skipped_ids: set[str],
) -> tuple[dict[str, float], dict[str, tuple[int, float]], dict[str, sqlite3.Row]]:
    card_rows = {
        str(r["question_id"]): r
        for r in conn.execute("SELECT * FROM card_state").fetchall()
        if str(r["question_id"]) not in skipped_ids
    }
    attempts = conn.execute("SELECT * FROM attempt_log ORDER BY id ASC").fetchall()

    sub_stats: dict[str, list[float]] = defaultdict(list)
    tag_stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [miss_count, total]

    for att in attempts:
        qid = str(att["question_id"])
        if qid in skipped_ids or qid not in all_by_id:
            continue
        item = all_by_id[qid]
        sub = item["subskill"]
        if item["domain"] == "TWK":
            perf = 1.0 if (int(att["is_correct"]) == 1 and int(att["used_probe"]) == 0) else 0.0
            is_miss = perf < 1.0
        else:
            perf = float(att["score"]) / 5.0
            if int(att["used_probe"]) == 1:
                perf = min(perf, 0.4)
            is_miss = int(att["score"]) <= 4 or int(att["used_probe"]) == 1

        sub_stats[sub].append(perf)
        for tag in item.get("trap_tags", []):
            tag_stats[tag][1] += 1
            if is_miss:
                tag_stats[tag][0] += 1

    # Lower score means stronger performance; higher weakness score means weaker subskill.
    sub_weakness: dict[str, float] = {}
    for sub, perfs in sub_stats.items():
        avg_perf = sum(perfs) / len(perfs)
        sub_weakness[sub] = round(1.0 - avg_perf, 4)

    tag_weakness: dict[str, tuple[int, float]] = {}
    for tag, (misses, total) in tag_stats.items():
        if misses > 0 and total > 0:
            tag_weakness[tag] = (misses, misses / total)

    return sub_weakness, tag_weakness, card_rows


def _build_pair_comparison(
    conn: sqlite3.Connection,
    session_id: str,
    item_a: dict[str, Any],
    item_b: dict[str, Any],
) -> dict[str, Any]:
    rows = conn.execute(
        "SELECT question_id, chosen, score, is_correct FROM attempt_log "
        "WHERE session_id = ? AND question_id IN (?, ?) ORDER BY id DESC",
        (session_id, item_a["id"], item_b["id"]),
    ).fetchall()
    latest_by_q: dict[str, sqlite3.Row] = {}
    for r in rows:
        qid = str(r["question_id"])
        if qid not in latest_by_q:
            latest_by_q[qid] = r

    siblings_out: list[dict[str, Any]] = []
    for it in sorted([item_a, item_b], key=lambda x: x["id"]):
        rec = latest_by_q.get(it["id"])
        entry: dict[str, Any] = {
            "question_id": it["id"],
            "topic_tag": it["topic_tag"],
            "discriminator_axis": it["discriminator_axis"],
            "key_reason": it["rationale"]["key_reason"],
            "chosen": str(rec["chosen"]) if rec else None,
            "score": int(rec["score"]) if rec else None,
        }
        if it["domain"] == "TWK":
            entry["correct_key"] = it["scoring"]["correct_key"]
        else:
            entry["point_5_key"] = _best_key(it)
        siblings_out.append(entry)

    return {
        "pair_id": item_a["pair_id"],
        "pair_variable": item_a["pair_variable"],
        "siblings": siblings_out,
        "comparison_summary": (
            f"Variabel pembeda ({item_a['pair_variable']}): "
            f"{siblings_out[0]['question_id']} menguji '{siblings_out[0]['topic_tag']}' "
            f"sedangkan {siblings_out[1]['question_id']} menguji '{siblings_out[1]['topic_tag']}'."
        ),
    }


def _create_session(
    conn: sqlite3.Connection,
    now: datetime,
    mode: str,
    domain: str,
    target: int,
    subskill: str | None,
    always_full: bool,
    source: str = "all",
) -> dict[str, Any]:
    session = {
        "session_id": _next_session_id(conn),
        "mode": mode,
        "domain": domain,
        "source": source,
        "target": target,
        "subskill": subskill,
        "always_full": always_full,
        "allow_probe": mode != "cat-timed",
        "started_at": now.isoformat(),
        "answered_ids": [],
        "active_pair": None,
        "completed": False,
    }
    _set_meta(conn, "active_session", session)
    if _get_meta(conn, "rotation_cursor") is None:
        _set_meta(conn, "rotation_cursor", {"TWK_cursor": 0, "TKP_cursor": 0, "last_domain": None})
    return session


def cmd_start(
    conn: sqlite3.Connection,
    active_items: list[dict[str, Any]],
    now: datetime,
    args: argparse.Namespace,
) -> dict[str, Any]:
    mode = args.mode
    domain = args.domain.lower()
    source = args.source
    subskill = args.subskill.upper() if args.subskill else None

    if subskill is not None and subskill not in ALL_SUBSKILLS:
        raise EngineError(f"Unknown subskill code: {subskill!r}")

    if mode == "twk":
        if args.domain_explicit and domain == "tkp":
            raise EngineError("Conflicting --mode twk with --domain tkp")
        domain = "twk"
    elif mode == "tkp":
        if args.domain_explicit and domain == "twk":
            raise EngineError("Conflicting --mode tkp with --domain twk")
        domain = "tkp"

    if subskill is not None:
        if domain == "twk" and not subskill.startswith("TWK-"):
            raise EngineError(f"Subskill {subskill} does not belong to domain TWK")
        if domain == "tkp" and not subskill.startswith("TKP-"):
            raise EngineError(f"Subskill {subskill} does not belong to domain TKP")

    if args.target is not None:
        if args.target <= 0:
            raise EngineError("--target must be a positive integer")
        target = int(args.target)
    elif mode == "minimal-pair":
        target = 12
    else:
        target = 10

    eligible = _eligible_items(active_items, domain, subskill, set(), source=source)
    if mode == "minimal-pair":
        by_pair: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for it in eligible:
            if it["item_type"] == "minimal_pair" and it.get("pair_id"):
                by_pair[str(it["pair_id"])].append(it)
        eligible_count = sum(2 for grp in by_pair.values() if len(grp) == 2)
    else:
        eligible_count = len(eligible)

    session = _create_session(
        conn=conn,
        now=now,
        mode=mode,
        domain=domain,
        target=target,
        subskill=subskill,
        always_full=bool(args.full),
        source=source,
    )

    out: dict[str, Any] = {
        "session_id": session["session_id"],
        "mode": session["mode"],
        "domain": session["domain"],
        "source": session["source"],
        "target": session["target"],
        "subskill": session["subskill"],
        "always_full": session["always_full"],
        "allow_probe": session["allow_probe"],
        "started_at": session["started_at"],
        "eligible_count": eligible_count,
    }
    if mode == "cat-timed":
        out["triage_sec"] = CAT_TRIAGE_SEC
    return out


def cmd_next(
    conn: sqlite3.Connection,
    active_items: list[dict[str, Any]],
    all_by_id: dict[str, dict[str, Any]],
    skipped_ids: set[str],
    now: datetime,
    args: argparse.Namespace,
) -> dict[str, Any]:
    session = _get_meta(conn, "active_session")
    if session is None:
        init_source = args.source if args.source is not None else "all"
        session = _create_session(
            conn=conn,
            now=now,
            mode="mix",
            domain="mix",
            target=10,
            subskill=None,
            always_full=False,
            source=init_source,
        )

    subskill_override = args.subskill.upper() if args.subskill else None
    if subskill_override is not None and subskill_override not in ALL_SUBSKILLS:
        raise EngineError(f"Unknown subskill code: {subskill_override!r}")

    effective_subskill = subskill_override if subskill_override is not None else session.get("subskill")
    effective_source = args.source if args.source is not None else session.get("source", "all")
    answered_ids = set(session.get("answered_ids", []))
    target = int(session["target"])
    mode = session["mode"]
    domain = session["domain"]

    def _done_payload() -> dict[str, Any]:
        session["completed"] = True
        _set_meta(conn, "active_session", session)
        return {
            "done": True,
            "progress": {"answered": len(answered_ids), "target": target},
            "next_due": _next_due_after(conn, now, skipped_ids),
            "session_summary": _build_session_summary(conn, session, skipped_ids),
        }

    if len(answered_ids) >= target:
        return _done_payload()

    candidates = _eligible_items(
        active_items, domain, effective_subskill, answered_ids, source=effective_source
    )
    if not candidates:
        return _done_payload()

    card_states = {
        str(r["question_id"]): r
        for r in conn.execute("SELECT * FROM card_state").fetchall()
        if str(r["question_id"]) not in skipped_ids
    }
    rot_state = _get_meta(
        conn, "rotation_cursor", {"TWK_cursor": 0, "TKP_cursor": 0, "last_domain": None}
    )

    chosen_item: dict[str, Any] | None = None
    pair_status: str | None = None

    if mode == "minimal-pair":
        active_pair = session.get("active_pair")
        if active_pair:
            first_id = active_pair["first_id"]
            second_id = active_pair["second_id"]
            if (
                first_id not in skipped_ids
                and second_id not in skipped_ids
                and (effective_source == "all" or _item_source(all_by_id[first_id]) == effective_source)
            ):
                if first_id not in answered_ids:
                    chosen_item = all_by_id[first_id]
                    pair_status = "first"
                elif second_id not in answered_ids:
                    chosen_item = all_by_id[second_id]
                    pair_status = "second"

        if chosen_item is None:
            by_pair: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for it in candidates:
                if it["item_type"] == "minimal_pair" and it.get("pair_id"):
                    by_pair[str(it["pair_id"])].append(it)

            valid_pairs: list[tuple[str, list[dict[str, Any]]]] = []
            for pid, grp in by_pair.items():
                if len(grp) == 2:
                    grp_sorted = sorted(grp, key=lambda x: x["id"])
                    valid_pairs.append((pid, grp_sorted))

            if not valid_pairs:
                return _done_payload()

            # Partition into due pairs vs unseen pairs (ignore future non-due pairs)
            due_pairs: list[tuple[datetime, str, list[dict[str, Any]]]] = []
            unseen_pairs: list[tuple[str, list[dict[str, Any]]]] = []
            for pid, grp_sorted in valid_pairs:
                st0 = card_states.get(grp_sorted[0]["id"])
                st1 = card_states.get(grp_sorted[1]["id"])
                if st0 is None and st1 is None:
                    unseen_pairs.append((pid, grp_sorted))
                else:
                    dues = [
                        _parse_iso(st["due_at"])
                        for st in (st0, st1)
                        if st is not None and _parse_iso(st["due_at"]) <= now
                    ]
                    if dues:
                        due_pairs.append((min(dues), pid, grp_sorted))

            selected_pair: tuple[str, list[dict[str, Any]]] | None = None
            if due_pairs:
                due_pairs.sort(key=lambda x: (x[0], x[1]))
                _, pid, grp_sorted = due_pairs[0]
                selected_pair = (pid, grp_sorted)
            elif unseen_pairs:
                if args.seed is not None:
                    rng = random.Random(args.seed)
                    unseen_copy = list(unseen_pairs)
                    rng.shuffle(unseen_copy)
                    selected_pair = unseen_copy[0]
                else:
                    # Balance TWK/TKP and subskill rotation among unseen pairs
                    pair_reps = [grp[0] for _, grp in unseen_pairs]
                    rep_choice, new_rot = _select_balanced_unseen(
                        pair_reps, card_states, domain, rot_state, None
                    )
                    rot_state = new_rot
                    if rep_choice is not None:
                        for pid, grp_sorted in unseen_pairs:
                            if grp_sorted[0]["id"] == rep_choice["id"]:
                                selected_pair = (pid, grp_sorted)
                                break
                    if selected_pair is None:
                        selected_pair = sorted(unseen_pairs, key=lambda x: x[0])[0]

            if selected_pair is None:
                return _done_payload()

            pid, grp_sorted = selected_pair
            session["active_pair"] = {
                "pair_id": pid,
                "first_id": grp_sorted[0]["id"],
                "second_id": grp_sorted[1]["id"],
            }
            chosen_item = grp_sorted[0]
            pair_status = "first"

    elif mode == "weak-axis":
        sub_weakness, tag_weakness, _ = _compute_weakness_profile(conn, all_by_id, skipped_ids)
        has_history = bool(sub_weakness or tag_weakness or card_states)

        # Eligible pool: due cards OR unseen cards
        due_or_unseen: list[dict[str, Any]] = []
        for it in candidates:
            st = card_states.get(it["id"])
            if st is None or _parse_iso(st["due_at"]) <= now:
                due_or_unseen.append(it)

        if not due_or_unseen:
            return _done_payload()

        if not has_history:
            chosen_item, rot_state = _select_balanced_unseen(
                due_or_unseen, card_states, domain, rot_state, args.seed
            )
        else:
            def _weak_rank(it: dict[str, Any]) -> tuple[Any, ...]:
                st = card_states.get(it["id"])
                is_due = st is not None and _parse_iso(st["due_at"]) <= now
                card_lapses = int(st["lapses"]) if st is not None else 0
                card_near = int(st["near_miss_count"]) if st is not None else 0
                tag_score = sum(
                    tag_weakness[t][0] for t in it.get("trap_tags", []) if t in tag_weakness
                )
                sub_score = sub_weakness.get(it["subskill"], 0.0)
                due_ts = st["due_at"] if is_due and st is not None else "9999-12-31T00:00:00+00:00"
                return (
                    -(1 if (is_due and (card_lapses > 0 or card_near > 0)) else 0),
                    -(card_lapses * 2 + card_near),
                    -tag_score,
                    -sub_score,
                    -(1 if is_due else 0),
                    due_ts,
                    it["id"],
                )

            ranked = sorted(due_or_unseen, key=_weak_rank)
            chosen_item = ranked[0]

    else:
        # Normal modes: twk, tkp, mix, cat-timed -> due reviews first (oldest overdue first)
        due_list: list[tuple[datetime, str, dict[str, Any]]] = []
        for it in candidates:
            st = card_states.get(it["id"])
            if st is not None:
                due_dt = _parse_iso(st["due_at"])
                if due_dt <= now:
                    due_list.append((due_dt, it["id"], it))

        if due_list:
            due_list.sort(key=lambda x: (x[0], x[1]))
            chosen_item = due_list[0][2]
        else:
            chosen_item, rot_state = _select_balanced_unseen(
                candidates, card_states, domain, rot_state, args.seed
            )

    if chosen_item is None:
        return _done_payload()

    _set_meta(conn, "rotation_cursor", rot_state)
    _set_meta(conn, "active_session", session)

    is_review = chosen_item["id"] in card_states

    out: dict[str, Any] = {
        "done": False,
        "session_progress": {
            "answered": len(answered_ids),
            "target": target,
        },
        "question_id": chosen_item["id"],
        "domain": chosen_item["domain"],
        "subskill": chosen_item["subskill"],
        "item_type": chosen_item["item_type"],
        "pair_id": chosen_item.get("pair_id"),
        "stem": chosen_item["stem"],
        "options": _format_options_list(chosen_item),
        "allow_probe": bool(session.get("allow_probe", True)),
        "is_review": is_review,
        "always_full": bool(session.get("always_full", False)),
    }
    if pair_status is not None:
        out["pair_status"] = pair_status
    if mode == "cat-timed":
        out["triage_sec"] = CAT_TRIAGE_SEC

    # Defense-in-depth: strip any sensitive fields before returning
    for forbidden in FORBIDDEN_NEXT_KEYS:
        out.pop(forbidden, None)

    return out


def cmd_record(
    conn: sqlite3.Connection,
    all_by_id: dict[str, dict[str, Any]],
    skipped_ids: set[str],
    now: datetime,
    args: argparse.Namespace,
) -> dict[str, Any]:
    qid = args.id.strip()
    if qid not in all_by_id:
        raise EngineError(f"Unknown question ID: {qid!r}")
    item = all_by_id[qid]

    chosen = args.chosen.strip().upper()
    if chosen not in OPTION_KEYS:
        raise EngineError(f"Invalid --chosen option {args.chosen!r}; must be A, B, C, D, or E")

    used_probe = bool(args.used_probe)
    latency_sec = float(args.latency_sec) if args.latency_sec is not None else None
    if latency_sec is not None and latency_sec < 0:
        raise EngineError("--latency-sec must be non-negative")

    session = _get_meta(conn, "active_session")
    if session is None:
        default_domain = "twk" if item["domain"] == "TWK" else "tkp"
        session = _create_session(
            conn=conn,
            now=now,
            mode="mix",
            domain=default_domain,
            target=10,
            subskill=None,
            always_full=False,
            source="all",
        )

    pre_row = conn.execute(
        "SELECT * FROM card_state WHERE question_id = ?", (qid,)
    ).fetchone()
    was_review = bool(args.was_review) or (pre_row is not None)

    prev_reps = int(pre_row["reps"]) if pre_row is not None else 0
    prev_lapses = int(pre_row["lapses"]) if pre_row is not None else 0
    prev_near_miss = int(pre_row["near_miss_count"]) if pre_row is not None else 0

    domain = item["domain"]
    effective_full = bool(args.full) or bool(session.get("always_full", False))

    if domain == "TWK":
        correct_key = str(item["scoring"]["correct_key"])
        is_correct = chosen == correct_key
        score = 5 if is_correct else 0
        if is_correct and not used_probe:
            new_reps = prev_reps + 1
            interval_days = SRS_INTERVALS_DAYS[min(new_reps - 1, len(SRS_INTERVALS_DAYS) - 1)]
            due_at = now + timedelta(days=interval_days)
            new_lapses = prev_lapses
            new_near_miss = prev_near_miss
            srs_outcome = "pass"
            status = "correct"
            review_note = f"Benar tanpa bantuan: jadwal ulang {interval_days} hari (reps={new_reps})."
        else:
            new_reps = 0
            interval_days = 0
            due_at = now + timedelta(minutes=10)
            new_lapses = prev_lapses + 1
            new_near_miss = prev_near_miss
            srs_outcome = "lapse_or_probe"
            status = "correct_with_probe" if is_correct else "incorrect"
            review_note = "Salah atau memakai probe: ulang cepat 10 menit (reps=0)."

        can_compact = was_review and is_correct and (not used_probe) and (not effective_full)
        explanation_mode = "compact" if can_compact else "full"
    else:
        scores = item["scoring"]["scores"]
        score = int(scores[chosen])
        point_5_key = _best_key(item)
        is_correct = score == 5

        if score == 5 and not used_probe:
            new_reps = prev_reps + 1
            interval_days = SRS_INTERVALS_DAYS[min(new_reps - 1, len(SRS_INTERVALS_DAYS) - 1)]
            due_at = now + timedelta(days=interval_days)
            new_lapses = prev_lapses
            new_near_miss = prev_near_miss
            srs_outcome = "pass_5"
            status = "optimal_5"
            review_note = f"Poin 5 tanpa probe: jadwal ulang {interval_days} hari (reps={new_reps})."
        elif score == 4 and not used_probe:
            new_reps = prev_reps
            interval_days = 1
            due_at = now + timedelta(days=1)
            new_lapses = prev_lapses
            new_near_miss = prev_near_miss + 1
            srs_outcome = "near_miss_4"
            status = "near_miss_4"
            review_note = (
                f"Near-miss Poin 4: ulang cepat 1 hari, reps tetap {new_reps}, "
                f"jumlah nyaris benar={new_near_miss}."
            )
        else:
            new_reps = 0
            interval_days = 0
            due_at = now + timedelta(minutes=10)
            new_lapses = prev_lapses + 1
            new_near_miss = prev_near_miss
            srs_outcome = "lapse_or_probe"
            status = "scored_with_probe" if used_probe else "low_score"
            review_note = "Poin 1-3 atau memakai probe: ulang cepat 10 menit (reps=0)."

        can_compact = was_review and (score == 5) and (not used_probe) and (not effective_full)
        explanation_mode = "compact" if can_compact else "full"

    now_iso = now.isoformat()
    due_iso = due_at.isoformat()

    conn.execute(
        """
        INSERT INTO card_state (
            question_id, domain, subskill, reps, lapses, near_miss_count,
            interval_days, due_at, last_chosen, last_score, last_answered_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(question_id) DO UPDATE SET
            domain = excluded.domain,
            subskill = excluded.subskill,
            reps = excluded.reps,
            lapses = excluded.lapses,
            near_miss_count = excluded.near_miss_count,
            interval_days = excluded.interval_days,
            due_at = excluded.due_at,
            last_chosen = excluded.last_chosen,
            last_score = excluded.last_score,
            last_answered_at = excluded.last_answered_at
        """,
        (
            qid,
            domain,
            item["subskill"],
            new_reps,
            new_lapses,
            new_near_miss,
            interval_days,
            due_iso,
            chosen,
            score,
            now_iso,
        ),
    )

    conn.execute(
        """
        INSERT INTO attempt_log (
            session_id, question_id, domain, subskill, mode, chosen,
            is_correct, score, used_probe, was_review, latency_sec, answered_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session["session_id"],
            qid,
            domain,
            item["subskill"],
            session["mode"],
            chosen,
            1 if is_correct else 0,
            score,
            1 if used_probe else 0,
            1 if was_review else 0,
            latency_sec,
            now_iso,
        ),
    )
    conn.commit()

    answered_list: list[str] = list(session.get("answered_ids", []))
    prev_answered_set = set(answered_list)
    if qid not in prev_answered_set:
        answered_list.append(qid)
    session["answered_ids"] = answered_list

    # Detect completion of minimal-pair couple when recording the 2nd sibling
    pair_comparison: dict[str, Any] | None = None
    if item.get("item_type") == "minimal_pair" and item.get("pair_id"):
        pid = str(item["pair_id"])
        partner = next(
            (
                other
                for other in all_by_id.values()
                if other.get("pair_id") == pid and other["id"] != qid
            ),
            None,
        )
        if partner is not None and partner["id"] in prev_answered_set:
            pair_comparison = _build_pair_comparison(conn, session["session_id"], partner, item)
            active_pair = session.get("active_pair")
            if active_pair and active_pair.get("pair_id") == pid:
                session["active_pair"] = None

    target = int(session["target"])
    session_complete = len(answered_list) >= target
    if session_complete:
        session["completed"] = True
    _set_meta(conn, "active_session", session)

    over_triage = bool(
        session.get("mode") == "cat-timed"
        and latency_sec is not None
        and latency_sec > CAT_TRIAGE_SEC
    )

    out: dict[str, Any] = {
        "status": status,
        "srs_outcome": srs_outcome,
        "question_id": qid,
        "domain": domain,
        "subskill": item["subskill"],
        "chosen": chosen,
        "score": score,
        "is_correct": is_correct,
        "used_probe": used_probe,
        "was_review": was_review,
        "reps": new_reps,
        "lapses": new_lapses,
        "near_miss_count": new_near_miss,
        "interval_days": interval_days,
        "due_at": due_iso,
        "explanation_mode": explanation_mode,
        "review_note": review_note,
        "over_triage": over_triage,
        "session_progress": {"answered": len(answered_list), "target": target},
        "session_complete": session_complete,
    }
    if domain == "TWK":
        out["correct_key"] = correct_key
    else:
        out["point_5_key"] = point_5_key
        out["discriminator_axis"] = item["discriminator_axis"]
        out["point_5_vs_4_diff"] = item["rationale"].get("point_5_vs_4_diff")

    if pair_comparison is not None:
        out["pair_comparison"] = pair_comparison
    if session_complete:
        out["session_summary"] = _build_session_summary(conn, session, skipped_ids)

    return out


def _extract_markdown_excerpts(
    item: dict[str, Any], corpus_dir: Path | None, data_dir: Path
) -> list[dict[str, Any]]:
    grounding = item.get("grounding", {})
    source_files: list[str] = list(grounding.get("source_files", []))
    citations: list[str] = [str(c) for c in grounding.get("citations", [])]
    cit_cores: list[str] = [c.strip().strip("[]").strip() for c in citations if c.strip()]
    node = str(item.get("decision_tree_node", ""))
    primary_ref = str(grounding.get("primary_ref", ""))

    # Extract node cluster/rule keyword e.g. "Klaster 1", "Sumbu 5", "EYD-V"
    node_tokens = [
        tok
        for tok in re.findall(
            r"Klaster\s+\d+|Sumbu\s+\d+|EYD-V|KBBI-VI",
            f"{node} {primary_ref}",
            re.I,
        )
    ]

    citation_excerpts: list[dict[str, Any]] = []
    tree_excerpts: list[dict[str, Any]] = []

    for rel_path in source_files:
        resolved = _resolve_source_file(rel_path, corpus_dir, data_dir)
        if resolved is None:
            continue
        lines = resolved.read_text(encoding="utf-8").splitlines()
        norm_lines = [ln.replace("\\|", "|") for ln in lines]

        headers: list[str] = []
        current_h = ""
        for ln in lines:
            stripped = ln.strip()
            if stripped.startswith("#"):
                current_h = stripped.lstrip("#").strip()
            headers.append(current_h)

        cit_ranges: list[tuple[int, int]] = []
        tree_ranges: list[tuple[int, int]] = []

        for idx, nln in enumerate(norm_lines):
            if cit_cores and any(core in nln for core in cit_cores):
                if any(lo <= idx <= hi for lo, hi in cit_ranges):
                    continue
                lo = max(0, idx - 1)
                hi = min(len(lines) - 1, idx + 1)
                cit_ranges.append((lo, hi))
                citation_excerpts.append(
                    {
                        "source_file": rel_path,
                        "resolved_path": str(resolved),
                        "line_start": lo + 1,
                        "line_end": hi + 1,
                        "section": headers[idx],
                        "match_type": "citation",
                        "snippet": "\n".join(lines[lo : hi + 1]).strip(),
                    }
                )
            elif node_tokens and any(tok.lower() in nln.lower() for tok in node_tokens):
                if any(lo <= idx <= hi for lo, hi in tree_ranges):
                    continue
                lo = max(0, idx - 1)
                hi = min(len(lines) - 1, idx + 6)
                tree_ranges.append((lo, hi))
                tree_excerpts.append(
                    {
                        "source_file": rel_path,
                        "resolved_path": str(resolved),
                        "line_start": lo + 1,
                        "line_end": hi + 1,
                        "section": headers[idx],
                        "match_type": "decision_tree",
                        "snippet": "\n".join(lines[lo : hi + 1]).strip(),
                    }
                )

    combined = citation_excerpts[:4] + tree_excerpts[:2]
    if len(combined) < 6:
        remainder = [ex for ex in citation_excerpts[4:] + tree_excerpts[2:]]
        combined.extend(remainder[: 6 - len(combined)])
    return combined[:6]


def cmd_lookup(
    all_by_id: dict[str, dict[str, Any]],
    corpus_dir: Path | None,
    data_dir: Path,
    args: argparse.Namespace,
) -> dict[str, Any]:
    qid = args.id.strip()
    if qid not in all_by_id:
        raise EngineError(f"Unknown question ID: {qid!r}")
    item = all_by_id[qid]

    out: dict[str, Any] = {
        "question_id": item["id"],
        "domain": item["domain"],
        "subskill": item["subskill"],
        "topic_tag": item["topic_tag"],
        "item_type": item["item_type"],
        "pair_id": item.get("pair_id"),
        "pair_variable": item.get("pair_variable"),
        "discriminator_axis": item["discriminator_axis"],
        "decision_tree_node": item["decision_tree_node"],
        "trap_tags": item.get("trap_tags", []),
        "rule_confidence": item.get("rule_confidence"),
        "stem": item["stem"],
        "options": item["options"],
        "scoring": item["scoring"],
        "rationale": item["rationale"],
        "grounding": item["grounding"],
        "excerpts": _extract_markdown_excerpts(item, corpus_dir, data_dir),
    }

    if item["domain"] == "TWK":
        out["correct_key"] = item["scoring"]["correct_key"]
    else:
        out["point_5_key"] = _best_key(item)

    if args.chosen:
        chosen = args.chosen.strip().upper()
        if chosen not in OPTION_KEYS:
            raise EngineError(f"Invalid --chosen option {args.chosen!r}; must be A-E")
        out["chosen"] = chosen
        out["chosen_analysis"] = item["rationale"]["option_analysis"].get(chosen)
        if item["domain"] == "TWK":
            is_ok = chosen == item["scoring"]["correct_key"]
            out["chosen_is_correct"] = is_ok
            out["chosen_score"] = 5 if is_ok else 0
        else:
            sc = int(item["scoring"]["scores"][chosen])
            out["chosen_is_correct"] = sc == 5
            out["chosen_score"] = sc

    if item.get("item_type") == "minimal_pair" and item.get("pair_id"):
        pid = str(item["pair_id"])
        partner = next(
            (
                other
                for other in all_by_id.values()
                if other.get("pair_id") == pid and other["id"] != qid
            ),
            None,
        )
        if partner is not None:
            sibs = []
            for s in sorted([item, partner], key=lambda x: x["id"]):
                s_info: dict[str, Any] = {
                    "question_id": s["id"],
                    "topic_tag": s["topic_tag"],
                    "discriminator_axis": s["discriminator_axis"],
                    "key_reason": s["rationale"]["key_reason"],
                }
                if s["domain"] == "TWK":
                    s_info["correct_key"] = s["scoring"]["correct_key"]
                else:
                    s_info["point_5_key"] = _best_key(s)
                sibs.append(s_info)
            out["pair_comparison"] = {
                "pair_id": pid,
                "pair_variable": item.get("pair_variable"),
                "siblings": sibs,
            }

    return out


def cmd_search(
    corpus_dir: Path | None, data_dir: Path, args: argparse.Namespace
) -> dict[str, Any]:
    query = args.query.strip()
    if not query:
        raise EngineError("Search query cannot be empty")
    if args.limit <= 0:
        raise EngineError("--limit must be a positive integer")

    domain_filter = args.domain.lower() if args.domain else None
    files = _discover_corpus_files(domain_filter, corpus_dir, data_dir)
    if not files:
        raise EngineError("No corpus .md files found to search")

    q_lower = query.lower()
    tokens = [t for t in re.findall(r"[a-z0-9]+", q_lower) if len(t) >= 2]
    if not tokens:
        tokens = [q_lower]

    hits: list[dict[str, Any]] = []
    for rel_doc, path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        h1 = h2 = h3 = ""

        # Group contiguous non-blank lines or single table rows into chunks
        chunks: list[tuple[int, int, str, str]] = []
        buf: list[str] = []
        buf_start = 1
        buf_sec = ""

        def _flush(end_ln: int) -> None:
            if buf:
                text = "\n".join(buf).strip()
                if text:
                    chunks.append((buf_start, end_ln, buf_sec, text))
                buf.clear()

        for i, raw_ln in enumerate(lines, start=1):
            stripped = raw_ln.strip()
            if stripped.startswith("# "):
                _flush(i - 1)
                h1 = stripped[2:].strip()
                h2 = h3 = ""
                continue
            if stripped.startswith("## "):
                _flush(i - 1)
                h2 = stripped[3:].strip()
                h3 = ""
                continue
            if stripped.startswith("### "):
                _flush(i - 1)
                h3 = stripped[4:].strip()
                continue

            sec_parts = [p for p in (h1, h2, h3) if p]
            sec_path = " > ".join(sec_parts)

            if not stripped:
                _flush(i - 1)
            elif stripped.startswith("|"):
                _flush(i - 1)
                # Skip markdown separator row
                if not re.match(r"^\|\s*:?-{3,}", stripped):
                    chunks.append((i, i, sec_path, stripped.replace("\\|", "|")))
            else:
                if not buf:
                    buf_start = i
                    buf_sec = sec_path
                buf.append(stripped)

        _flush(len(lines))

        for l_start, l_end, sec_path, snippet in chunks:
            sn_lower = snippet.lower()
            sec_lower = sec_path.lower()
            score = 0.0
            if q_lower in sn_lower:
                score += 5.0
            if q_lower in sec_lower:
                score += 2.5

            matched_tokens = 0
            for tok in tokens:
                occ = sn_lower.count(tok)
                if occ > 0:
                    matched_tokens += 1
                    score += 1.0 + min(occ - 1, 3) * 0.25
                if tok in sec_lower:
                    score += 0.5

            if score <= 0.0:
                continue
            if len(tokens) > 1 and matched_tokens == len(tokens):
                score += 2.0

            hits.append(
                {
                    "doc": rel_doc,
                    "line_start": l_start,
                    "line_end": l_end,
                    "section_path": sec_path,
                    "snippet": snippet,
                    "score": round(score, 2),
                }
            )

    hits.sort(key=lambda h: (-h["score"], h["doc"], h["line_start"]))
    limited = hits[: args.limit]
    return {
        "query": query,
        "domain": domain_filter,
        "total_hits": len(hits),
        "results": limited,
    }


def cmd_status(
    conn: sqlite3.Connection,
    active_items: list[dict[str, Any]],
    skipped_ids: set[str],
    now: datetime,
) -> dict[str, Any]:
    session = _get_meta(conn, "active_session")
    card_rows = {
        str(r["question_id"]): r
        for r in conn.execute("SELECT * FROM card_state").fetchall()
        if str(r["question_id"]) not in skipped_ids
    }
    attempts = conn.execute("SELECT * FROM attempt_log").fetchall()

    sub_totals: Counter[str] = Counter(it["subskill"] for it in active_items)
    due_twk = 0
    due_tkp = 0
    for qid, st in card_rows.items():
        if _parse_iso(st["due_at"]) <= now:
            if st["domain"] == "TWK":
                due_twk += 1
            else:
                due_tkp += 1

    att_by_sub: dict[str, list[sqlite3.Row]] = defaultdict(list)
    for r in attempts:
        if str(r["question_id"]) not in skipped_ids:
            att_by_sub[str(r["subskill"])].append(r)

    mastery: dict[str, dict[str, Any]] = {}
    for sub in (*TWK_SUBSKILLS, *TKP_SUBSKILLS):
        sub_cards = [r for r in card_rows.values() if r["subskill"] == sub]
        sub_due = sum(1 for r in sub_cards if _parse_iso(r["due_at"]) <= now)
        sub_mastered = sum(1 for r in sub_cards if int(r["reps"]) >= 2)
        sub_atts = att_by_sub.get(sub, [])
        entry: dict[str, Any] = {
            "total_items": sub_totals.get(sub, 0),
            "seen_items": len(sub_cards),
            "mastered_items": sub_mastered,
            "due_items": sub_due,
            "attempts": len(sub_atts),
        }
        if sub.startswith("TWK-"):
            corr = sum(int(r["is_correct"]) for r in sub_atts)
            entry["accuracy_pct"] = round(corr / len(sub_atts) * 100.0, 1) if sub_atts else None
        else:
            sc_sum = sum(int(r["score"]) for r in sub_atts)
            entry["avg_score"] = round(sc_sum / len(sub_atts), 2) if sub_atts else None
        mastery[sub] = entry

    twk_total = sum(1 for it in active_items if it["domain"] == "TWK")
    tkp_total = sum(1 for it in active_items if it["domain"] == "TKP")

    active_summary = None
    if session is not None:
        active_summary = {
            "session_id": session["session_id"],
            "mode": session["mode"],
            "domain": session["domain"],
            "source": session.get("source", "all"),
            "subskill": session.get("subskill"),
            "answered": len(session.get("answered_ids", [])),
            "target": session["target"],
            "allow_probe": session.get("allow_probe", True),
            "always_full": session.get("always_full", False),
            "completed": bool(session.get("completed", False)),
            "started_at": session["started_at"],
        }

    return {
        "active_session": active_summary,
        "bank_counts": {
            "twk": twk_total,
            "tkp": tkp_total,
            "total": len(active_items),
            "skipped": len(skipped_ids),
        },
        "due_now": {
            "twk": due_twk,
            "tkp": due_tkp,
            "total": due_twk + due_tkp,
        },
        "subskill_mastery": mastery,
    }


def cmd_history(
    conn: sqlite3.Connection, skipped_ids: set[str], args: argparse.Namespace
) -> dict[str, Any]:
    if args.limit <= 0:
        raise EngineError("--limit must be a positive integer")

    rows = conn.execute(
        "SELECT * FROM card_state ORDER BY last_answered_at DESC, question_id ASC"
    ).fetchall()
    active_rows = [r for r in rows if str(r["question_id"]) not in skipped_ids]
    limited = active_rows[: args.limit]
    total_attempts = conn.execute("SELECT COUNT(*) FROM attempt_log").fetchone()[0]

    items = [
        {
            "question_id": str(r["question_id"]),
            "domain": str(r["domain"]),
            "subskill": str(r["subskill"]),
            "last_chosen": r["last_chosen"],
            "last_score": r["last_score"],
            "reps": int(r["reps"]),
            "lapses": int(r["lapses"]),
            "near_miss_count": int(r["near_miss_count"]),
            "interval_days": int(r["interval_days"]),
            "due_at": str(r["due_at"]),
            "last_answered_at": r["last_answered_at"],
        }
        for r in limited
    ]
    return {
        "total_seen": len(active_rows),
        "total_attempts": int(total_attempts),
        "items": items,
    }


def cmd_stats(
    conn: sqlite3.Connection,
    all_by_id: dict[str, dict[str, Any]],
    skipped_ids: set[str],
) -> dict[str, Any]:
    attempts = [
        r
        for r in conn.execute("SELECT * FROM attempt_log ORDER BY id ASC").fetchall()
        if str(r["question_id"]) not in skipped_ids and str(r["question_id"]) in all_by_id
    ]
    card_rows = [
        r
        for r in conn.execute("SELECT * FROM card_state").fetchall()
        if str(r["question_id"]) not in skipped_ids
    ]

    twk_count = 0
    twk_correct = 0
    tkp_count = 0
    tkp_score_sum = 0

    sub_twk: dict[str, list[int]] = defaultdict(list)
    sub_tkp: dict[str, list[int]] = defaultdict(list)
    tag_stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [miss_count, total]

    for att in attempts:
        qid = str(att["question_id"])
        item = all_by_id[qid]
        sub = item["subskill"]
        if item["domain"] == "TWK":
            corr = int(att["is_correct"])
            twk_count += 1
            twk_correct += corr
            sub_twk[sub].append(corr)
            is_miss = (corr == 0) or (int(att["used_probe"]) == 1)
        else:
            sc = int(att["score"])
            tkp_count += 1
            tkp_score_sum += sc
            sub_tkp[sub].append(sc)
            is_miss = (sc <= 4) or (int(att["used_probe"]) == 1)

        for tag in item.get("trap_tags", []):
            tag_stats[tag][1] += 1
            if is_miss:
                tag_stats[tag][0] += 1

    per_subskill: dict[str, dict[str, Any]] = {}
    for sub in TWK_SUBSKILLS:
        vals = sub_twk.get(sub, [])
        corr = sum(vals)
        per_subskill[sub] = {
            "domain": "TWK",
            "attempts": len(vals),
            "correct": corr,
            "accuracy_pct": round((corr / len(vals)) * 100.0, 1) if vals else None,
        }
    for sub in TKP_SUBSKILLS:
        vals = sub_tkp.get(sub, [])
        p5 = sum(1 for v in vals if v == 5)
        p4 = sum(1 for v in vals if v == 4)
        per_subskill[sub] = {
            "domain": "TKP",
            "attempts": len(vals),
            "point_5_count": p5,
            "near_miss_count": p4,
            "avg_score": round(sum(vals) / len(vals), 2) if vals else None,
        }

    weakest_tags = []
    for tag, (misses, total) in tag_stats.items():
        if misses > 0 and total > 0:
            weakest_tags.append(
                {
                    "trap_tag": tag,
                    "miss_count": misses,
                    "attempts": total,
                    "miss_rate": round(misses / total, 3),
                }
            )
    weakest_tags.sort(key=lambda x: (-x["miss_count"], -x["miss_rate"], x["trap_tag"]))

    near_miss_total = sum(int(r["near_miss_count"]) for r in card_rows)
    cat_proj = _compute_cat_projection(twk_count, twk_correct, tkp_count, tkp_score_sum)

    return {
        "total_attempts": len(attempts),
        "total_cards_seen": len(card_rows),
        "near_miss_count": near_miss_total,
        "per_subskill": per_subskill,
        "weakest_trap_tags": weakest_tags[:3],
        "cat_bkn_projection": cat_proj,
    }


def cmd_reset(conn: sqlite3.Connection) -> dict[str, Any]:
    cards = int(conn.execute("SELECT COUNT(*) FROM card_state").fetchone()[0])
    attempts = int(conn.execute("SELECT COUNT(*) FROM attempt_log").fetchone()[0])
    conn.execute("DELETE FROM meta")
    conn.execute("DELETE FROM card_state")
    conn.execute("DELETE FROM attempt_log")
    conn.commit()
    return {
        "reset": True,
        "cleared_cards": cards,
        "cleared_attempts": attempts,
    }


def _build_parser() -> argparse.ArgumentParser:
    # Shared global options usable both before and after subcommand
    common_sub = argparse.ArgumentParser(add_help=False)
    common_sub.add_argument("--state", default=argparse.SUPPRESS, help="Path to SQLite state DB")
    common_sub.add_argument("--data-dir", default=argparse.SUPPRESS, help="Path to bank JSON dir")
    common_sub.add_argument("--corpus-dir", default=argparse.SUPPRESS, help="Path to corpus .md dir")
    common_sub.add_argument("--overrides", default=argparse.SUPPRESS, help="Path to overrides JSON")
    common_sub.add_argument("--now", default=argparse.SUPPRESS, help="ISO8601 test clock seam")

    parser = argparse.ArgumentParser(
        prog="quiz_engine.py",
        description="Deterministic SKD (TWK & TKP) Quiz Engine",
    )
    parser.add_argument("--state", default=None, help="Path to SQLite state DB")
    parser.add_argument("--data-dir", default=None, help="Path to bank JSON dir")
    parser.add_argument("--corpus-dir", default=None, help="Path to corpus .md dir")
    parser.add_argument("--overrides", default=None, help="Path to overrides JSON")
    parser.add_argument("--now", default=None, help="ISO8601 test clock seam")

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_start = subparsers.add_parser("start", parents=[common_sub], help="Start a new quiz session")
    p_start.add_argument(
        "--mode",
        choices=["twk", "tkp", "mix", "minimal-pair", "cat-timed", "weak-axis"],
        default="mix",
    )
    p_start.add_argument("--domain", choices=["twk", "tkp", "mix"], default="mix")
    p_start.add_argument("--source", choices=["all", "berasn", "fandiap", "dhedi"], default="all")
    p_start.add_argument("--target", type=int, default=None)
    p_start.add_argument("--subskill", default=None)
    p_start.add_argument("--full", action="store_true")

    p_next = subparsers.add_parser("next", parents=[common_sub], help="Select next question")
    p_next.add_argument("--subskill", default=None)
    p_next.add_argument("--source", choices=["all", "berasn", "fandiap", "dhedi"], default=None)
    p_next.add_argument("--seed", type=int, default=None)

    p_rec = subparsers.add_parser("record", parents=[common_sub], help="Record user answer")
    p_rec.add_argument("--id", required=True)
    p_rec.add_argument("--chosen", required=True)
    p_rec.add_argument("--used-probe", action="store_true")
    p_rec.add_argument("--was-review", action="store_true")
    p_rec.add_argument("--latency-sec", type=float, default=None)
    p_rec.add_argument("--full", action="store_true")

    p_lookup = subparsers.add_parser("lookup", parents=[common_sub], help="Lookup rationale & corpus")
    p_lookup.add_argument("--id", required=True)
    p_lookup.add_argument("--chosen", default=None)

    p_search = subparsers.add_parser("search", parents=[common_sub], help="Search local corpus .md")
    p_search.add_argument("query")
    p_search.add_argument("--domain", choices=["twk", "tkp"], default=None)
    p_search.add_argument("--limit", type=int, default=10)

    subparsers.add_parser("status", parents=[common_sub], help="Session & mastery status")

    p_hist = subparsers.add_parser("history", parents=[common_sub], help="Answered card history")
    p_hist.add_argument("--limit", type=int, default=20)

    subparsers.add_parser("stats", parents=[common_sub], help="Per-subskill stats & CAT projection")

    p_reset = subparsers.add_parser("reset", parents=[common_sub], help="Reset quiz state DB")
    p_reset.add_argument("--confirm", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    parser = _build_parser()
    try:
        args = parser.parse_args(raw_argv)
    except SystemExit as exc:
        return int(exc.code) if exc.code is not None else 2

    args.domain_explicit = any(
        tok == "--domain" or tok.startswith("--domain=") for tok in raw_argv
    )

    conn: sqlite3.Connection | None = None
    try:
        now = _parse_now(args.now)
        state_path = _resolve_state_path(args.state)
        conn = _connect_db(state_path)

        if args.command == "reset":
            result = cmd_reset(conn)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        data_dir = _resolve_data_dir(args.data_dir)
        corpus_dir = _resolve_corpus_base(args.corpus_dir)

        if args.command == "search":
            result = cmd_search(corpus_dir, data_dir, args)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0

        overrides = _resolve_overrides(args.overrides)
        active_items, all_by_id, skipped_ids = _load_bank(data_dir, overrides)

        if args.command == "start":
            result = cmd_start(conn, active_items, now, args)
        elif args.command == "next":
            result = cmd_next(conn, active_items, all_by_id, skipped_ids, now, args)
        elif args.command == "record":
            result = cmd_record(conn, all_by_id, skipped_ids, now, args)
        elif args.command == "lookup":
            result = cmd_lookup(all_by_id, corpus_dir, data_dir, args)
        elif args.command == "status":
            result = cmd_status(conn, active_items, skipped_ids, now)
        elif args.command == "history":
            result = cmd_history(conn, skipped_ids, args)
        elif args.command == "stats":
            result = cmd_stats(conn, all_by_id, skipped_ids)
        else:
            raise EngineError(f"Unsupported command: {args.command}")

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except EngineError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
