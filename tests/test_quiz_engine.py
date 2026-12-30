from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
ENGINE_PATH = REPO_ROOT / "src" / "quiz_engine.py"
REAL_DATA_DIR = REPO_ROOT / "bank_soal"

FORBIDDEN_NEXT_FIELDS = {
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


def run_cli(
    args: list[str],
    state_path: Path,
    *,
    now: str | None = "2026-12-29T10:00:00+00:00",
    data_dir: Path | None = None,
    corpus_dir: Path | None = None,
    overrides: Path | None = None,
    script_path: Path = ENGINE_PATH,
    expect_ok: bool = True,
) -> tuple[subprocess.CompletedProcess[str], dict]:
    cmd = [sys.executable, str(script_path), "--state", str(state_path)]
    if now is not None:
        cmd.extend(["--now", now])
    if data_dir is not None:
        cmd.extend(["--data-dir", str(data_dir)])
    if corpus_dir is not None:
        cmd.extend(["--corpus-dir", str(corpus_dir)])
    if overrides is not None:
        cmd.extend(["--overrides", str(overrides)])
    cmd.extend(args)

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if expect_ok:
        assert proc.returncode == 0, f"CLI failed ({proc.returncode}): {proc.stderr}\nCMD: {cmd}"
        payload = json.loads(proc.stdout)
        return proc, payload
    assert proc.returncode != 0
    return proc, {}


def _load_real_banks() -> tuple[dict[str, dict], dict[str, dict]]:
    twk = {q["id"]: q for q in json.loads((REAL_DATA_DIR / "bank_twk_v1.json").read_text(encoding="utf-8"))}
    tkp = {q["id"]: q for q in json.loads((REAL_DATA_DIR / "bank_tkp_v1.json").read_text(encoding="utf-8"))}
    return twk, tkp


def _best_tkp_key(q: dict) -> str:
    return next(k for k, v in q["scoring"]["scores"].items() if v == 5)


def _tkp_key_for_score(q: dict, target_score: int) -> str:
    return next(k for k, v in q["scoring"]["scores"].items() if v == target_score)


def _wrong_twk_key(q: dict) -> str:
    ck = q["scoring"]["correct_key"]
    return next(k for k in ("A", "B", "C", "D", "E") if k != ck)


def test_start_defaults_and_flags_after_subcommand(tmp_path: Path) -> None:
    state = tmp_path / "state.sqlite"
    _, res = run_cli(["start", "--mode", "twk"], state)
    assert res["mode"] == "twk"
    assert res["domain"] == "twk"
    assert res["source"] == "all"
    assert res["target"] == 10
    assert res["allow_probe"] is True
    assert res["always_full"] is False
    assert res["eligible_count"] == 484

    # Flags placed after subcommand work too
    proc = subprocess.run(
        [
            sys.executable,
            str(ENGINE_PATH),
            "start",
            "--mode",
            "minimal-pair",
            "--domain",
            "tkp",
            "--full",
            "--state",
            str(state),
            "--now",
            "2026-12-29T10:00:00+00:00",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    res_mp = json.loads(proc.stdout)
    assert res_mp["mode"] == "minimal-pair"
    assert res_mp["domain"] == "tkp"
    assert res_mp["target"] == 12
    assert res_mp["always_full"] is True
    assert res_mp["eligible_count"] == 24

    _, res_cat = run_cli(["start", "--mode", "cat-timed", "--target", "5"], state)
    assert res_cat["allow_probe"] is False
    assert res_cat["triage_sec"] == 45
    assert res_cat["target"] == 5

    # Conflicting mode & domain fails cleanly
    proc_bad, _ = run_cli(["start", "--mode", "twk", "--domain", "tkp"], state, expect_ok=False)
    assert "error" in proc_bad.stderr


def test_next_autostarts_mix_no_leaks_and_balanced_rotation(tmp_path: Path) -> None:
    state = tmp_path / "state.sqlite"
    twk_bank, tkp_bank = _load_real_banks()
    all_bank = {**twk_bank, **tkp_bank}

    # Calling next with no active session auto-starts mix (target=10)
    domains_seen: list[str] = []
    twk_subs: list[str] = []
    tkp_subs: list[str] = []

    for _ in range(10):
        _, nxt = run_cli(["next"], state)
        assert nxt["done"] is False
        assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nxt.keys()), f"Leaked fields: {FORBIDDEN_NEXT_FIELDS & nxt.keys()}"
        assert len(nxt["options"]) == 5
        assert all(opt.startswith(f"{k}. ") for k, opt in zip("ABCDE", nxt["options"]))

        qid = nxt["question_id"]
        domains_seen.append(nxt["domain"])
        if nxt["domain"] == "TWK":
            twk_subs.append(nxt["subskill"])
            ans = twk_bank[qid]["scoring"]["correct_key"]
        else:
            tkp_subs.append(nxt["subskill"])
            ans = _best_tkp_key(tkp_bank[qid])

        run_cli(["record", "--id", qid, "--chosen", ans], state)

    # Alternates TWK and TKP across 10 mix items (5 TWK, 5 TKP)
    assert domains_seen == ["TWK", "TKP"] * 5
    # Rotates through all 5 TWK pillars and 5 distinct TKP aspects
    assert twk_subs == ["TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-BIN", "TWK-PIL"]
    assert len(set(tkp_subs)) == 5

    # Next after reaching target=10 reports done: true with summary
    _, done = run_cli(["next"], state)
    assert done["done"] is True
    assert done["progress"] == {"answered": 10, "target": 10}
    assert done["next_due"] is not None
    assert done["session_summary"]["answered"] == 10
    assert len(all_bank) == 616


def test_seed_determinism_and_due_first_ordering(tmp_path: Path) -> None:
    state1 = tmp_path / "s1.sqlite"
    state2 = tmp_path / "s2.sqlite"

    run_cli(["start", "--mode", "twk", "--target", "5"], state1)
    run_cli(["start", "--mode", "twk", "--target", "5"], state2)

    _, q1 = run_cli(["next", "--seed", "42"], state1)
    _, q2 = run_cli(["next", "--seed", "42"], state2)
    assert q1["question_id"] == q2["question_id"]

    # Record two cards with different due dates, then advance --now past both
    t0 = datetime(2026, 12, 29, 10, 0, 0, tzinfo=timezone.utc)
    state_due = tmp_path / "due.sqlite"
    run_cli(["start", "--mode", "twk", "--target", "5"], state_due, now=t0.isoformat())

    # TWK-NAS-001 wrong -> due +10m (10:10)
    twk_bank, _ = _load_real_banks()
    run_cli(
        ["record", "--id", "TWK-NAS-001", "--chosen", _wrong_twk_key(twk_bank["TWK-NAS-001"])],
        state_due,
        now=t0.isoformat(),
    )
    # TWK-INT-001 correct at t0+20m -> due +1d (Dec 30 10:20)
    t_later = t0 + timedelta(minutes=20)
    run_cli(
        ["record", "--id", "TWK-INT-001", "--chosen", twk_bank["TWK-INT-001"]["scoring"]["correct_key"]],
        state_due,
        now=t_later.isoformat(),
    )

    # Start a new session at Dec 31 -> both are due; oldest overdue (TWK-NAS-001) must come first!
    t_dec31 = t0 + timedelta(days=2)
    run_cli(["start", "--mode", "twk", "--target", "5"], state_due, now=t_dec31.isoformat())
    _, n1 = run_cli(["next"], state_due, now=t_dec31.isoformat())
    assert n1["question_id"] == "TWK-NAS-001"
    assert n1["is_review"] is True
    run_cli(
        ["record", "--id", "TWK-NAS-001", "--chosen", twk_bank["TWK-NAS-001"]["scoring"]["correct_key"]],
        state_due,
        now=t_dec31.isoformat(),
    )
    _, n2 = run_cli(["next"], state_due, now=t_dec31.isoformat())
    assert n2["question_id"] == "TWK-INT-001"
    assert n2["is_review"] is True


def test_twk_binary_srs_intervals_and_explanation_mode(tmp_path: Path) -> None:
    state = tmp_path / "twk_srs.sqlite"
    twk_bank, _ = _load_real_banks()
    qid = "TWK-NAS-001"
    ck = twk_bank[qid]["scoring"]["correct_key"]
    wk = _wrong_twk_key(twk_bank[qid])

    t = datetime(2026, 12, 29, 8, 0, 0, tzinfo=timezone.utc)
    run_cli(["start", "--mode", "twk", "--target", "10"], state, now=t.isoformat())

    # 1st attempt: wrong -> reps=0, lapses=1, +10m, full
    _, r0 = run_cli(["record", "--id", qid, "--chosen", wk], state, now=t.isoformat())
    assert r0["is_correct"] is False
    assert r0["score"] == 0
    assert r0["reps"] == 0
    assert r0["lapses"] == 1
    assert r0["was_review"] is False
    assert r0["explanation_mode"] == "full"
    assert r0["due_at"] == (t + timedelta(minutes=10)).isoformat()

    # Subsequent unaided correct steps: [1, 3, 7, 16, 35, 35] days
    expected_days = [1, 3, 7, 16, 35, 35]
    for step, days in enumerate(expected_days, start=1):
        t = t + timedelta(days=1)
        _, rec = run_cli(["record", "--id", qid, "--chosen", ck], state, now=t.isoformat())
        assert rec["was_review"] is True
        assert rec["reps"] == step
        assert rec["interval_days"] == days
        assert rec["due_at"] == (t + timedelta(days=days)).isoformat()
        assert rec["explanation_mode"] == "compact"

    # Using probe even when choosing correct key resets reps=0, +10m, full
    t = t + timedelta(days=40)
    _, r_probe = run_cli(["record", "--id", qid, "--chosen", ck, "--used-probe"], state, now=t.isoformat())
    assert r_probe["reps"] == 0
    assert r_probe["lapses"] == 2
    assert r_probe["srs_outcome"] == "lapse_or_probe"
    assert r_probe["explanation_mode"] == "full"
    assert r_probe["due_at"] == (t + timedelta(minutes=10)).isoformat()

    # --full flag forces explanation_mode="full" even on unaided review
    t = t + timedelta(minutes=15)
    _, r_full = run_cli(["record", "--id", qid, "--chosen", ck, "--full"], state, now=t.isoformat())
    assert r_full["was_review"] is True
    assert r_full["explanation_mode"] == "full"


def test_tkp_three_tier_srs_and_near_miss_4(tmp_path: Path) -> None:
    state = tmp_path / "tkp_srs.sqlite"
    _, tkp_bank = _load_real_banks()
    qid = "TKP-PP-001"
    q = tkp_bank[qid]
    k5 = _tkp_key_for_score(q, 5)
    k4 = _tkp_key_for_score(q, 4)
    k2 = _tkp_key_for_score(q, 2)

    t = datetime(2026, 12, 29, 9, 0, 0, tzinfo=timezone.utc)
    run_cli(["start", "--mode", "tkp", "--target", "10"], state, now=t.isoformat())

    # Tier 1: Poin 5 -> reps=1 (+1d), reps=2 (+3d)
    _, r1 = run_cli(["record", "--id", qid, "--chosen", k5], state, now=t.isoformat())
    assert r1["score"] == 5
    assert r1["reps"] == 1
    assert r1["interval_days"] == 1
    assert r1["explanation_mode"] == "full"  # first time

    t = t + timedelta(days=1)
    _, r2 = run_cli(["record", "--id", qid, "--chosen", k5], state, now=t.isoformat())
    assert r2["reps"] == 2
    assert r2["interval_days"] == 3
    assert r2["explanation_mode"] == "compact"

    # Tier 2: Poin 4 -> reps UNCHANGED (stays 2!), near_miss_count += 1, +1d, full, diff included
    t = t + timedelta(days=3)
    _, r_nm = run_cli(["record", "--id", qid, "--chosen", k4], state, now=t.isoformat())
    assert r_nm["score"] == 4
    assert r_nm["srs_outcome"] == "near_miss_4"
    assert r_nm["reps"] == 2
    assert r_nm["near_miss_count"] == 1
    assert r_nm["interval_days"] == 1
    assert r_nm["due_at"] == (t + timedelta(days=1)).isoformat()
    assert r_nm["explanation_mode"] == "full"
    assert r_nm["point_5_vs_4_diff"] == q["rationale"]["point_5_vs_4_diff"]
    assert r_nm["discriminator_axis"] == q["discriminator_axis"]

    # Tier 3a: Poin 1-3 -> reps=0, lapses=1, +10m
    t = t + timedelta(days=1)
    _, r_low = run_cli(["record", "--id", qid, "--chosen", k2], state, now=t.isoformat())
    assert r_low["score"] == 2
    assert r_low["reps"] == 0
    assert r_low["lapses"] == 1
    assert r_low["srs_outcome"] == "lapse_or_probe"
    assert r_low["due_at"] == (t + timedelta(minutes=10)).isoformat()

    # Tier 3b: Poin 5 WITH --used-probe -> treated as lapse_or_probe (+10m, reps=0)
    t = t + timedelta(minutes=15)
    _, r_probe = run_cli(["record", "--id", qid, "--chosen", k5, "--used-probe"], state, now=t.isoformat())
    assert r_probe["reps"] == 0
    assert r_probe["lapses"] == 2
    assert r_probe["srs_outcome"] == "lapse_or_probe"
    assert r_probe["explanation_mode"] == "full"


def test_minimal_pair_sequential_no_leak_and_pair_comparison(tmp_path: Path) -> None:
    state = tmp_path / "mp.sqlite"
    twk_bank, tkp_bank = _load_real_banks()
    all_bank = {**twk_bank, **tkp_bank}

    _, st = run_cli(["start", "--mode", "minimal-pair", "--domain", "twk", "--subskill", "TWK-NAS", "--target", "4"], state)
    assert st["eligible_count"] == 6  # 3 pairs in TWK-NAS

    # Pair 1: sibling 1
    _, n1 = run_cli(["next"], state)
    assert n1["pair_status"] == "first"
    assert n1["pair_id"] is not None
    assert "pair_variable" not in n1
    assert "pair_comparison" not in n1

    q1_id = n1["question_id"]
    _, rec1 = run_cli(["record", "--id", q1_id, "--chosen", all_bank[q1_id]["scoring"]["correct_key"]], state)
    assert "pair_comparison" not in rec1

    # Pair 1: sibling 2 MUST share the exact same pair_id
    _, n2 = run_cli(["next"], state)
    assert n2["pair_status"] == "second"
    assert n2["pair_id"] == n1["pair_id"]
    assert n2["question_id"] != q1_id
    assert "pair_variable" not in n2
    assert "pair_comparison" not in n2

    q2_id = n2["question_id"]
    _, rec2 = run_cli(["record", "--id", q2_id, "--chosen", all_bank[q2_id]["scoring"]["correct_key"]], state)
    assert "pair_comparison" in rec2
    pc = rec2["pair_comparison"]
    assert pc["pair_id"] == n1["pair_id"]
    assert pc["pair_variable"] == all_bank[q1_id]["pair_variable"]
    assert {s["question_id"] for s in pc["siblings"]} == {q1_id, q2_id}


def test_cat_timed_over_triage_and_zero_division_safety(tmp_path: Path) -> None:
    state = tmp_path / "cat.sqlite"
    twk_bank, tkp_bank = _load_real_banks()

    # TWK-only cat-timed session -> tkp projection must be null (no ZeroDivisionError)
    run_cli(["start", "--mode", "cat-timed", "--domain", "twk", "--target", "2"], state)
    _, n1 = run_cli(["next"], state)
    assert n1["allow_probe"] is False
    assert n1["triage_sec"] == 45
    q1 = twk_bank[n1["question_id"]]
    _, r1 = run_cli(
        ["record", "--id", q1["id"], "--chosen", q1["scoring"]["correct_key"], "--latency-sec", "52.5"],
        state,
    )
    assert r1["over_triage"] is True
    assert r1["session_complete"] is False

    _, n2 = run_cli(["next"], state)
    q2 = twk_bank[n2["question_id"]]
    _, r2 = run_cli(
        ["record", "--id", q2["id"], "--chosen", _wrong_twk_key(q2), "--latency-sec", "45"],
        state,
    )
    assert r2["over_triage"] is False
    assert r2["session_complete"] is True
    proj = r2["session_summary"]["cat_bkn_projection"]
    assert proj["twk"]["count"] == 2
    assert proj["twk"]["projected_score"] == 75.0
    assert proj["twk"]["passed"] is True
    assert proj["tkp"]["count"] == 0
    assert proj["tkp"]["projected_score"] is None
    assert proj["tkp"]["passed"] is None
    assert r2["session_summary"]["over_triage_count"] == 1

    # Fresh DB with TKP-only -> twk projection must be null
    state_tkp = tmp_path / "cat_tkp.sqlite"
    run_cli(["start", "--mode", "cat-timed", "--domain", "tkp", "--target", "1"], state_tkp)
    _, nt = run_cli(["next"], state_tkp)
    qt = tkp_bank[nt["question_id"]]
    _, rt = run_cli(
        ["record", "--id", qt["id"], "--chosen", _tkp_key_for_score(qt, 4), "--latency-sec", "30"],
        state_tkp,
    )
    proj_tkp = rt["session_summary"]["cat_bkn_projection"]
    assert proj_tkp["twk"]["count"] == 0
    assert proj_tkp["twk"]["projected_score"] is None
    assert proj_tkp["tkp"]["count"] == 1
    assert proj_tkp["tkp"]["projected_score"] == 180.0
    assert proj_tkp["tkp"]["passed"] is True


def test_weak_axis_targeting_stats_history_status_and_reset(tmp_path: Path) -> None:
    state = tmp_path / "weak.sqlite"
    twk_bank, tkp_bank = _load_real_banks()

    # Empty DB stats: null projections, 0 counts
    _, empty_stats = run_cli(["stats"], state)
    assert empty_stats["total_attempts"] == 0
    assert empty_stats["cat_bkn_projection"]["twk"]["projected_score"] is None
    assert empty_stats["cat_bkn_projection"]["tkp"]["projected_score"] is None
    assert empty_stats["weakest_trap_tags"] == []

    # Cold start in weak-axis works cleanly
    run_cli(["start", "--mode", "weak-axis", "--domain", "twk", "--target", "3"], state)
    _, cold_q = run_cli(["next"], state)
    assert cold_q["done"] is False

    # Seed mistakes concentrated in TWK-PIL
    pil_items = [q for q in twk_bank.values() if q["subskill"] == "TWK-PIL"][:2]
    for it in pil_items:
        run_cli(["record", "--id", it["id"], "--chosen", _wrong_twk_key(it)], state)

    # Seed 1 correct in TWK-NAS and 1 TKP near-miss
    nas_item = next(q for q in twk_bank.values() if q["subskill"] == "TWK-NAS")
    run_cli(["record", "--id", nas_item["id"], "--chosen", nas_item["scoring"]["correct_key"]], state)
    tkp_item = tkp_bank["TKP-PP-001"]
    run_cli(["record", "--id", tkp_item["id"], "--chosen", _tkp_key_for_score(tkp_item, 4)], state)

    # Weak-axis TWK session should now prioritize TWK-PIL (the weakest subskill)
    run_cli(["start", "--mode", "weak-axis", "--domain", "twk", "--target", "2"], state)
    _, weak_next = run_cli(["next"], state)
    assert weak_next["subskill"] == "TWK-PIL"

    # Stats check: top 3 trap_tags, near_miss_count, per_subskill, projections
    _, st = run_cli(["stats"], state)
    assert st["near_miss_count"] == 1
    assert 1 <= len(st["weakest_trap_tags"]) <= 3
    assert st["per_subskill"]["TWK-PIL"]["accuracy_pct"] == 0.0
    assert st["per_subskill"]["TWK-NAS"]["accuracy_pct"] == 100.0
    assert st["per_subskill"]["TKP-PP"]["avg_score"] == 4.0

    # Status & History check
    _, status = run_cli(["status"], state)
    assert status["bank_counts"]["total"] == 616
    assert status["active_session"]["mode"] == "weak-axis"
    assert status["active_session"]["source"] == "all"

    _, hist = run_cli(["history", "--limit", "2"], state)
    assert len(hist["items"]) == 2
    assert hist["total_seen"] == 4
    assert {"question_id", "last_score", "reps", "near_miss_count", "due_at"} <= hist["items"][0].keys()

    # Reset works both without --confirm and with --confirm
    _, rst1 = run_cli(["reset"], state)
    assert rst1["reset"] is True
    assert rst1["cleared_cards"] == 4
    assert rst1["cleared_attempts"] == 4

    _, after_rst = run_cli(["history"], state)
    assert after_rst["total_seen"] == 0

    run_cli(["record", "--id", nas_item["id"], "--chosen", nas_item["scoring"]["correct_key"]], state)
    _, rst2 = run_cli(["reset", "--confirm"], state)
    assert rst2["reset"] is True
    assert rst2["cleared_cards"] == 1


def test_lookup_and_search_corpus_excerpts(tmp_path: Path) -> None:
    state = tmp_path / "corpus.sqlite"

    # TWK lookup with --chosen
    _, lk_twk = run_cli(["lookup", "--id", "TWK-NAS-001", "--chosen", "A"], state)
    assert lk_twk["correct_key"] == "B"
    assert lk_twk["chosen"] == "A"
    assert lk_twk["chosen_is_correct"] is False
    assert lk_twk["pair_comparison"]["pair_id"] == "MP-TWK-NAS-01"
    assert len(lk_twk["excerpts"]) >= 1
    assert any(ex["source_file"] == "twk_skd_cpns_berasn/02_NASIONALISME.md" for ex in lk_twk["excerpts"])
    assert all(ex["line_start"] <= ex["line_end"] and ex["snippet"] for ex in lk_twk["excerpts"])

    # TKP lookup
    _, lk_tkp = run_cli(["lookup", "--id", "TKP-PP-003"], state)
    assert lk_tkp["point_5_key"] == "C"
    assert len(lk_tkp["excerpts"]) >= 1
    assert any(ex["source_file"] == "tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md" for ex in lk_tkp["excerpts"])

    # TKP berASN lookup returns verbatim excerpts from bank_soal_dan_materi_tkp_berasn/
    _, lk_tkp_ba = run_cli(["lookup", "--id", "TKP-SB-101"], state)
    assert lk_tkp_ba["point_5_key"] in ("A", "B", "C", "D", "E")
    assert any(
        ex["source_file"] == "bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"
        and ex["match_type"] == "citation"
        and ex["snippet"]
        for ex in lk_tkp_ba["excerpts"]
    )

    # Search TWK & TKP
    _, sr_twk = run_cli(["search", "Linggarjati", "--domain", "twk", "--limit", "3"], state)
    assert len(sr_twk["results"]) >= 1
    top = sr_twk["results"][0]
    assert {"doc", "line_start", "line_end", "section_path", "snippet", "score"} <= top.keys()
    assert "linggarjati" in top["snippet"].lower()

    _, sr_tkp = run_cli(["search", "verifikasi", "--domain", "tkp", "--limit", "5"], state)
    assert len(sr_tkp["results"]) >= 1
    assert all(
        r["doc"].startswith(("tkp_skd_cpns_fandiap/", "bank_soal_dan_materi_tkp_berasn/"))
        for r in sr_tkp["results"]
    )

    # Search TKP also hits new bank_soal_dan_materi_tkp_berasn/ corpus
    for query in ("BerAKHLAK", "Employer Branding"):
        _, sr_ba = run_cli(["search", query, "--domain", "tkp", "--limit", "5"], state)
        assert len(sr_ba["results"]) >= 1
        assert any(r["doc"].startswith("bank_soal_dan_materi_tkp_berasn/") for r in sr_ba["results"])


def test_question_overrides_merge_skip_and_deployed_layout(tmp_path: Path) -> None:
    # Simulate deployed skill directory layout:
    # <skill>/scripts/quiz_engine.py, <skill>/data/bank_*.json, <skill>/references/question_overrides.json
    skill_dir = tmp_path / "skd-twk-tkp-drill"
    scripts_dir = skill_dir / "scripts"
    data_dir = skill_dir / "data"
    refs_dir = skill_dir / "references"
    scripts_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)
    refs_dir.mkdir(parents=True)

    deployed_engine = scripts_dir / "quiz_engine.py"
    shutil.copy2(ENGINE_PATH, deployed_engine)
    shutil.copy2(REAL_DATA_DIR / "bank_twk_v1.json", data_dir / "bank_twk_v1.json")
    shutil.copy2(REAL_DATA_DIR / "bank_tkp_v1.json", data_dir / "bank_tkp_v1.json")

    state = tmp_path / "deployed.sqlite"

    # Missing default references/question_overrides.json silently yields {}
    _, st_no_ov = run_cli(["status"], state, script_path=deployed_engine)
    assert st_no_ov["bank_counts"]["total"] == 616
    assert st_no_ov["bank_counts"]["skipped"] == 0

    # Missing explicit --overrides exits non-zero
    missing_ov = tmp_path / "does_not_exist.json"
    proc_missing, _ = run_cli(
        ["status"], state, script_path=deployed_engine, overrides=missing_ov, expect_ok=False
    )
    assert "error" in proc_missing.stderr

    # Write default overrides file with skip, reason, stem replacement, and shallow dict merges
    ov_payload = {
        "TWK-NAS-001": {
            "skip": True,
            "reason": "Sedang direvisi redaksi",
        },
        "TWK-INT-001": {
            "reason": "Perbaikan stem dan opsi A saja",
            "stem": "Stem revisi khusus pengujian override deterministik pada modul integritas.",
            "options": {
                "A": "Opsi A hasil override baru."
            },
            "scoring": {
                "correct_key": "A"
            },
            "rationale": {
                "key_reason": "Alasan baru hasil override.",
                "option_analysis": {
                    "A": "Analisis A baru."
                }
            }
        }
    }
    (refs_dir / "question_overrides.json").write_text(json.dumps(ov_payload), encoding="utf-8")

    # Skipped item excluded from bank_counts and minimal-pair selection (pair MP-TWK-NAS-01 incomplete)
    _, st_ov = run_cli(["status"], state, script_path=deployed_engine)
    assert st_ov["bank_counts"]["total"] == 615
    assert st_ov["bank_counts"]["skipped"] == 1

    # Record attempt on TWK-NAS-001 before skip shouldn't appear in stats when skipped,
    # and next in TWK-NAS minimal-pair should NOT serve TWK-NAS-001 or TWK-NAS-002
    run_cli(["start", "--mode", "minimal-pair", "--subskill", "TWK-NAS", "--target", "4"], state, script_path=deployed_engine)
    _, n_mp = run_cli(["next"], state, script_path=deployed_engine)
    assert n_mp["pair_id"] != "MP-TWK-NAS-01"

    # Lookup on TWK-INT-001 verifies stem replaced, "reason" ignored, B-E options & option_analysis preserved
    _, lk_ov = run_cli(["lookup", "--id", "TWK-INT-001"], state, script_path=deployed_engine)
    assert "reason" not in lk_ov
    assert lk_ov["stem"].startswith("Stem revisi khusus")
    assert lk_ov["options"]["A"] == "Opsi A hasil override baru."
    assert len(lk_ov["options"]["B"]) > 5
    assert lk_ov["correct_key"] == "A"
    assert lk_ov["rationale"]["key_reason"] == "Alasan baru hasil override."
    assert lk_ov["rationale"]["option_analysis"]["A"] == "Analisis A baru."
    assert len(lk_ov["rationale"]["option_analysis"]["B"]) > 5
    assert len(lk_ov["rationale"]["mnemonic"]) > 5


def test_env_seams_and_bank_exhaustion(tmp_path: Path) -> None:
    # Verify SKD_* environment variables and bank exhaustion behavior
    mini_data = tmp_path / "mini_data"
    mini_data.mkdir()
    twk_bank, tkp_bank = _load_real_banks()
    (mini_data / "bank_twk_v1.json").write_text(
        json.dumps([twk_bank["TWK-NAS-001"]], ensure_ascii=False), encoding="utf-8"
    )
    (mini_data / "bank_tkp_v1.json").write_text(
        json.dumps([tkp_bank["TKP-PP-001"]], ensure_ascii=False), encoding="utf-8"
    )

    ov_file = tmp_path / "env_ov.json"
    ov_file.write_text("{}", encoding="utf-8")
    state_file = tmp_path / "env_state.sqlite"

    env = os.environ.copy()
    env["SKD_STATE_PATH"] = str(state_file)
    env["SKD_DATA_DIR"] = str(mini_data)
    env["SKD_CORPUS_DIR"] = str(REPO_ROOT)
    env["SKD_OVERRIDES_PATH"] = str(ov_file)
    env["SKD_NOW"] = "2026-12-29T12:00:00+00:00"

    def _run(args: list[str]) -> dict:
        proc = subprocess.run(
            [sys.executable, str(ENGINE_PATH), *args],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(proc.stdout)

    st = _run(["start", "--mode", "mix", "--target", "10"])
    assert st["eligible_count"] == 2
    assert st["started_at"] == "2026-12-29T12:00:00+00:00"

    n1 = _run(["next"])
    assert n1["done"] is False
    _run(["record", "--id", n1["question_id"], "--chosen", "B"])

    n2 = _run(["next"])
    assert n2["done"] is False
    _run(["record", "--id", n2["question_id"], "--chosen", "A"])

    # Bank exhausted even though target=10 -> done: true
    n3 = _run(["next"])
    assert n3["done"] is True
    assert n3["progress"] == {"answered": 2, "target": 10}
    assert n3["next_due"] == "2026-12-30T12:00:00+00:00"
    assert state_file.is_file()


def test_search_and_lookup_multi_corpus_dhedi_and_nested(tmp_path: Path) -> None:
    state = tmp_path / "dhedi_corpus.sqlite"

    # Search hits bank_soal_twk_dhedi_ghazali/
    _, sr_dhedi = run_cli(["search", "Staatsfundamentalnorm", "--domain", "twk", "--limit", "5"], state)
    assert len(sr_dhedi["results"]) >= 1
    assert any(r["doc"].startswith("bank_soal_twk_dhedi_ghazali/") for r in sr_dhedi["results"])
    assert any("staatsfundamentalnorm" in r["snippet"].lower() for r in sr_dhedi["results"])

    # Recursive search hits nested 05_BANK_SOAL_PILAR_NEGARA/*.md
    _, sr_nested = run_cli(["search", "TWK-UUD-001", "--domain", "twk", "--limit", "5"], state)
    assert len(sr_nested["results"]) >= 1
    assert any(
        r["doc"] == "bank_soal_twk_dhedi_ghazali/05_BANK_SOAL_PILAR_NEGARA/05b_uud_1945.md"
        for r in sr_nested["results"]
    )

    # Lookup on DG- items returns verbatim excerpts from bank_soal_twk_dhedi_ghazali/
    _, lk_nas = run_cli(["lookup", "--id", "TWK-NAS-101"], state)
    assert lk_nas["question_id"] == "TWK-NAS-101"
    assert len(lk_nas["excerpts"]) >= 1
    assert any(
        ex["source_file"] == "bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"
        and ex["match_type"] == "citation"
        and ex["snippet"]
        for ex in lk_nas["excerpts"]
    )

    _, lk_pil = run_cli(["lookup", "--id", "TWK-PIL-101"], state)
    assert lk_pil["question_id"] == "TWK-PIL-101"
    assert len(lk_pil["excerpts"]) >= 1
    assert any(
        ex["source_file"] == "bank_soal_twk_dhedi_ghazali/05_BANK_SOAL_PILAR_NEGARA/05a_pancasila.md"
        and ex["match_type"] == "citation"
        and ex["snippet"]
        for ex in lk_pil["excerpts"]
    )

    # Deployed skill directory layout resolves data/bank_soal_twk_dhedi_ghazali/ cleanly
    skill_dir = tmp_path / "skill_pkg"
    scripts_dir = skill_dir / "scripts"
    data_dir = skill_dir / "data"
    scripts_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)
    deployed_engine = scripts_dir / "quiz_engine.py"
    shutil.copy2(ENGINE_PATH, deployed_engine)
    shutil.copy2(REAL_DATA_DIR / "bank_twk_v1.json", data_dir / "bank_twk_v1.json")
    shutil.copy2(REAL_DATA_DIR / "bank_tkp_v1.json", data_dir / "bank_tkp_v1.json")
    shutil.copytree(REPO_ROOT / "bank_soal_twk_dhedi_ghazali", data_dir / "bank_soal_twk_dhedi_ghazali")

    dep_state = tmp_path / "dep_corpus.sqlite"
    _, dep_sr = run_cli(
        ["search", "Staatsfundamentalnorm", "--domain", "twk", "--limit", "3"],
        dep_state,
        script_path=deployed_engine,
    )
    assert any(r["doc"].startswith("bank_soal_twk_dhedi_ghazali/") for r in dep_sr["results"])
    _, dep_lk = run_cli(["lookup", "--id", "TWK-PIL-101"], dep_state, script_path=deployed_engine)
    assert any(
        ex["source_file"] == "bank_soal_twk_dhedi_ghazali/05_BANK_SOAL_PILAR_NEGARA/05a_pancasila.md"
        for ex in dep_lk["excerpts"]
    )

    # Deployed skill layout also resolves data/bank_soal_dan_materi_tkp_berasn/ cleanly
    shutil.copytree(
        REPO_ROOT / "bank_soal_dan_materi_tkp_berasn",
        data_dir / "bank_soal_dan_materi_tkp_berasn",
    )
    _, dep_sr_tkp = run_cli(
        ["search", "Employer Branding", "--domain", "tkp", "--limit", "3"],
        dep_state,
        script_path=deployed_engine,
    )
    assert any(r["doc"].startswith("bank_soal_dan_materi_tkp_berasn/") for r in dep_sr_tkp["results"])
    _, dep_lk_tkp = run_cli(["lookup", "--id", "TKP-SB-101"], dep_state, script_path=deployed_engine)
    assert any(
        ex["source_file"] == "bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"
        for ex in dep_lk_tkp["excerpts"]
    )


def test_source_filtering_and_mix_balance(tmp_path: Path) -> None:
    twk_bank, tkp_bank = _load_real_banks()
    all_bank = {**twk_bank, **tkp_bank}

    # --source dhedi (409 TWK) & --source berasn (75 TWK, 150 mix)
    state_dhedi = tmp_path / "dhedi.sqlite"
    _, st_dhedi = run_cli(["start", "--mode", "twk", "--source", "dhedi", "--target", "5"], state_dhedi)
    assert st_dhedi["source"] == "dhedi"
    assert st_dhedi["eligible_count"] == 409

    _, st_dhedi_status = run_cli(["status"], state_dhedi)
    assert st_dhedi_status["active_session"]["source"] == "dhedi"

    for _ in range(5):
        _, nxt = run_cli(["next"], state_dhedi)
        assert nxt["done"] is False
        assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nxt.keys())
        item = twk_bank[nxt["question_id"]]
        assert str(item.get("seed_id") or "").startswith("DG-")
        run_cli(["record", "--id", item["id"], "--chosen", item["scoring"]["correct_key"]], state_dhedi)

    # --source berasn counts (75 TWK berASN + 57 TKP berASN = 132)
    state_berasn = tmp_path / "berasn.sqlite"
    _, st_b_twk = run_cli(["start", "--mode", "twk", "--source", "berasn"], state_berasn)
    assert st_b_twk["source"] == "berasn"
    assert st_b_twk["eligible_count"] == 75

    _, st_b_tkp = run_cli(["start", "--mode", "tkp", "--source", "berasn"], state_berasn)
    assert st_b_tkp["source"] == "berasn"
    assert st_b_tkp["eligible_count"] == 57

    _, st_b_mix = run_cli(["start", "--mode", "mix", "--source", "berasn"], state_berasn)
    assert st_b_mix["source"] == "berasn"
    assert st_b_mix["eligible_count"] == 132

    # --source fandiap: 75 TKP Fandi AP only
    _, st_f_tkp = run_cli(["start", "--mode", "tkp", "--source", "fandiap"], state_berasn)
    assert st_f_tkp["source"] == "fandiap"
    assert st_f_tkp["eligible_count"] == 75

    _, st_f_twk = run_cli(["start", "--mode", "twk", "--source", "fandiap"], state_berasn)
    assert st_f_twk["eligible_count"] == 0

    # --mode tkp --source dhedi yields 0 eligible items
    _, st_d_tkp = run_cli(["start", "--mode", "tkp", "--source", "dhedi"], state_berasn)
    assert st_d_tkp["eligible_count"] == 0
    _, done_d_tkp = run_cli(["next"], state_berasn)
    assert done_d_tkp["done"] is True

    # next --source dhedi overrides session source (without leaking forbidden keys)
    _, st_all = run_cli(["start", "--mode", "twk", "--source", "all", "--target", "3"], state_berasn)
    assert st_all["eligible_count"] == 484
    _, nxt_override = run_cli(["next", "--source", "dhedi"], state_berasn)
    assert nxt_override["done"] is False
    assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nxt_override.keys())
    assert str(twk_bank[nxt_override["question_id"]].get("seed_id") or "").startswith("DG-")

    # next --source berasn / fandiap return only items from the matching channel
    _, st_b_mix2 = run_cli(["start", "--mode", "mix", "--source", "berasn", "--target", "3"], state_berasn)
    for _ in range(3):
        _, nx = run_cli(["next"], state_berasn)
        assert nx["done"] is False
        assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nx.keys())
        item = all_bank[nx["question_id"]]
        seed_id = str(item.get("seed_id") or "")
        if item["domain"] == "TWK":
            assert seed_id.startswith("BA-") or "twk_skd_cpns_berasn" in str(item["grounding"]["source_files"])
        else:
            assert seed_id.startswith("BA-")
        run_cli(["record", "--id", item["id"], "--chosen", "A"], state_berasn)

    _, st_f_mix = run_cli(["start", "--mode", "mix", "--source", "fandiap", "--target", "2"], state_berasn)
    assert st_f_mix["eligible_count"] == 75
    for _ in range(2):
        _, nx = run_cli(["next"], state_berasn)
        assert nx["done"] is False
        assert nx["domain"] == "TKP"
        item = all_bank[nx["question_id"]]
        assert any(
            sf.startswith("tkp_skd_cpns_fandiap/")
            for sf in item["grounding"]["source_files"]
        )
        assert not str(item.get("seed_id") or "").startswith("BA-")
        run_cli(["record", "--id", item["id"], "--chosen", "A"], state_berasn)

    # mix alternation remains strictly TWK <-> TKP across 484 TWK vs 132 TKP
    state_mix = tmp_path / "mix_balance.sqlite"
    run_cli(["start", "--mode", "mix", "--target", "14"], state_mix)
    domains: list[str] = []
    for _ in range(14):
        _, nxt_m = run_cli(["next"], state_mix)
        assert nxt_m["done"] is False
        assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nxt_m.keys())
        qid = nxt_m["question_id"]
        domains.append(nxt_m["domain"])
        if nxt_m["domain"] == "TWK":
            ans = all_bank[qid]["scoring"]["correct_key"]
        else:
            ans = _best_tkp_key(all_bank[qid])
        run_cli(["record", "--id", qid, "--chosen", ans], state_mix)
    assert domains == ["TWK", "TKP"] * 7


