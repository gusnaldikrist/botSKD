import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

import {
  createEmptyState,
  startSession,
  selectNextQuestion,
  shouldOfferProbe,
  buildProbeHint,
  recordAnswer,
  computeStatus,
  computeStats,
  getHistory,
  getSelectionSummary,
  getItemSource,
  OPTION_KEYS,
  EngineError,
} from "../web/js/engine.js";
import {
  createStorage,
  exportProgress,
  validateImport,
  STATE_KEY,
  PREFS_KEY,
} from "../web/js/storage.js";

const HERE = fileURLToPath(new URL(".", import.meta.url));
const REPO = join(HERE, "..");
const BANK_DIR = join(REPO, "bank_soal");
const ENGINE_PY = join(REPO, "src", "quiz_engine.py");

const TWK_ITEMS = JSON.parse(readFileSync(join(BANK_DIR, "bank_twk_v1.json"), "utf8"));
const TKP_ITEMS = JSON.parse(readFileSync(join(BANK_DIR, "bank_tkp_v1.json"), "utf8"));
const BANK = [...TWK_ITEMS, ...TKP_ITEMS];
const BY_ID = new Map(BANK.map((item) => [item.id, item]));

const FORBIDDEN_NEXT_FIELDS = [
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
];

const T0 = "2026-12-29T10:00:00+00:00";

function addMinutesIso(iso, minutes) {
  const ms = new Date(iso).getTime() + minutes * 60000;
  return new Date(ms).toISOString().replace(".000Z", "+00:00");
}

function keyForScore(item, target) {
  return OPTION_KEYS.find((k) => Number(item.scoring.scores[k]) === target);
}

function wrongTwkKey(item) {
  const correct = item.scoring.correct_key;
  return OPTION_KEYS.find((k) => k !== correct);
}

function mockAdapter() {
  const data = new Map();
  return {
    getItem: (key) => (data.has(key) ? data.get(key) : null),
    setItem: (key, value) => data.set(key, String(value)),
    removeItem: (key) => data.delete(key),
    _data: data,
  };
}

test("validasi parameter konflik mode/domain/subskill/target", () => {
  const state = createEmptyState();
  assert.throws(
    () => startSession(state, BANK, { mode: "twk", domain: "tkp", domainExplicit: true }, T0),
    EngineError,
  );
  assert.throws(
    () => startSession(state, BANK, { mode: "tkp", domain: "twk", domainExplicit: true }, T0),
    EngineError,
  );
  assert.throws(
    () => startSession(state, BANK, { mode: "twk", subskill: "TKP-PP" }, T0),
    EngineError,
  );
  assert.throws(
    () => startSession(state, BANK, { subskill: "TWK-XXX" }, T0),
    EngineError,
  );
  assert.throws(
    () => startSession(state, BANK, { mode: "mix", target: 0 }, T0),
    EngineError,
  );
  assert.throws(() => selectNextQuestion(state, BANK, { subskill: "NOPE" }, T0), EngineError);
});

test("default start & eligible count 6 mode", () => {
  const state = createEmptyState();
  const st = startSession(state, BANK, { mode: "twk" }, T0);
  assert.equal(st.mode, "twk");
  assert.equal(st.domain, "twk");
  assert.equal(st.source, "all");
  assert.equal(st.target, 10);
  assert.equal(st.allow_probe, true);
  assert.equal(st.eligible_count, 484);
  assert.equal(st.started_at, T0);

  const st2 = startSession(state, BANK, { mode: "minimal-pair", domain: "twk", subskill: "TWK-NAS" }, T0);
  assert.equal(st2.target, 12);
  assert.equal(st2.eligible_count, 6);

  const st3 = startSession(state, BANK, { mode: "cat-timed", target: 5 }, T0);
  assert.equal(st3.allow_probe, false);
  assert.equal(st3.triage_sec, 45);
});

test("rotasi seimbang mix TWK/TKP dan round-robin subskill", () => {
  const state = createEmptyState();
  const domains = [];
  const twkSubs = [];
  const tkpSubs = [];
  for (let i = 0; i < 10; i += 1) {
    const next = selectNextQuestion(state, BANK, {}, T0);
    assert.equal(next.done, false);
    assert.equal(next.options.length, 5);
    for (const forbidden of FORBIDDEN_NEXT_FIELDS) {
      assert.equal(Object.hasOwn(next, forbidden), false, `bocor: ${forbidden}`);
    }
    const item = BY_ID.get(next.question_id);
    domains.push(next.domain);
    if (item.domain === "TWK") {
      twkSubs.push(item.subskill);
      recordAnswer(state, BANK, { questionId: item.id, chosen: item.scoring.correct_key }, T0);
    } else {
      tkpSubs.push(item.subskill);
      recordAnswer(state, BANK, { questionId: item.id, chosen: keyForScore(item, 5) }, T0);
    }
  }
  assert.deepEqual(domains, ["TWK", "TKP", "TWK", "TKP", "TWK", "TKP", "TWK", "TKP", "TWK", "TKP"]);
  assert.deepEqual(twkSubs, ["TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-BIN", "TWK-PIL"]);
  assert.equal(new Set(tkpSubs).size, 5);
  const done = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(done.done, true);
  assert.deepEqual(done.progress, { answered: 10, target: 10 });
  assert.ok(done.next_due);
  assert.equal(done.session_summary.answered, 10);
});

test("prioritas review overdue terlama sebelum kartu unseen", () => {
  const state = createEmptyState();
  const twkNas = BY_ID.get("TWK-NAS-001");
  const twkInt = BY_ID.get("TWK-INT-001");
  startSession(state, BANK, { mode: "twk", target: 5 }, T0);
  recordAnswer(
    state,
    BANK,
    { questionId: "TWK-NAS-001", chosen: wrongTwkKey(twkNas) },
    T0,
  );
  const tLater = addMinutesIso(T0, 20);
  recordAnswer(
    state,
    BANK,
    { questionId: "TWK-INT-001", chosen: twkInt.scoring.correct_key },
    tLater,
  );
  const tDec31 = addMinutesIso(T0, 2 * 24 * 60);
  startSession(state, BANK, { mode: "twk", target: 5 }, tDec31);
  const n1 = selectNextQuestion(state, BANK, {}, tDec31);
  assert.equal(n1.question_id, "TWK-NAS-001");
  assert.equal(n1.is_review, true);
  recordAnswer(
    state,
    BANK,
    { questionId: "TWK-NAS-001", chosen: twkNas.scoring.correct_key },
    tDec31,
  );
  const n2 = selectNextQuestion(state, BANK, {}, tDec31);
  assert.equal(n2.question_id, "TWK-INT-001");
  assert.equal(n2.is_review, true);
});

test("SRS TWK biner: progresi 1→3→7→16→35→35, reset 10 menit, compact/full", () => {
  const state = createEmptyState();
  const q = BY_ID.get("TWK-NAS-001");
  const ck = q.scoring.correct_key;
  const wk = wrongTwkKey(q);
  let t = new Date(T0);
  startSession(state, BANK, { mode: "twk", target: 10 }, t);

  const r0 = recordAnswer(state, BANK, { questionId: q.id, chosen: wk }, t);
  assert.equal(r0.is_correct, false);
  assert.equal(r0.score, 0);
  assert.equal(r0.reps, 0);
  assert.equal(r0.lapses, 1);
  assert.equal(r0.was_review, false);
  assert.equal(r0.explanation_mode, "full");
  assert.equal(r0.due_at, addMinutesIso(T0, 10));

  const expectedDays = [1, 3, 7, 16, 35, 35];
  for (let step = 1; step <= expectedDays.length; step += 1) {
    const days = expectedDays[step - 1];
    t = new Date(t.getTime() + 86400000);
    const rec = recordAnswer(state, BANK, { questionId: q.id, chosen: ck }, t);
    assert.equal(rec.was_review, true);
    assert.equal(rec.reps, step);
    assert.equal(rec.interval_days, days);
    assert.equal(rec.explanation_mode, "compact");
    assert.equal(rec.due_at, new Date(t.getTime() + days * 86400000).toISOString().replace(".000Z", "+00:00"));
  }

  t = new Date(t.getTime() + 40 * 86400000);
  const rProbe = recordAnswer(state, BANK, { questionId: q.id, chosen: ck, usedProbe: true }, t);
  assert.equal(rProbe.reps, 0);
  assert.equal(rProbe.lapses, 2);
  assert.equal(rProbe.srs_outcome, "lapse_or_probe");
  assert.equal(rProbe.explanation_mode, "full");
  assert.equal(rProbe.due_at, new Date(t.getTime() + 600000).toISOString().replace(".000Z", "+00:00"));

  t = new Date(t.getTime() + 15 * 60000);
  const rFull = recordAnswer(state, BANK, { questionId: q.id, chosen: ck, full: true }, t);
  assert.equal(rFull.was_review, true);
  assert.equal(rFull.explanation_mode, "full");
});

test("SRS TKP 3-tingkat: Poin 5, Poin 4 near-miss tanpa probe, Poin 1-3 reset", () => {
  const state = createEmptyState();
  const q = BY_ID.get("TKP-PP-001");
  const k5 = keyForScore(q, 5);
  const k4 = keyForScore(q, 4);
  const k2 = keyForScore(q, 2);
  let t = new Date(T0);
  startSession(state, BANK, { mode: "tkp", target: 10 }, t);

  const r1 = recordAnswer(state, BANK, { questionId: q.id, chosen: k5 }, t);
  assert.equal(r1.score, 5);
  assert.equal(r1.reps, 1);
  assert.equal(r1.interval_days, 1);
  assert.equal(r1.explanation_mode, "full");

  t = new Date(t.getTime() + 86400000);
  const r2 = recordAnswer(state, BANK, { questionId: q.id, chosen: k5 }, t);
  assert.equal(r2.reps, 2);
  assert.equal(r2.interval_days, 3);
  assert.equal(r2.explanation_mode, "compact");

  t = new Date(t.getTime() + 3 * 86400000);
  const rNear = recordAnswer(state, BANK, { questionId: q.id, chosen: k4 }, t);
  assert.equal(rNear.score, 4);
  assert.equal(rNear.srs_outcome, "near_miss_4");
  assert.equal(rNear.reps, 2);
  assert.equal(rNear.near_miss_count, 1);
  assert.equal(rNear.interval_days, 1);
  assert.equal(rNear.explanation_mode, "full");
  assert.equal(rNear.point_5_vs_4_diff, q.rationale.point_5_vs_4_diff);
  assert.equal(rNear.discriminator_axis, q.discriminator_axis);

  t = new Date(t.getTime() + 86400000);
  const rLow = recordAnswer(state, BANK, { questionId: q.id, chosen: k2 }, t);
  assert.equal(rLow.score, 2);
  assert.equal(rLow.reps, 0);
  assert.equal(rLow.lapses, 1);
  assert.equal(rLow.srs_outcome, "lapse_or_probe");
  assert.equal(rLow.due_at, new Date(t.getTime() + 600000).toISOString().replace(".000Z", "+00:00"));

  t = new Date(t.getTime() + 15 * 60000);
  const rProbe = recordAnswer(state, BANK, { questionId: q.id, chosen: k5, usedProbe: true }, t);
  assert.equal(rProbe.reps, 0);
  assert.equal(rProbe.lapses, 2);
  assert.equal(rProbe.srs_outcome, "lapse_or_probe");
  assert.equal(rProbe.explanation_mode, "full");
});

test("aturan pancingan: TWK salah & TKP 1-3 ditawarkan, TKP Poin 4 & CAT tidak", () => {
  const twk = BY_ID.get("TWK-NAS-001");
  const tkp = BY_ID.get("TKP-PP-001");
  assert.equal(shouldOfferProbe(twk, wrongTwkKey(twk), true, false), true);
  assert.equal(shouldOfferProbe(twk, twk.scoring.correct_key, true, false), false);
  assert.equal(shouldOfferProbe(twk, wrongTwkKey(twk), true, true), false);
  assert.equal(shouldOfferProbe(twk, wrongTwkKey(twk), false, false), false);
  assert.equal(shouldOfferProbe(tkp, keyForScore(tkp, 2), true, false), true);
  assert.equal(shouldOfferProbe(tkp, keyForScore(tkp, 3), true, false), true);
  assert.equal(shouldOfferProbe(tkp, keyForScore(tkp, 4), true, false), false);
  assert.equal(shouldOfferProbe(tkp, keyForScore(tkp, 5), true, false), false);
  assert.equal(shouldOfferProbe(tkp, keyForScore(tkp, 2), false, false), false);

  const hintTwk = buildProbeHint(twk);
  assert.equal(typeof hintTwk, "string");
  assert.ok(hintTwk.includes(twk.discriminator_axis));
  assert.ok(hintTwk.includes(twk.decision_tree_node));
  assert.ok(!hintTwk.includes(twk.scoring.correct_key + "."));
  const hintTkp = buildProbeHint(tkp);
  assert.ok(!hintTkp.includes(tkp.scoring.scores ? keyForScore(tkp, 5) + "." : ""));
});