def test_legacy_sqlite_session_without_source_compat(tmp_path: Path) -> None:
    state = tmp_path / "legacy.sqlite"
    run_cli(["start", "--mode", "twk", "--target", "5"], state)
    run_cli(["record", "--id", "TWK-NAS-001", "--chosen", "B"], state)

    # Simulate v1.0 SQLite active_session JSON missing the "source" key
    conn = sqlite3.connect(str(state))
    row = conn.execute("SELECT value FROM meta WHERE key = 'active_session'").fetchone()
    assert row is not None
    legacy_session = json.loads(row[0])
    legacy_session.pop("source", None)
    conn.execute(
        "UPDATE meta SET value = ? WHERE key = 'active_session'",
        (json.dumps(legacy_session, ensure_ascii=False),),
    )
    conn.commit()
    conn.close()

    _, status = run_cli(["status"], state)
    assert status["active_session"]["source"] == "all"
    assert status["subskill_mastery"]["TWK-NAS"]["seen_items"] == 1

    _, nxt = run_cli(["next"], state)
    assert nxt["done"] is False
    assert FORBIDDEN_NEXT_FIELDS.isdisjoint(nxt.keys())
    assert nxt["question_id"] != "TWK-NAS-001"




def test_item_source_three_channel_classification() -> None:
    sys.path.insert(0, str(REPO_ROOT / "src"))
    import quiz_engine as qe

    assert qe._item_source({"seed_id": "DG-TWK-NAS-001", "grounding": {}}) == "dhedi"
    assert qe._item_source({"grounding": {"source_files": ["bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"]}}) == "dhedi"
    assert qe._item_source({"seed_id": "BA-TKP-SB-001", "grounding": {}}) == "berasn"
    assert qe._item_source({"grounding": {"source_files": ["twk_skd_cpns_berasn/02_NASIONALISME.md"]}}) == "berasn"
    assert qe._item_source({"grounding": {"source_files": ["bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"]}}) == "berasn"
    # Mixed berasn + fandiap playbook citation stays classified as berasn (seed BA-)
    assert qe._item_source({
        "seed_id": "BA-TKP-TIK-010",
        "grounding": {"source_files": [
            "bank_soal_dan_materi_tkp_berasn/05_TIK_TEKNOLOGI_INFORMASI.md",
            "tkp_skd_cpns_fandiap/09_PLAYBOOK_DISKRIMINATOR_OPSI_TKP.md",
        ]},
    }) == "berasn"
    assert qe._item_source({"grounding": {"source_files": ["tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md"]}}) == "fandiap"
    # Fallback for TKP v1 without source_files -> fandiap
    assert qe._item_source({"domain": "TKP", "grounding": {}}) == "fandiap"
    assert qe._item_source({"domain": "TWK", "grounding": {}}) == "berasn"

    # Verify all real bank items classify into expected counts
    twk_bank, tkp_bank = _load_real_banks()
    counts = {"berasn": 0, "fandiap": 0, "dhedi": 0}
    for item in list(twk_bank.values()) + list(tkp_bank.values()):
        counts[qe._item_source(item)] += 1
    assert counts == {"berasn": 132, "fandiap": 75, "dhedi": 409}
    assert qe._item_source(tkp_bank["TKP-PP-101"]) == "berasn"
    assert qe._item_source(tkp_bank["TKP-PP-001"]) == "fandiap"
    assert qe._item_source(twk_bank["TWK-NAS-101"]) == "dhedi"
    assert qe._item_source(twk_bank["TWK-NAS-001"]) == "berasn"