test("mode minimal-pair: saudara berurutan dan pairComparison di saudara kedua", () => {
  const state = createEmptyState();
  const st = startSession(
    state,
    BANK,
    { mode: "minimal-pair", domain: "twk", subskill: "TWK-NAS", target: 4 },
    T0,
  );
  assert.equal(st.eligible_count, 6);

  const n1 = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(n1.pair_status, "first");
  assert.ok(n1.pair_id);
  assert.equal(Object.hasOwn(n1, "pair_variable"), false);
  assert.equal(Object.hasOwn(n1, "pair_comparison"), false);
  const q1 = BY_ID.get(n1.question_id);
  const rec1 = recordAnswer(state, BANK, { questionId: q1.id, chosen: q1.scoring.correct_key }, T0);
  assert.equal(Object.hasOwn(rec1, "pair_comparison"), false);

  const n2 = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(n2.pair_status, "second");
  assert.equal(n2.pair_id, n1.pair_id);
  assert.notEqual(n2.question_id, q1.id);
  assert.equal(Object.hasOwn(n2, "pair_variable"), false);
  const q2 = BY_ID.get(n2.question_id);
  const rec2 = recordAnswer(state, BANK, { questionId: q2.id, chosen: q2.scoring.correct_key }, T0);
  assert.ok(rec2.pair_comparison);
  assert.equal(rec2.pair_comparison.pair_id, n1.pair_id);
  assert.equal(rec2.pair_comparison.pair_variable, q1.pair_variable);
  assert.deepEqual(
    new Set(rec2.pair_comparison.siblings.map((s) => s.question_id)),
    new Set([q1.id, q2.id]),
  );
  assert.ok(rec2.pair_comparison.comparison_summary.includes(q1.pair_variable));
});

test("mode weak-axis memprioritaskan subskill terlemah dan kartu jatuh tempo bermasalah", () => {
  const state = createEmptyState();
  const pilItems = TWK_ITEMS.filter((q) => q.subskill === "TWK-PIL").slice(0, 2);
  for (const item of pilItems) {
    recordAnswer(state, BANK, { questionId: item.id, chosen: wrongTwkKey(item) }, T0);
  }
  const nasItem = TWK_ITEMS.find((q) => q.subskill === "TWK-NAS");
  recordAnswer(
    state,
    BANK,
    { questionId: nasItem.id, chosen: nasItem.scoring.correct_key },
    T0,
  );
  const tkpItem = BY_ID.get("TKP-PP-001");
  recordAnswer(state, BANK, { questionId: tkpItem.id, chosen: keyForScore(tkpItem, 4) }, T0);

  startSession(state, BANK, { mode: "weak-axis", domain: "twk", target: 2 }, T0);
  const weakNext = selectNextQuestion(state, BANK, {}, addMinutesIso(T0, 1));
  assert.equal(weakNext.subskill, "TWK-PIL");

  const coldState = createEmptyState();
  startSession(coldState, BANK, { mode: "weak-axis", domain: "twk", target: 3 }, T0);
  const cold = selectNextQuestion(coldState, BANK, {}, T0);
  assert.equal(cold.done, false);

  // Kartu jatuh tempo dengan lapse harus menang atas unseen biasa pada weak-axis.
  const dueState = createEmptyState();
  const first = TWK_ITEMS.find((q) => q.subskill === "TWK-PIL");
  recordAnswer(dueState, BANK, { questionId: first.id, chosen: wrongTwkKey(first) }, T0);
  const later = addMinutesIso(T0, 30);
  startSession(dueState, BANK, { mode: "weak-axis", domain: "twk", target: 5 }, later);
  const dueNext = selectNextQuestion(dueState, BANK, {}, later);
  assert.equal(dueNext.question_id, first.id);
  assert.equal(dueNext.is_review, true);
});

test("mode cat-timed: tanpa probe, over-triage >45 detik, proyeksi BKN aman zero-division", () => {
  const state = createEmptyState();
  startSession(state, BANK, { mode: "cat-timed", domain: "twk", target: 2 }, T0);
  const n1 = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(n1.allow_probe, false);
  assert.equal(n1.triage_sec, 45);
  const q1 = BY_ID.get(n1.question_id);
  const r1 = recordAnswer(
    state,
    BANK,
    { questionId: q1.id, chosen: q1.scoring.correct_key, latencySec: 52.5 },
    T0,
  );
  assert.equal(r1.over_triage, true);
  assert.equal(r1.session_complete, false);

  const n2 = selectNextQuestion(state, BANK, {}, T0);
  const q2 = BY_ID.get(n2.question_id);
  const r2 = recordAnswer(
    state,
    BANK,
    { questionId: q2.id, chosen: wrongTwkKey(q2), latencySec: 45 },
    T0,
  );
  assert.equal(r2.over_triage, false);
  assert.equal(r2.session_complete, true);
  const proj = r2.session_summary.cat_bkn_projection;
  assert.equal(proj.twk.count, 2);
  assert.equal(proj.twk.projected_score, 75.0);
  assert.equal(proj.twk.passed, true);
  assert.equal(proj.tkp.count, 0);
  assert.equal(proj.tkp.projected_score, null);
  assert.equal(proj.tkp.passed, null);
  assert.equal(r2.session_summary.over_triage_count, 1);

  const stateTkp = createEmptyState();
  startSession(stateTkp, BANK, { mode: "cat-timed", domain: "tkp", target: 1 }, T0);
  const nt = selectNextQuestion(stateTkp, BANK, {}, T0);
  const qt = BY_ID.get(nt.question_id);
  const rt = recordAnswer(
    stateTkp,
    BANK,
    { questionId: qt.id, chosen: keyForScore(qt, 4), latencySec: 30 },
    T0,
  );
  const projTkp = rt.session_summary.cat_bkn_projection;
  assert.equal(projTkp.twk.count, 0);
  assert.equal(projTkp.twk.projected_score, null);
  assert.equal(projTkp.tkp.count, 1);
  assert.equal(projTkp.tkp.projected_score, 180.0);
  assert.equal(projTkp.tkp.passed, true);
});

test("computeStatus, computeStats, dan getHistory konsisten dengan state", () => {
  const state = createEmptyState();
  const emptyStats = computeStats(state, BANK);
  assert.equal(emptyStats.total_attempts, 0);
  assert.equal(emptyStats.cat_bkn_projection.twk.projected_score, null);

  const pilItems = TWK_ITEMS.filter((q) => q.subskill === "TWK-PIL").slice(0, 2);
  for (const item of pilItems) {
    recordAnswer(state, BANK, { questionId: item.id, chosen: wrongTwkKey(item) }, T0);
  }
  const nasItem = TWK_ITEMS.find((q) => q.subskill === "TWK-NAS");
  recordAnswer(state, BANK, { questionId: nasItem.id, chosen: nasItem.scoring.correct_key }, T0);
  const tkpItem = BY_ID.get("TKP-PP-001");
  recordAnswer(state, BANK, { questionId: tkpItem.id, chosen: keyForScore(tkpItem, 4) }, T0);

  const stats = computeStats(state, BANK);
  assert.equal(stats.near_miss_count, 1);
  assert.ok(stats.weakest_trap_tags.length >= 1 && stats.weakest_trap_tags.length <= 3);
  assert.equal(stats.per_subskill["TWK-PIL"].accuracy_pct, 0.0);
  assert.equal(stats.per_subskill["TWK-NAS"].accuracy_pct, 100.0);
  assert.equal(stats.per_subskill["TKP-PP"].avg_score, 4.0);

  startSession(state, BANK, { mode: "weak-axis", domain: "twk", target: 2 }, T0);
  const status = computeStatus(state, BANK, T0);
  assert.equal(status.bank_counts.total, 616);
  assert.equal(status.bank_counts.twk, 484);
  assert.equal(status.bank_counts.tkp, 132);
  assert.equal(status.active_session.mode, "weak-axis");
  assert.equal(status.active_session.source, "all");
  assert.equal(status.subskill_mastery["TWK-NAS"].mastered_items, 0);
  assert.equal(status.subskill_mastery["TKP-PP"].seen_items, 1);

  const hist = getHistory(state, 2);
  assert.equal(hist.items.length, 2);
  assert.equal(hist.total_seen, 4);
  for (const key of ["question_id", "last_score", "reps", "near_miss_count", "due_at"]) {
    assert.ok(Object.hasOwn(hist.items[0], key));
  }
  assert.throws(() => getHistory(state, 0), EngineError);
});

test("tidak memutasi objek bank dan clock selalu bisa diinjeksi", () => {
  const bankSnapshot = JSON.stringify(BANK);
  const state = createEmptyState();
  startSession(state, BANK, { mode: "mix", target: 3 }, "2026-12-29T08:00:00+00:00");
  for (let i = 0; i < 3; i += 1) {
    const n = selectNextQuestion(state, BANK, {}, `2026-12-29T08:0${i}:00+00:00`);
    const item = BY_ID.get(n.question_id);
    const chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 5);
    recordAnswer(state, BANK, { questionId: item.id, chosen }, `2026-12-29T08:0${i}:30+00:00`);
  }
  assert.equal(JSON.stringify(BANK), bankSnapshot);
  assert.ok(state.attemptLog[0].answered_at.startsWith("2026-12-29T08:00:30"));
});

test("golden parity: skenario campuran JS vs Python engine (0 selisih)", () => {
  const tmp = mkdtempSync(join(tmpdir(), "botskd-parity-"));
  const statePath = join(tmp, "state.sqlite");
  try {
    const py = (args, now) => {
      const proc = spawnSync(
        "python3",
        [ENGINE_PY, "--state", statePath, "--now", now, "--data-dir", BANK_DIR, ...args],
        { encoding: "utf8" },
      );
      assert.equal(proc.status, 0, `Python gagal: ${proc.stderr}`);
      return JSON.parse(proc.stdout);
    };

    const jsState = createEmptyState();
    const t0 = T0;
    const pyStart = py(["start", "--mode", "mix", "--target", "6"], t0);
    const jsStart = startSession(jsState, BANK, { mode: "mix", target: 6 }, t0);
    assert.equal(jsStart.session_id, pyStart.session_id);
    assert.equal(jsStart.eligible_count, pyStart.eligible_count);

    const compareRecordFields = [
      "question_id",
      "status",
      "srs_outcome",
      "chosen",
      "score",
      "is_correct",
      "used_probe",
      "was_review",
      "reps",
      "lapses",
      "near_miss_count",
      "interval_days",
      "due_at",
      "explanation_mode",
      "over_triage",
      "session_progress",
      "session_complete",
    ];

    for (let turn = 0; turn < 6; turn += 1) {
      const now = addMinutesIso(t0, turn * 3);
      const pyNext = py(["next"], now);
      const jsNext = selectNextQuestion(jsState, BANK, {}, now);
      assert.equal(jsNext.question_id, pyNext.question_id, `qid beda di turn ${turn}`);
      assert.equal(jsNext.is_review, pyNext.is_review);
      assert.equal(jsNext.allow_probe, pyNext.allow_probe);
      assert.deepEqual(jsNext.session_progress, pyNext.session_progress);

      const item = BY_ID.get(pyNext.question_id);
      let chosen;
      let usedProbe = false;
      if (turn === 0) {
        chosen = item.domain === "TWK" ? wrongTwkKey(item) : keyForScore(item, 2);
      } else if (turn === 1) {
        chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 5);
      } else if (turn === 2) {
        chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 5);
      } else if (turn === 3) {
        chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 4);
      } else if (turn === 4) {
        chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 5);
        usedProbe = true;
      } else {
        chosen = item.domain === "TWK" ? item.scoring.correct_key : keyForScore(item, 5);
      }
      const latency = String(10 + turn * 5.5);
      const pyArgs = ["record", "--id", item.id, "--chosen", chosen, "--latency-sec", latency];
      if (usedProbe) pyArgs.push("--used-probe");
      const pyRec = py(pyArgs, now);
      const jsRec = recordAnswer(
        jsState,
        BANK,
        { questionId: item.id, chosen, usedProbe, latencySec: Number(latency) },
        now,
      );
      for (const field of compareRecordFields) {
        assert.deepEqual(
          jsRec[field],
          pyRec[field],
          `field ${field} beda di turn ${turn}: js=${JSON.stringify(jsRec[field])} py=${JSON.stringify(pyRec[field])}`,
        );
      }
      if (pyRec.session_complete) {
        assert.deepEqual(jsRec.session_summary.cat_bkn_projection, pyRec.session_summary.cat_bkn_projection);
        assert.equal(jsRec.session_summary.over_triage_count, pyRec.session_summary.over_triage_count);
        assert.equal(jsRec.session_summary.avg_latency_sec, pyRec.session_summary.avg_latency_sec);
      }
    }

    const endNow = addMinutesIso(t0, 30);
    const pyDone = py(["next"], endNow);
    const jsDone = selectNextQuestion(jsState, BANK, {}, endNow);
    assert.equal(jsDone.done, true);
    assert.equal(pyDone.done, true);
    assert.equal(jsDone.next_due, pyDone.next_due);
    assert.deepEqual(jsDone.session_summary, pyDone.session_summary);

    const pyStats = py(["stats"], endNow);
    const jsStats = computeStats(jsState, BANK);
    assert.deepEqual(jsStats, pyStats);

    const pyStatus = py(["status"], endNow);
    const jsStatus = computeStatus(jsState, BANK, endNow);
    assert.deepEqual(jsStatus, pyStatus);

    const pyHistory = py(["history", "--limit", "20"], endNow);
    const jsHistory = getHistory(jsState, 20);
    assert.deepEqual(jsHistory, pyHistory);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("storage: round-trip state & prefs 100% identik", () => {
  const adapter = mockAdapter();
  const store = createStorage(adapter);
  const state = createEmptyState();
  startSession(state, BANK, { mode: "twk", target: 5 }, T0);
  recordAnswer(
    state,
    BANK,
    { questionId: "TWK-NAS-001", chosen: BY_ID.get("TWK-NAS-001").scoring.correct_key },
    T0,
  );
  state.activeSession.pending_probe = { questionId: "TWK-NAS-002", chosen: "A" };
  store.saveState(state);
  const loaded = store.loadState();
  assert.deepEqual(loaded, state);
  assert.equal(adapter._data.get(STATE_KEY).length > 0, true);

  store.savePrefs({ theme: "dark", fullExplanation: true });
  assert.deepEqual(store.loadPrefs(), { theme: "dark", fullExplanation: true });
  assert.ok(adapter._data.has(PREFS_KEY));
});

test("storage: JSON korup direset aman tanpa crash", () => {
  const adapter = mockAdapter();
  adapter.setItem(STATE_KEY, "{bukan json");
  const warnings = [];
  const store = createStorage(adapter, (code) => warnings.push(code));
  const loaded = store.loadState();
  assert.deepEqual(loaded, createEmptyState());
  assert.deepEqual(warnings, ["corrupt_state"]);

  adapter.setItem(STATE_KEY, JSON.stringify({ schema: "asing" }));
  const warnings2 = [];
  const store2 = createStorage(adapter, (code) => warnings2.push(code));
  assert.deepEqual(store2.loadState(), createEmptyState());
  assert.deepEqual(warnings2, ["corrupt_state"]);
});

test("storage: localStorage diblokir fallback ke memori, kuota penuh ditangani", () => {
  const blockedAdapter = {
    getItem: () => {
      throw new Error("blocked");
    },
    setItem: () => {
      throw new Error("blocked");
    },
    removeItem: () => {
      throw new Error("blocked");
    },
  };
  const warnings = [];
  const store = createStorage(blockedAdapter, (code) => warnings.push(code));
  assert.equal(store.isMemoryOnly(), true);
  assert.ok(warnings.includes("storage_unavailable"));
  const state = createEmptyState();
  state.sessionCounter = 3;
  const saved = store.saveState(state);
  assert.equal(saved.ok, true);
  assert.equal(store.loadState().sessionCounter, 3);

  const quotaAdapter = mockAdapter();
  const originalSet = quotaAdapter.setItem;
  let quotaWarnings = [];
  const quotaStore = createStorage(quotaAdapter, (code) => quotaWarnings.push(code));
  quotaAdapter.setItem = (key, value) => {
    const err = new Error("full");
    err.name = "QuotaExceededError";
    throw err;
  };
  const res = quotaStore.saveState(state);
  assert.equal(res.ok, false);
  assert.equal(res.warning, "quota_exceeded");
  assert.ok(quotaWarnings.includes("quota_exceeded"));
  quotaAdapter.setItem = originalSet;
});

test("storage: ekspor/impor JSON tervalidasi, file rusak tidak menimpa data", () => {
  const state = createEmptyState();
  startSession(state, BANK, { mode: "mix", target: 5 }, T0);
  recordAnswer(
    state,
    BANK,
    { questionId: "TWK-NAS-001", chosen: wrongTwkKey(BY_ID.get("TWK-NAS-001")) },
    T0,
  );
  const exported = exportProgress(state, new Date("2026-12-29T10:00:00+00:00"));
  assert.equal(exported.filename, "botskd-progres-2026-12-29.json");
  assert.equal(exported.schema_version, 1);
  assert.equal(exported.exported_at, "2026-12-29T10:00:00.000Z");
  const text = JSON.stringify(exported.payload);

  const ok = validateImport(text);
  assert.equal(ok.ok, true);
  assert.deepEqual(ok.state, state);

  const invalidCases = [
    "",
    "{rusak",
    JSON.stringify({ schema_version: 2, exported_at: "x", state }),
    JSON.stringify({ schema_version: 1, exported_at: "2026-12-29T10:00:00Z", state: { cardStates: null } }),
    JSON.stringify([1, 2, 3]),
    JSON.stringify(null),
  ];
  for (const bad of invalidCases) {
    const res = validateImport(bad);
    assert.equal(res.ok, false);
    assert.equal(typeof res.message, "string");
    assert.ok(res.message.length > 5);
  }
});

test("getSelectionSummary menyinkronkan mode, subskill diizinkan, dan jumlah soal/pasang", () => {
  const state = createEmptyState();

  const twk = getSelectionSummary(state, BANK, { mode: "twk", subskill: "TKP-PP" }, T0);
  assert.equal(twk.domain, "twk");
  assert.equal(twk.source, "all");
  assert.equal(twk.subskill, null);
  assert.equal(twk.allowed_subskills.length, 5);
  assert.equal(twk.eligible_count, 484);
  assert.equal(twk.default_target, 10);

  const tkp = getSelectionSummary(state, BANK, { mode: "tkp", subskill: "TWK-NAS" }, T0);
  assert.equal(tkp.domain, "tkp");
  assert.equal(tkp.source, "all");
  assert.equal(tkp.subskill, null);
  assert.equal(tkp.allowed_subskills.length, 6);
  assert.equal(tkp.eligible_count, 132);

  const mpAll = getSelectionSummary(state, BANK, { mode: "minimal-pair" }, T0);
  assert.equal(mpAll.pair_count, 24);
  assert.equal(mpAll.eligible_count, 48);
  assert.equal(mpAll.default_target, 12);

  const mpBin = getSelectionSummary(state, BANK, { mode: "minimal-pair", subskill: "TWK-BIN" }, T0);
  assert.equal(mpBin.subskill, "TWK-BIN");
  assert.equal(mpBin.pair_count, 1);
  assert.equal(mpBin.eligible_count, 2);
  assert.equal(mpBin.default_target, 2);
});

test("getItemSource, source filtering (all/berasn/fandiap/dhedi), dan DG-*/BA-* items", () => {
  assert.equal(getItemSource(BY_ID.get("TWK-NAS-001")), "berasn");
  assert.equal(getItemSource(BY_ID.get("TKP-PP-001")), "fandiap");
  assert.equal(getItemSource(BY_ID.get("TKP-SB-001")), "fandiap");
  assert.equal(getItemSource(BY_ID.get("TKP-SB-101")), "berasn");
  assert.equal(getItemSource(BY_ID.get("TKP-PP-101")), "berasn");
  assert.equal(getItemSource(BY_ID.get("TKP-TIK-102")), "berasn");
  const dgNas = BY_ID.get("TWK-NAS-101");
  assert.ok(dgNas, "TWK-NAS-101 harus ada di bank v2.0");
  assert.ok(String(dgNas.seed_id || "").startsWith("DG-"));
  assert.equal(getItemSource(dgNas), "dhedi");
  assert.equal(
    getItemSource({
      id: "TWK-SYN-999",
      seed_id: "CUSTOM-1",
      grounding: { source_files: ["bank_soal_twk_dhedi_ghazali/02_BANK_SOAL_NASIONALISME.md"] },
    }),
    "dhedi",
  );
  assert.equal(
    getItemSource({
      id: "TKP-SYN-998",
      domain: "TKP",
      seed_id: "CUSTOM-2",
      grounding: { source_files: ["bank_soal_dan_materi_tkp_berasn/04_SOSIAL_BUDAYA.md"] },
    }),
    "berasn",
  );
  assert.equal(
    getItemSource({
      id: "TKP-SYN-997",
      domain: "TKP",
      seed_id: "BA-TKP-SYN-001",
      grounding: { source_files: [] },
    }),
    "berasn",
  );
  assert.equal(
    getItemSource({
      id: "TKP-SYN-996",
      domain: "TKP",
      seed_id: "TKP-MAT-999",
      grounding: { source_files: ["tkp_skd_cpns_fandiap/02_PELAYANAN_PUBLIK.md"] },
    }),
    "fandiap",
  );
  assert.equal(
    getItemSource({ id: "TKP-SYN-995", domain: "TKP", seed_id: "TKP-MAT-998", grounding: {} }),
    "fandiap",
  );

  const state = createEmptyState();
  // source = "all"
  assert.equal(getSelectionSummary(state, BANK, { mode: "mix", source: "all" }, T0).eligible_count, 616);
  assert.equal(getSelectionSummary(state, BANK, { mode: "twk", source: "all" }, T0).eligible_count, 484);
  assert.equal(getSelectionSummary(state, BANK, { mode: "tkp", source: "all" }, T0).eligible_count, 132);

  // source = "berasn" -> 132 total (75 TWK berASN v1.0 + 57 TKP berASN v2.1), 12 TWK minimal-pair
  assert.equal(getSelectionSummary(state, BANK, { mode: "mix", source: "berasn" }, T0).eligible_count, 132);
  assert.equal(getSelectionSummary(state, BANK, { mode: "twk", source: "berasn" }, T0).eligible_count, 75);
  assert.equal(getSelectionSummary(state, BANK, { mode: "tkp", source: "berasn" }, T0).eligible_count, 57);
  assert.equal(getSelectionSummary(state, BANK, { mode: "minimal-pair", source: "berasn" }, T0).eligible_count, 24);

  // source = "fandiap" -> 75 TKP, 0 TWK, 12 TKP minimal-pair
  assert.equal(getSelectionSummary(state, BANK, { mode: "mix", source: "fandiap" }, T0).eligible_count, 75);
  assert.equal(getSelectionSummary(state, BANK, { mode: "twk", source: "fandiap" }, T0).eligible_count, 0);
  assert.equal(getSelectionSummary(state, BANK, { mode: "tkp", source: "fandiap" }, T0).eligible_count, 75);
  assert.equal(getSelectionSummary(state, BANK, { mode: "minimal-pair", source: "fandiap" }, T0).eligible_count, 24);

  // source = "dhedi" -> 409 TWK, 0 TKP, 0 minimal-pair
  assert.equal(getSelectionSummary(state, BANK, { mode: "mix", source: "dhedi" }, T0).eligible_count, 409);
  assert.equal(getSelectionSummary(state, BANK, { mode: "twk", source: "dhedi" }, T0).eligible_count, 409);
  assert.equal(getSelectionSummary(state, BANK, { mode: "tkp", source: "dhedi" }, T0).eligible_count, 0);
  assert.equal(getSelectionSummary(state, BANK, { mode: "minimal-pair", source: "dhedi" }, T0).eligible_count, 0);

  // Invalid source -> EngineError
  assert.throws(() => getSelectionSummary(state, BANK, { mode: "twk", source: "invalid" }, T0), EngineError);
  assert.throws(() => startSession(state, BANK, { mode: "twk", source: "bkn" }, T0), EngineError);
  assert.throws(() => selectNextQuestion(state, BANK, { source: "nope" }, T0), EngineError);

  // Select BA-* item in TKP berasn mode without leaking forbidden keys
  const stBerasn = startSession(state, BANK, { mode: "tkp", source: "berasn", target: 3 }, T0);
  assert.equal(stBerasn.source, "berasn");
  assert.equal(stBerasn.eligible_count, 57);
  const qBerasn = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(qBerasn.done, false);
  assert.equal(qBerasn.domain, "TKP");
  assert.equal(getItemSource(BY_ID.get(qBerasn.question_id)), "berasn");
  for (const forbidden of FORBIDDEN_NEXT_FIELDS) {
    assert.equal(Object.hasOwn(qBerasn, forbidden), false, `bocor: ${forbidden}`);
  }

  // Select fandiap item in TKP fandiap mode
  const stFandiap = startSession(state, BANK, { mode: "tkp", source: "fandiap", target: 3 }, T0);
  assert.equal(stFandiap.source, "fandiap");
  assert.equal(stFandiap.eligible_count, 75);
  const qFandiap = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(qFandiap.done, false);
  assert.equal(qFandiap.domain, "TKP");
  assert.equal(getItemSource(BY_ID.get(qFandiap.question_id)), "fandiap");

  // Select DG-* item in dhedi mode without leaking forbidden keys
  const stDhedi = startSession(state, BANK, { mode: "twk", source: "dhedi", target: 3 }, T0);
  assert.equal(stDhedi.source, "dhedi");
  assert.equal(stDhedi.eligible_count, 409);

  const q1 = selectNextQuestion(state, BANK, {}, T0);
  assert.equal(q1.done, false);
  assert.equal(q1.question_id, "TWK-NAS-101");
  for (const forbidden of FORBIDDEN_NEXT_FIELDS) {
    assert.equal(Object.hasOwn(q1, forbidden), false, `bocor: ${forbidden}`);
  }
  const item1 = BY_ID.get(q1.question_id);
  assert.equal(getItemSource(item1), "dhedi");
  const rec1 = recordAnswer(state, BANK, { questionId: q1.question_id, chosen: item1.scoring.correct_key }, T0);
  assert.equal(rec1.is_correct, true);
  assert.equal(rec1.reps, 1);

  // Empty TKP under source=dhedi returns done=true safely
  const emptyState = createEmptyState();
  startSession(emptyState, BANK, { mode: "tkp", source: "dhedi", target: 5 }, T0);
  const doneEmpty = selectNextQuestion(emptyState, BANK, {}, T0);
  assert.equal(doneEmpty.done, true);
});

test("parity getItemSource Python↔JS untuk seluruh 616 soal", () => {
  const script = `
import json, sys
from pathlib import Path
repo = Path(${JSON.stringify(REPO)})
sys.path.insert(0, str(repo / "src"))
import quiz_engine as qe
bank_dir = repo / "bank_soal"
items = []
for name in ("bank_twk_v1.json", "bank_tkp_v1.json"):
    items.extend(json.loads((bank_dir / name).read_text(encoding="utf-8")))
print(json.dumps({item["id"]: qe._item_source(item) for item in items}))
`;
  const proc = spawnSync("python3", ["-c", script], { encoding: "utf8" });
  assert.equal(proc.status, 0, `Python gagal: ${proc.stderr}`);
  const pySources = JSON.parse(proc.stdout);
  assert.equal(Object.keys(pySources).length, 616);
  for (const item of BANK) {
    assert.equal(
      getItemSource(item),
      pySources[item.id],
      `sumber beda untuk ${item.id}: js=${getItemSource(item)} py=${pySources[item.id]}`,
    );
  }
});

test("storage & engine: kompatibilitas mundur state v1.0 (activeSession tanpa .source)", () => {
  const adapter = mockAdapter();
  const v1State = {
    cardStates: {
      "TWK-NAS-001": {
        question_id: "TWK-NAS-001",
        domain: "TWK",
        subskill: "TWK-NAS",
        reps: 1,
        lapses: 0,
        near_miss_count: 0,
        interval_days: 1,
        due_at: addMinutesIso(T0, 1440),
        last_chosen: BY_ID.get("TWK-NAS-001").scoring.correct_key,
        last_score: 5,
        last_answered_at: T0,
      },
      "TKP-PP-001": {
        question_id: "TKP-PP-001",
        domain: "TKP",
        subskill: "TKP-PP",
        reps: 1,
        lapses: 0,
        near_miss_count: 0,
        interval_days: 1,
        due_at: addMinutesIso(T0, 1440),
        last_chosen: keyForScore(BY_ID.get("TKP-PP-001"), 5),
        last_score: 5,
        last_answered_at: T0,
      },
    },
    attemptLog: [
      {
        id: 1,
        session_id: "S0001",
        question_id: "TWK-NAS-001",
        domain: "TWK",
        subskill: "TWK-NAS",
        mode: "mix",
        chosen: BY_ID.get("TWK-NAS-001").scoring.correct_key,
        is_correct: 1,
        score: 5,
        used_probe: 0,
        was_review: 0,
        latency_sec: 12.4,
        answered_at: T0,
      },
      {
        id: 2,
        session_id: "S0001",
        question_id: "TKP-PP-001",
        domain: "TKP",
        subskill: "TKP-PP",
        mode: "mix",
        chosen: keyForScore(BY_ID.get("TKP-PP-001"), 5),
        is_correct: 1,
        score: 5,
        used_probe: 0,
        was_review: 0,
        latency_sec: 18.0,
        answered_at: T0,
      },
    ],
    rotationCursor: { TWK_cursor: 1, TKP_cursor: 1, last_domain: "TKP" },
    activeSession: {
      session_id: "S0002",
      mode: "twk",
      domain: "twk",
      target: 5,
      subskill: null,
      always_full: false,
      allow_probe: true,
      started_at: T0,
      answered_ids: ["TWK-NAS-001"],
      active_pair: null,
      completed: false,
    },
    sessionCounter: 2,
  };
  adapter.setItem(STATE_KEY, JSON.stringify(v1State));

  const warnings = [];
  const store = createStorage(adapter, (code) => warnings.push(code));
  const loaded = store.loadState();
  assert.deepEqual(warnings, []);
  assert.equal(Object.keys(loaded.cardStates).length, 2);
  assert.equal(loaded.attemptLog.length, 2);
  assert.equal(Object.hasOwn(loaded.activeSession, "source"), false);

  const status = computeStatus(loaded, BANK, T0);
  assert.equal(status.bank_counts.total, 616);
  assert.equal(status.active_session.source, "all");
  assert.equal(status.active_session.answered, 1);

  const next = selectNextQuestion(loaded, BANK, {}, T0);
  assert.equal(next.done, false);
  const nextItem = BY_ID.get(next.question_id);
  const rec = recordAnswer(
    loaded,
    BANK,
    { questionId: nextItem.id, chosen: nextItem.scoring.correct_key },
    T0,
  );
  assert.equal(rec.is_correct, true);
  assert.equal(loaded.attemptLog.length, 3);
  assert.ok(loaded.cardStates["TWK-NAS-001"]);
  assert.ok(loaded.cardStates["TKP-PP-001"]);
});

test("golden parity v2.0: --source dhedi, DG-* items, status, record, & stats (0 selisih)", () => {
  const tmp = mkdtempSync(join(tmpdir(), "botskd-parity-v2-"));
  const statePath = join(tmp, "state.sqlite");
  try {
    const py = (args, now) => {
      const proc = spawnSync(
        "python3",
        [ENGINE_PY, "--state", statePath, "--now", now, "--data-dir", BANK_DIR, ...args],
        { encoding: "utf8" },
      );
      assert.equal(proc.status, 0, `Python gagal: ${proc.stderr}`);
      return JSON.parse(proc.stdout);
    };

    const jsState = createEmptyState();
    const t0 = T0;
    const pyStart = py(["start", "--mode", "twk", "--source", "dhedi", "--target", "6"], t0);
    const jsStart = startSession(jsState, BANK, { mode: "twk", source: "dhedi", target: 6 }, t0);
    assert.equal(jsStart.session_id, pyStart.session_id);
    assert.equal(jsStart.source, "dhedi");
    assert.equal(pyStart.source, "dhedi");
    assert.equal(jsStart.eligible_count, 409);
    assert.equal(jsStart.eligible_count, pyStart.eligible_count);

    const seenQids = [];
    for (let turn = 0; turn < 6; turn += 1) {
      const now = addMinutesIso(t0, turn * 4);
      const pyNext = py(["next"], now);
      const jsNext = selectNextQuestion(jsState, BANK, {}, now);
      assert.equal(jsNext.question_id, pyNext.question_id, `qid beda di turn ${turn}`);
      assert.equal(jsNext.is_review, pyNext.is_review);
      assert.deepEqual(jsNext.session_progress, pyNext.session_progress);

      const item = BY_ID.get(pyNext.question_id);
      assert.equal(getItemSource(item), "dhedi");
      assert.ok(String(item.seed_id || "").startsWith("DG-"));
      seenQids.push(item.id);

      let chosen = item.scoring.correct_key;
      let usedProbe = false;
      if (turn === 0) chosen = wrongTwkKey(item);
      if (turn === 3) usedProbe = true;

      const pyArgs = ["record", "--id", item.id, "--chosen", chosen, "--latency-sec", String(12 + turn * 2)];
      if (usedProbe) pyArgs.push("--used-probe");
      const pyRec = py(pyArgs, now);
      const jsRec = recordAnswer(
        jsState,
        BANK,
        { questionId: item.id, chosen, usedProbe, latencySec: 12 + turn * 2 },
        now,
      );
      for (const field of [
        "question_id",
        "status",
        "srs_outcome",
        "chosen",
        "score",
        "is_correct",
        "used_probe",
        "was_review",
        "reps",
        "lapses",
        "interval_days",
        "due_at",
        "explanation_mode",
        "session_progress",
        "session_complete",
      ]) {
        assert.deepEqual(jsRec[field], pyRec[field], `field ${field} beda di turn ${turn}`);
      }

      if (turn === 2) {
        const pyMidStatus = py(["status"], now);
        const jsMidStatus = computeStatus(jsState, BANK, now);
        assert.deepEqual(jsMidStatus, pyMidStatus);
        assert.equal(jsMidStatus.active_session.source, "dhedi");
      }
    }

    assert.ok(seenQids.every((id) => Number(id.split("-")[2]) >= 101));

    const endNow = addMinutesIso(t0, 40);
    const pyDone = py(["next"], endNow);
    const jsDone = selectNextQuestion(jsState, BANK, {}, endNow);
    assert.deepEqual(jsDone, pyDone);

    assert.deepEqual(computeStats(jsState, BANK), py(["stats"], endNow));
    assert.deepEqual(computeStatus(jsState, BANK, endNow), py(["status"], endNow));
    assert.deepEqual(getHistory(jsState, 10), py(["history", "--limit", "10"], endNow));
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("golden parity v2.1: --source berasn (mix TWK+TKP, BA-*) & --source fandiap (TKP) 0 selisih", () => {
  const compareFields = [
    "question_id",
    "status",
    "srs_outcome",
    "chosen",
    "score",
    "is_correct",
    "used_probe",
    "was_review",
    "reps",
    "lapses",
    "near_miss_count",
    "interval_days",
    "due_at",
    "explanation_mode",
    "over_triage",
    "session_progress",
    "session_complete",
  ];

  const runScenario = ({ label, mode, source, target, turns }) => {
    const tmp = mkdtempSync(join(tmpdir(), `botskd-parity-v21-${label}-`));
    const statePath = join(tmp, "state.sqlite");
    const py = (args, now) => {
      const proc = spawnSync(
        "python3",
        [ENGINE_PY, "--state", statePath, "--now", now, "--data-dir", BANK_DIR, ...args],
        { encoding: "utf8" },
      );
      assert.equal(proc.status, 0, `Python gagal (${label}): ${proc.stderr}`);
      return JSON.parse(proc.stdout);
    };
    try {
      const jsState = createEmptyState();
      const t0 = T0;
      const pyStart = py(["start", "--mode", mode, "--source", source, "--target", String(target)], t0);
      const jsStart = startSession(jsState, BANK, { mode, source, target }, t0);
      assert.equal(jsStart.session_id, pyStart.session_id);
      assert.equal(jsStart.source, source);
      assert.equal(pyStart.source, source);
      assert.equal(jsStart.eligible_count, pyStart.eligible_count, `eligible_count beda (${label})`);

      const seen = [];
      for (let turn = 0; turn < turns; turn += 1) {
        const now = addMinutesIso(t0, turn * 4);
        const pyNext = py(["next"], now);
        const jsNext = selectNextQuestion(jsState, BANK, {}, now);
        assert.equal(jsNext.question_id, pyNext.question_id, `qid beda (${label}) turn ${turn}`);
        assert.equal(jsNext.is_review, pyNext.is_review);
        assert.deepEqual(jsNext.session_progress, pyNext.session_progress);

        const item = BY_ID.get(pyNext.question_id);
        assert.equal(getItemSource(item), source, `sumber beda untuk ${item.id} (${label})`);
        seen.push(item);

        let chosen;
        let usedProbe = false;
        if (item.domain === "TWK") {
          chosen = turn === 0 ? wrongTwkKey(item) : item.scoring.correct_key;
        } else {
          if (turn === 0) chosen = keyForScore(item, 4);
          else if (turn === 1) chosen = keyForScore(item, 2);
          else chosen = keyForScore(item, 5);
          if (turn === 1) usedProbe = true;
        }
        const latency = 11 + turn * 2.5;
        const pyArgs = ["record", "--id", item.id, "--chosen", chosen, "--latency-sec", String(latency)];
        if (usedProbe) pyArgs.push("--used-probe");
        const pyRec = py(pyArgs, now);
        const jsRec = recordAnswer(
          jsState,
          BANK,
          { questionId: item.id, chosen, usedProbe, latencySec: latency },
          now,
        );
        for (const field of compareFields) {
          assert.deepEqual(
            jsRec[field],
            pyRec[field],
            `field ${field} beda (${label}) turn ${turn}: js=${JSON.stringify(jsRec[field])} py=${JSON.stringify(pyRec[field])}`,
          );
        }
      }

      const endNow = addMinutesIso(t0, 40);
      assert.deepEqual(computeStatus(jsState, BANK, endNow), py(["status"], endNow), `status beda (${label})`);
      assert.deepEqual(computeStats(jsState, BANK), py(["stats"], endNow), `stats beda (${label})`);
      assert.deepEqual(
        getHistory(jsState, 20),
        py(["history", "--limit", "20"], endNow),
        `history beda (${label})`,
      );
      return seen;
    } finally {
      rmSync(tmp, { recursive: true, force: true });
    }
  };

  // berasn: mix 75 TWK + 57 TKP; pastikan item TKP berblok 101+ & seed BA-* muncul.
  const berasnSeen = runScenario({
    label: "berasn",
    mode: "mix",
    source: "berasn",
    target: 6,
    turns: 6,
  });
  assert.ok(berasnSeen.some((item) => item.domain === "TWK"), "skenario berasn harus memuat TWK");
  const berasnTkp = berasnSeen.filter((item) => item.domain === "TKP");
  assert.ok(berasnTkp.length > 0, "skenario berasn harus memuat TKP");
  for (const item of berasnTkp) {
    assert.ok(Number(item.id.split("-")[2]) >= 101, `TKP berasn harus 101+: ${item.id}`);
    assert.ok(String(item.seed_id || "").startsWith("BA-"), `seed_id berasn harus BA-*: ${item.id}`);
  }

  // fandiap: khusus TKP 75 soal Fandi AP.
  const fandiapSeen = runScenario({
    label: "fandiap",
    mode: "tkp",
    source: "fandiap",
    target: 4,
    turns: 4,
  });
  assert.ok(fandiapSeen.every((item) => item.domain === "TKP"));
  assert.ok(fandiapSeen.every((item) => Number(item.id.split("-")[2]) <= 14));
});
