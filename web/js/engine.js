// Deterministic SKD quiz engine — parity port of src/quiz_engine.py (botSKD v1.1).
// Pure ES module: no access to window, document, localStorage, or hidden clocks.
// All state and timestamps are injected by the caller.

export const SRS_INTERVALS_DAYS = Object.freeze([1, 3, 7, 16, 35]);
export const TWK_SUBSKILLS = Object.freeze(["TWK-NAS", "TWK-INT", "TWK-BEL", "TWK-BIN", "TWK-PIL"]);
export const TKP_SUBSKILLS = Object.freeze(["TKP-PP", "TKP-JK", "TKP-SB", "TKP-TIK", "TKP-PRO", "TKP-AR"]);
export const ALL_SUBSKILLS = new Set([...TWK_SUBSKILLS, ...TKP_SUBSKILLS]);
export const OPTION_KEYS = Object.freeze(["A", "B", "C", "D", "E"]);
export const VALID_SOURCES = Object.freeze(["all", "berasn", "fandiap", "dhedi"]);

export const TWK_PASSING_GRADE = 65;
export const TWK_MAX_SCORE = 150;
export const TKP_PASSING_GRADE = 166;
export const TKP_MAX_SCORE = 225;
export const CAT_TRIAGE_SEC = 45;

export const SUBSKILL_LABELS = Object.freeze({
  "TWK-NAS": "Nasionalisme",
  "TWK-INT": "Integritas",
  "TWK-BEL": "Bela Negara",
  "TWK-BIN": "Bahasa Indonesia",
  "TWK-PIL": "Pilar Negara",
  "TKP-PP": "Pelayanan Publik",
  "TKP-JK": "Jejaring Kerja",
  "TKP-SB": "Sosial Budaya",
  "TKP-TIK": "TIK",
  "TKP-PRO": "Profesionalisme",
  "TKP-AR": "Anti-Radikalisme",
});

export const MODE_LABELS = Object.freeze({
  mix: "Campuran TWK + TKP",
  twk: "Khusus TWK",
  tkp: "Khusus TKP",
  "minimal-pair": "Minimal-Pair",
  "cat-timed": "Simulasi CAT Berwaktu",
  "weak-axis": "Fokus Kelemahan",
});

export class EngineError extends Error {
  constructor(message) {
    super(message);
    this.name = "EngineError";
  }
}

const hasOwn = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);

// Python-compatible round-half-to-even for the small precision values used here.
export function pyRound(value, digits = 0) {
  if (!Number.isFinite(value)) return value;
  const sign = value < 0 ? -1 : 1;
  const abs = Math.abs(value);
  const factor = 10 ** digits;
  const scaled = Number((abs * factor).toPrecision(15));
  const floor = Math.floor(scaled);
  const diff = scaled - floor;
  let rounded;
  if (Math.abs(diff - 0.5) < 1e-9) {
    rounded = floor % 2 === 0 ? floor : floor + 1;
  } else {
    rounded = Math.round(scaled);
  }
  return sign * (rounded / factor);
}

function toDate(now) {
  if (now instanceof Date) {
    if (Number.isNaN(now.getTime())) throw new EngineError("Invalid timestamp");
    return now;
  }
  if (typeof now === "number") return new Date(now);
  if (typeof now === "string") {
    let raw = now.trim();
    if (/^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?$/.test(raw)) {
      raw = raw.replace(" ", "T") + "+00:00";
    }
    const parsed = new Date(raw);
    if (!Number.isNaN(parsed.getTime())) return parsed;
  }
  throw new EngineError(`Invalid timestamp: ${String(now)}`);
}

export function formatIso(date) {
  const d = toDate(date);
  const pad = (n, width = 2) => String(n).padStart(width, "0");
  const base = `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}T${pad(
    d.getUTCHours(),
  )}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())}`;
  const ms = d.getUTCMilliseconds();
  const frac = ms === 0 ? "" : `.${pad(ms, 3)}000`;
  return `${base}${frac}+00:00`;
}

const parseIso = (ts) => toDate(ts);
const addDays = (date, days) => new Date(date.getTime() + days * 86400000);
const addMinutes = (date, minutes) => new Date(date.getTime() + minutes * 60000);

function compareStrings(a, b) {
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

function compareTuple(a, b) {
  for (let i = 0; i < a.length; i += 1) {
    const x = a[i];
    const y = b[i];
    if (typeof x === "number" && typeof y === "number") {
      if (x < y) return -1;
      if (x > y) return 1;
    } else {
      const cmp = compareStrings(String(x), String(y));
      if (cmp !== 0) return cmp;
    }
  }
  return 0;
}

export function createEmptyState() {
  return {
    cardStates: {},
    attemptLog: [],
    rotationCursor: { TWK_cursor: 0, TKP_cursor: 0, last_domain: null },
    activeSession: null,
    sessionCounter: 0,
  };
}

export function indexBank(bank) {
  const map = new Map();
  for (const item of bank) map.set(item.id, item);
  return map;
}

export function getQuestionById(bank, id) {
  return bank.find((item) => item.id === id) || null;
}

export function getItemSource(item) {
  const seedId = String(item?.seed_id || "");
  if (seedId.startsWith("DG-")) return "dhedi";
  const sourceFiles = Array.isArray(item?.grounding?.source_files)
    ? item.grounding.source_files.map((sf) => String(sf))
    : [];
  if (sourceFiles.some((sf) => sf.startsWith("bank_soal_twk_dhedi_ghazali/"))) {
    return "dhedi";
  }
  if (seedId.startsWith("BA-")) return "berasn";
  if (
    sourceFiles.some(
      (sf) =>
        sf.startsWith("bank_soal_dan_materi_tkp_berasn/") ||
        sf.startsWith("twk_skd_cpns_berasn/"),
    )
  ) {
    return "berasn";
  }
  if (sourceFiles.some((sf) => sf.startsWith("tkp_skd_cpns_fandiap/"))) {
    return "fandiap";
  }
  return item?.domain === "TKP" ? "fandiap" : "berasn";
}

function normalizeSource(rawSource) {
  if (rawSource === undefined || rawSource === null) return "all";
  const s = String(rawSource).trim().toLowerCase();
  if (!VALID_SOURCES.includes(s)) {
    throw new EngineError(`Unknown source: '${rawSource}'`);
  }
  return s;
}

export function getBestKey(item) {
  if (item.domain === "TWK") return String(item.scoring.correct_key);
  const scores = item.scoring.scores;
  return OPTION_KEYS.find((key) => Number(scores[key]) === 5);
}

export function computeCatProjection(twkCount, twkCorrect, tkpCount, tkpScoreSum) {
  let twkAcc = null;
  let twkProj = null;
  let twkPassed = null;
  if (twkCount > 0) {
    twkAcc = pyRound((twkCorrect / twkCount) * 100.0, 1);
    twkProj = pyRound((twkCorrect / twkCount) * TWK_MAX_SCORE, 1);
    twkPassed = twkProj >= TWK_PASSING_GRADE;
  }

  let tkpAvg = null;
  let tkpProj = null;
  let tkpPassed = null;
  if (tkpCount > 0) {
    tkpAvg = pyRound(tkpScoreSum / tkpCount, 2);
    tkpProj = pyRound((tkpScoreSum / (tkpCount * 5)) * TKP_MAX_SCORE, 1);
    tkpPassed = tkpProj >= TKP_PASSING_GRADE;
  }

  return {
    twk: {
      count: twkCount,
      correct: twkCorrect,
      accuracy_pct: twkAcc,
      projected_score: twkProj,
      max_score: TWK_MAX_SCORE,
      passing_grade: TWK_PASSING_GRADE,
      passed: twkPassed,
    },
    tkp: {
      count: tkpCount,
      score_sum: tkpScoreSum,
      avg_score: tkpAvg,
      projected_score: tkpProj,
      max_score: TKP_MAX_SCORE,
      passing_grade: TKP_PASSING_GRADE,
      passed: tkpPassed,
    },
  };
}

function buildSessionSummary(state, session) {
  const rows = state.attemptLog.filter((row) => row.session_id === session.session_id);
  let twkCount = 0;
  let twkCorrect = 0;
  let tkpCount = 0;
  let tkpScoreSum = 0;
  let overTriageCount = 0;
  const latencies = [];

  for (const row of rows) {
    if (row.domain === "TWK") {
      twkCount += 1;
      twkCorrect += Number(row.is_correct) ? 1 : 0;
    } else {
      tkpCount += 1;
      tkpScoreSum += Number(row.score);
    }
    if (row.latency_sec !== null && row.latency_sec !== undefined) {
      const lat = Number(row.latency_sec);
      latencies.push(lat);
      if (session.mode === "cat-timed" && lat > CAT_TRIAGE_SEC) overTriageCount += 1;
    }
  }

  return {
    session_id: session.session_id,
    mode: session.mode,
    domain: session.domain,
    answered: (session.answered_ids || []).length,
    target: Number(session.target),
    over_triage_count: overTriageCount,
    avg_latency_sec: latencies.length
      ? pyRound(latencies.reduce((sum, v) => sum + v, 0) / latencies.length, 2)
      : null,
    cat_bkn_projection: computeCatProjection(twkCount, twkCorrect, tkpCount, tkpScoreSum),
  };
}

function nextDueAfter(state, nowDate) {
  const rows = Object.values(state.cardStates).sort((a, b) =>
    compareStrings(String(a.due_at), String(b.due_at)),
  );
  for (const row of rows) {
    if (parseIso(row.due_at) > nowDate) return String(row.due_at);
  }
  return null;
}

function eligibleItems(bank, domain, subskill, answeredIds, source = "all") {
  const out = [];
  for (const item of bank) {
    if (answeredIds.has(item.id)) continue;
    if (domain === "twk" && item.domain !== "TWK") continue;
    if (domain === "tkp" && item.domain !== "TKP") continue;
    if (subskill && item.subskill !== subskill) continue;
    if (source !== "all" && getItemSource(item) !== source) continue;
    out.push(item);
  }
  return out;
}

function makeRng(seed) {
  let t = (Number(seed) >>> 0) + 0x6d2b79f5;
  return () => {
    t += 0x6d2b79f5;
    let r = Math.imul(t ^ (t >>> 15), 1 | t);
    r ^= r + Math.imul(r ^ (r >>> 7), 61 | r);
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffleWithRng(list, rng) {
  const arr = list.slice();
  for (let i = arr.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

function selectBalancedUnseen(candidates, cardStates, domainMode, rotationState, seed) {
  const unseen = candidates.filter((item) => !hasOwn(cardStates, item.id));
  if (!unseen.length) return [null, rotationState];

  const rng = seed !== null && seed !== undefined ? makeRng(seed) : null;
  const rot = { ...rotationState };

  let targetDom;
  if (domainMode === "mix") {
    const hasTwk = unseen.some((item) => item.domain === "TWK");
    const hasTkp = unseen.some((item) => item.domain === "TKP");
    const lastDom = rot.last_domain ?? null;
    if (hasTwk && hasTkp) targetDom = lastDom === "TWK" ? "TKP" : "TWK";
    else if (hasTwk) targetDom = "TWK";
    else targetDom = "TKP";
  } else if (domainMode === "twk") {
    targetDom = "TWK";
  } else {
    targetDom = "TKP";
  }

  const domPool = unseen.filter((item) => item.domain === targetDom);
  const subOrder = targetDom === "TWK" ? TWK_SUBSKILLS : TKP_SUBSKILLS;
  const cursorKey = `${targetDom}_cursor`;
  const rawCursor = Number(rot[cursorKey] ?? 0);
  const cursor = ((rawCursor % subOrder.length) + subOrder.length) % subOrder.length;

  const bySub = new Map();
  for (const item of domPool) {
    if (!bySub.has(item.subskill)) bySub.set(item.subskill, []);
    bySub.get(item.subskill).push(item);
  }

  let chosenItem = null;
  for (let offset = 0; offset < subOrder.length; offset += 1) {
    const idx = (cursor + offset) % subOrder.length;
    const sub = subOrder[idx];
    const bucket = bySub.get(sub);
    if (bucket && bucket.length) {
      let sorted = bucket.slice().sort((a, b) => compareStrings(a.id, b.id));
      if (rng) sorted = shuffleWithRng(sorted, rng);
      chosenItem = sorted[0];
      rot[cursorKey] = (idx + 1) % subOrder.length;
      rot.last_domain = targetDom;
      break;
    }
  }

  if (!chosenItem && domPool.length) {
    chosenItem = domPool.slice().sort((a, b) => compareStrings(a.id, b.id))[0];
    rot.last_domain = targetDom;
  }

  return [chosenItem, rot];
}

function computeWeaknessProfile(state, allById) {
  const cardRows = state.cardStates;
  const subStats = new Map();
  const tagStats = new Map();

  for (const att of state.attemptLog) {
    const qid = String(att.question_id);
    const item = allById.get(qid);
    if (!item) continue;
    const sub = item.subskill;
    let perf;
    let isMiss;
    if (item.domain === "TWK") {
      perf = Number(att.is_correct) === 1 && Number(att.used_probe) === 0 ? 1.0 : 0.0;
      isMiss = perf < 1.0;
    } else {
      perf = Number(att.score) / 5.0;
      if (Number(att.used_probe) === 1) perf = Math.min(perf, 0.4);
      isMiss = Number(att.score) <= 4 || Number(att.used_probe) === 1;
    }
    if (!subStats.has(sub)) subStats.set(sub, []);
    subStats.get(sub).push(perf);
    for (const tag of item.trap_tags || []) {
      if (!tagStats.has(tag)) tagStats.set(tag, [0, 0]);
      const entry = tagStats.get(tag);
      entry[1] += 1;
      if (isMiss) entry[0] += 1;
    }
  }

  const subWeakness = new Map();
  for (const [sub, perfs] of subStats.entries()) {
    const avgPerf = perfs.reduce((sum, v) => sum + v, 0) / perfs.length;
    subWeakness.set(sub, pyRound(1.0 - avgPerf, 4));
  }

  const tagWeakness = new Map();
  for (const [tag, [misses, total]] of tagStats.entries()) {
    if (misses > 0 && total > 0) tagWeakness.set(tag, [misses, misses / total]);
  }

  return { subWeakness, tagWeakness, cardRows };
}

function buildPairComparison(state, sessionId, itemA, itemB) {
  const ids = new Set([itemA.id, itemB.id]);
  const latestByQ = new Map();
  for (let i = state.attemptLog.length - 1; i >= 0; i -= 1) {
    const row = state.attemptLog[i];
    if (row.session_id !== sessionId) continue;
    const qid = String(row.question_id);
    if (!ids.has(qid)) continue;
    if (!latestByQ.has(qid)) latestByQ.set(qid, row);
  }

  const siblingsOut = [itemA, itemB]
    .slice()
    .sort((a, b) => compareStrings(a.id, b.id))
    .map((it) => {
      const rec = latestByQ.get(it.id);
      const entry = {
        question_id: it.id,
        topic_tag: it.topic_tag,
        discriminator_axis: it.discriminator_axis,
        key_reason: it.rationale.key_reason,
        chosen: rec ? String(rec.chosen) : null,
        score: rec ? Number(rec.score) : null,
      };
      if (it.domain === "TWK") entry.correct_key = it.scoring.correct_key;
      else entry.point_5_key = getBestKey(it);
      return entry;
    });

  return {
    pair_id: itemA.pair_id,
    pair_variable: itemA.pair_variable,
    siblings: siblingsOut,
    comparison_summary:
      `Variabel pembeda (${itemA.pair_variable}): ` +
      `${siblingsOut[0].question_id} menguji '${siblingsOut[0].topic_tag}' ` +
      `sedangkan ${siblingsOut[1].question_id} menguji '${siblingsOut[1].topic_tag}'.`,
  };
}

function createSessionInternal(
  state,
  nowDate,
  mode,
  domain,
  target,
  subskill,
  alwaysFull,
  source = "all",
) {
  const counter = (Number(state.sessionCounter) || 0) + 1;
  state.sessionCounter = counter;
  const session = {
    session_id: `S${String(counter).padStart(4, "0")}`,
    mode,
    domain,
    source,
    target: Number(target),
    subskill: subskill ?? null,
    always_full: Boolean(alwaysFull),
    allow_probe: mode !== "cat-timed",
    started_at: formatIso(nowDate),
    answered_ids: [],
    active_pair: null,
    completed: false,
  };
  state.activeSession = session;
  if (!state.rotationCursor) {
    state.rotationCursor = { TWK_cursor: 0, TKP_cursor: 0, last_domain: null };
  }
  return session;
}

export function getModeDomain(mode) {
  if (mode === "twk") return "twk";
  if (mode === "tkp") return "tkp";
  return "mix";
}

export function getAllowedSubskills(mode) {
  if (mode === "twk") return TWK_SUBSKILLS.slice();
  if (mode === "tkp") return TKP_SUBSKILLS.slice();
  return [...TWK_SUBSKILLS, ...TKP_SUBSKILLS];
}

export function getSelectionSummary(state, bank, options = {}, now = new Date()) {
  const nowDate = toDate(now);
  const mode = options.mode ?? "mix";
  const domain = getModeDomain(mode);
  const source = normalizeSource(options.source);
  const allowed = getAllowedSubskills(mode);
  const rawSub = options.subskill ? String(options.subskill).trim().toUpperCase() : null;
  const subskill = rawSub && allowed.includes(rawSub) ? rawSub : null;

  const eligible = eligibleItems(bank, domain, subskill, new Set(), source);
  const cardStates = state && state.cardStates ? state.cardStates : {};
  let eligibleCount = 0;
  let pairCount = 0;
  let dueCount = 0;

  if (mode === "minimal-pair") {
    const byPair = new Map();
    for (const item of eligible) {
      if (item.item_type === "minimal_pair" && item.pair_id) {
        const pid = String(item.pair_id);
        if (!byPair.has(pid)) byPair.set(pid, []);
        byPair.get(pid).push(item);
      }
    }
    for (const grp of byPair.values()) {
      if (grp.length === 2) {
        pairCount += 1;
        eligibleCount += 2;
        const hasDue = grp.some(
          (item) => hasOwn(cardStates, item.id) && parseIso(cardStates[item.id].due_at) <= nowDate,
        );
        if (hasDue) dueCount += 2;
      }
    }
  } else {
    eligibleCount = eligible.length;
    for (const item of eligible) {
      if (hasOwn(cardStates, item.id) && parseIso(cardStates[item.id].due_at) <= nowDate) {
        dueCount += 1;
      }
    }
  }

  const defaultTarget =
    mode === "minimal-pair" ? Math.min(12, eligibleCount) : Math.min(10, eligibleCount);

  return {
    mode,
    domain,
    source,
    subskill,
    allowed_subskills: allowed,
    eligible_count: eligibleCount,
    pair_count: pairCount,
    due_count: dueCount,
    default_target: defaultTarget,
  };
}

export function startSession(state, bank, options = {}, now = new Date()) {
  const nowDate = toDate(now);
  const mode = options.mode ?? "mix";
  let domain = String(options.domain ?? "mix").toLowerCase();
  const source = normalizeSource(options.source);
  const subskill = options.subskill ? String(options.subskill).trim().toUpperCase() : null;
  const domainExplicit = Boolean(options.domainExplicit);

  const validModes = ["twk", "tkp", "mix", "minimal-pair", "cat-timed", "weak-axis"];
  if (!validModes.includes(mode)) throw new EngineError(`Unknown mode: '${mode}'`);
  if (!["twk", "tkp", "mix"].includes(domain)) throw new EngineError(`Unknown domain: '${domain}'`);
  if (subskill !== null && !ALL_SUBSKILLS.has(subskill)) {
    throw new EngineError(`Unknown subskill code: '${subskill}'`);
  }

  if (mode === "twk") {
    if (domainExplicit && domain === "tkp") throw new EngineError("Conflicting --mode twk with --domain tkp");
    domain = "twk";
  } else if (mode === "tkp") {
    if (domainExplicit && domain === "twk") throw new EngineError("Conflicting --mode tkp with --domain twk");
    domain = "tkp";
  }

  if (subskill !== null) {
    if (domain === "twk" && !subskill.startsWith("TWK-")) {
      throw new EngineError(`Subskill ${subskill} does not belong to domain TWK`);
    }
    if (domain === "tkp" && !subskill.startsWith("TKP-")) {
      throw new EngineError(`Subskill ${subskill} does not belong to domain TKP`);
    }
  }

  let target;
  if (options.target !== null && options.target !== undefined) {
    const parsedTarget = Number(options.target);
    if (!Number.isFinite(parsedTarget) || parsedTarget <= 0) {
      throw new EngineError("target must be a positive integer");
    }
    target = Math.trunc(parsedTarget);
  } else if (mode === "minimal-pair") {
    target = 12;
  } else {
    target = 10;
  }

  const eligible = eligibleItems(bank, domain, subskill, new Set(), source);
  let eligibleCount;
  if (mode === "minimal-pair") {
    const byPair = new Map();
    for (const item of eligible) {
      if (item.item_type === "minimal_pair" && item.pair_id) {
        const pid = String(item.pair_id);
        if (!byPair.has(pid)) byPair.set(pid, []);
        byPair.get(pid).push(item);
      }
    }
    eligibleCount = 0;
    for (const grp of byPair.values()) if (grp.length === 2) eligibleCount += 2;
  } else {
    eligibleCount = eligible.length;
  }

  const session = createSessionInternal(
    state,
    nowDate,
    mode,
    domain,
    target,
    subskill,
    Boolean(options.full),
    source,
  );

  const out = {
    session_id: session.session_id,
    mode: session.mode,
    domain: session.domain,
    source: session.source,
    target: session.target,
    subskill: session.subskill,
    always_full: session.always_full,
    allow_probe: session.allow_probe,
    started_at: session.started_at,
    eligible_count: eligibleCount,
  };
  if (mode === "cat-timed") out.triage_sec = CAT_TRIAGE_SEC;
  return out;
}

export function selectNextQuestion(state, bank, options = {}, now = new Date()) {
  const nowDate = toDate(now);
  const allById = indexBank(bank);
  const sourceOverride =
    options.source !== undefined && options.source !== null
      ? normalizeSource(options.source)
      : null;
  const subskillOverride = options.subskill ? String(options.subskill).trim().toUpperCase() : null;
  if (subskillOverride !== null && !ALL_SUBSKILLS.has(subskillOverride)) {
    throw new EngineError(`Unknown subskill code: '${subskillOverride}'`);
  }

  let session = state.activeSession;
  if (!session) {
    session = createSessionInternal(
      state,
      nowDate,
      "mix",
      "mix",
      10,
      null,
      false,
      sourceOverride ?? "all",
    );
  }

  const effectiveSubskill =
    subskillOverride !== null ? subskillOverride : session.subskill ?? null;
  const effectiveSource = sourceOverride !== null ? sourceOverride : session.source ?? "all";
  const answeredIds = new Set(session.answered_ids || []);
  const target = Number(session.target);
  const mode = session.mode;
  const domain = session.domain;
  const seed = options.seed ?? null;

  const donePayload = () => {
    session.completed = true;
    state.activeSession = session;
    return {
      done: true,
      progress: { answered: answeredIds.size, target },
      next_due: nextDueAfter(state, nowDate),
      session_summary: buildSessionSummary(state, session),
    };
  };

  if (answeredIds.size >= target) return donePayload();

  const candidates = eligibleItems(bank, domain, effectiveSubskill, answeredIds, effectiveSource);
  if (!candidates.length) return donePayload();

  const cardStates = state.cardStates || {};
  let rotState = { ...(state.rotationCursor || { TWK_cursor: 0, TKP_cursor: 0, last_domain: null }) };

  let chosenItem = null;
  let pairStatus = null;

  if (mode === "minimal-pair") {
    const activePair = session.active_pair;
    if (activePair) {
      const firstId = activePair.first_id;
      const secondId = activePair.second_id;
      if (allById.has(firstId) && allById.has(secondId)) {
        if (!answeredIds.has(firstId)) {
          chosenItem = allById.get(firstId);
          pairStatus = "first";
        } else if (!answeredIds.has(secondId)) {
          chosenItem = allById.get(secondId);
          pairStatus = "second";
        }
      }
    }

    if (!chosenItem) {
      const byPair = new Map();
      for (const item of candidates) {
        if (item.item_type === "minimal_pair" && item.pair_id) {
          const pid = String(item.pair_id);
          if (!byPair.has(pid)) byPair.set(pid, []);
          byPair.get(pid).push(item);
        }
      }

      const validPairs = [];
      for (const [pid, grp] of byPair.entries()) {
        if (grp.length === 2) {
          const sorted = grp.slice().sort((a, b) => compareStrings(a.id, b.id));
          validPairs.push([pid, sorted]);
        }
      }
      if (!validPairs.length) return donePayload();

      const duePairs = [];
      const unseenPairs = [];
      for (const [pid, grp] of validPairs) {
        const st0 = hasOwn(cardStates, grp[0].id) ? cardStates[grp[0].id] : null;
        const st1 = hasOwn(cardStates, grp[1].id) ? cardStates[grp[1].id] : null;
        if (st0 === null && st1 === null) {
          unseenPairs.push([pid, grp]);
        } else {
          const dues = [];
          for (const st of [st0, st1]) {
            if (st !== null && parseIso(st.due_at) <= nowDate) dues.push(parseIso(st.due_at));
          }
          if (dues.length) {
            const minDue = new Date(Math.min(...dues.map((d) => d.getTime())));
            duePairs.push([minDue, pid, grp]);
          }
        }
      }

      let selectedPair = null;
      if (duePairs.length) {
        duePairs.sort((a, b) => {
          const cmp = a[0].getTime() - b[0].getTime();
          return cmp !== 0 ? cmp : compareStrings(a[1], b[1]);
        });
        selectedPair = [duePairs[0][1], duePairs[0][2]];
      } else if (unseenPairs.length) {
        if (seed !== null) {
          const rng = makeRng(seed);
          const shuffled = shuffleWithRng(unseenPairs, rng);
          selectedPair = shuffled[0];
        } else {
          const pairReps = unseenPairs.map(([, grp]) => grp[0]);
          const [repChoice, newRot] = selectBalancedUnseen(
            pairReps,
            cardStates,
            domain,
            rotState,
            null,
          );
          rotState = newRot;
          if (repChoice) {
            const found = unseenPairs.find(([, grp]) => grp[0].id === repChoice.id);
            if (found) selectedPair = found;
          }
          if (!selectedPair) {
            selectedPair = unseenPairs
              .slice()
              .sort((a, b) => compareStrings(a[0], b[0]))[0];
          }
        }
      }

      if (!selectedPair) return donePayload();
      const [pid, grp] = selectedPair;
      session.active_pair = { pair_id: pid, first_id: grp[0].id, second_id: grp[1].id };
      chosenItem = grp[0];
      pairStatus = "first";
    }
  } else if (mode === "weak-axis") {
    const { subWeakness, tagWeakness } = computeWeaknessProfile(state, allById);
    const hasHistory =
      subWeakness.size > 0 || tagWeakness.size > 0 || Object.keys(cardStates).length > 0;

    const dueOrUnseen = [];
    for (const item of candidates) {
      const st = hasOwn(cardStates, item.id) ? cardStates[item.id] : null;
      if (st === null || parseIso(st.due_at) <= nowDate) dueOrUnseen.push(item);
    }
    if (!dueOrUnseen.length) return donePayload();

    if (!hasHistory) {
      const [choice, newRot] = selectBalancedUnseen(
        dueOrUnseen,
        cardStates,
        domain,
        rotState,
        seed,
      );
      chosenItem = choice;
      rotState = newRot;
    } else {
      const rankKey = (item) => {
        const st = hasOwn(cardStates, item.id) ? cardStates[item.id] : null;
        const isDue = st !== null && parseIso(st.due_at) <= nowDate;
        const cardLapses = st !== null ? Number(st.lapses) : 0;
        const cardNear = st !== null ? Number(st.near_miss_count) : 0;
        let tagScore = 0;
        for (const tag of item.trap_tags || []) {
          if (tagWeakness.has(tag)) tagScore += tagWeakness.get(tag)[0];
        }
        const subScore = subWeakness.get(item.subskill) ?? 0.0;
        const dueTs = isDue && st !== null ? String(st.due_at) : "9999-12-31T00:00:00+00:00";
        return [
          -(isDue && (cardLapses > 0 || cardNear > 0) ? 1 : 0),
          -(cardLapses * 2 + cardNear),
          -tagScore,
          -subScore,
          -(isDue ? 1 : 0),
          dueTs,
          item.id,
        ];
      };
      const ranked = dueOrUnseen
        .slice()
        .sort((a, b) => compareTuple(rankKey(a), rankKey(b)));
      chosenItem = ranked[0];
    }
  } else {
    const dueList = [];
    for (const item of candidates) {
      const st = hasOwn(cardStates, item.id) ? cardStates[item.id] : null;
      if (st !== null) {
        const dueDt = parseIso(st.due_at);
        if (dueDt <= nowDate) dueList.push([dueDt, item.id, item]);
      }
    }
    if (dueList.length) {
      dueList.sort((a, b) => {
        const cmp = a[0].getTime() - b[0].getTime();
        return cmp !== 0 ? cmp : compareStrings(a[1], b[1]);
      });
      chosenItem = dueList[0][2];
    } else {
      const [choice, newRot] = selectBalancedUnseen(
        candidates,
        cardStates,
        domain,
        rotState,
        seed,
      );
      chosenItem = choice;
      rotState = newRot;
    }
  }

  if (!chosenItem) return donePayload();

  state.rotationCursor = rotState;
  state.activeSession = session;

  const isReview = hasOwn(cardStates, chosenItem.id);
  const out = {
    done: false,
    session_progress: { answered: answeredIds.size, target },
    question_id: chosenItem.id,
    domain: chosenItem.domain,
    subskill: chosenItem.subskill,
    item_type: chosenItem.item_type,
    pair_id: chosenItem.pair_id ?? null,
    stem: chosenItem.stem,
    options: OPTION_KEYS.map((key) => `${key}. ${chosenItem.options[key]}`),
    allow_probe: Boolean(session.allow_probe ?? true),
    is_review: isReview,
    always_full: Boolean(session.always_full ?? false),
  };
  if (pairStatus !== null) out.pair_status = pairStatus;
  if (mode === "cat-timed") out.triage_sec = CAT_TRIAGE_SEC;
  return out;
}

export function shouldOfferProbe(item, chosen, allowProbe, probeAlreadyUsed) {
  if (!allowProbe || probeAlreadyUsed) return false;
  const key = String(chosen || "").trim().toUpperCase();
  if (!OPTION_KEYS.includes(key)) return false;
  if (item.domain === "TWK") {
    return key !== String(item.scoring.correct_key);
  }
  const score = Number(item.scoring.scores[key]);
  return score >= 1 && score <= 3;
}

export function buildProbeHint(item) {
  const axis = String(item.discriminator_axis || "").trim();
  const node = String(item.decision_tree_node || "").trim();
  return (
    `Periksa lagi lewat ${axis}. Telusuri simpul keputusan ${node}, ` +
    "lalu pilih opsi yang paling selaras dengan inti pertanyaan."
  );
}

export function recordAnswer(state, bank, params = {}, now = new Date()) {
  const nowDate = toDate(now);
  const allById = indexBank(bank);
  const qid = String(params.questionId ?? params.id ?? "").trim();
  const item = allById.get(qid);
  if (!item) throw new EngineError(`Unknown question ID: '${qid}'`);

  const chosen = String(params.chosen ?? "").trim().toUpperCase();
  if (!OPTION_KEYS.includes(chosen)) {
    throw new EngineError(
      `Invalid chosen option '${params.chosen}'; must be A, B, C, D, or E`,
    );
  }

  const usedProbe = Boolean(params.usedProbe);
  let latencySec = null;
  if (params.latencySec !== null && params.latencySec !== undefined) {
    latencySec = Number(params.latencySec);
    if (!Number.isFinite(latencySec) || latencySec < 0) {
      throw new EngineError("latencySec must be a non-negative number");
    }
  }

  let session = state.activeSession;
  if (!session) {
    const defaultDomain = item.domain === "TWK" ? "twk" : "tkp";
    session = createSessionInternal(state, nowDate, "mix", defaultDomain, 10, null, false);
  }

  const preRow = hasOwn(state.cardStates, qid) ? state.cardStates[qid] : null;
  const wasReview = Boolean(params.wasReview) || preRow !== null;
  const prevReps = preRow ? Number(preRow.reps) : 0;
  const prevLapses = preRow ? Number(preRow.lapses) : 0;
  const prevNearMiss = preRow ? Number(preRow.near_miss_count) : 0;

  const domain = item.domain;
  const effectiveFull = Boolean(params.full) || Boolean(session.always_full);

  let isCorrect;
  let score;
  let newReps;
  let intervalDays;
  let dueAt;
  let newLapses;
  let newNearMiss;
  let srsOutcome;
  let status;
  let reviewNote;
  let explanationMode;
  let correctKey = null;
  let point5Key = null;

  if (domain === "TWK") {
    correctKey = String(item.scoring.correct_key);
    isCorrect = chosen === correctKey;
    score = isCorrect ? 5 : 0;
    if (isCorrect && !usedProbe) {
      newReps = prevReps + 1;
      intervalDays = SRS_INTERVALS_DAYS[Math.min(newReps - 1, SRS_INTERVALS_DAYS.length - 1)];
      dueAt = addDays(nowDate, intervalDays);
      newLapses = prevLapses;
      newNearMiss = prevNearMiss;
      srsOutcome = "pass";
      status = "correct";
      reviewNote = `Benar tanpa bantuan: jadwal ulang ${intervalDays} hari (reps=${newReps}).`;
    } else {
      newReps = 0;
      intervalDays = 0;
      dueAt = addMinutes(nowDate, 10);
      newLapses = prevLapses + 1;
      newNearMiss = prevNearMiss;
      srsOutcome = "lapse_or_probe";
      status = isCorrect ? "correct_with_probe" : "incorrect";
      reviewNote = "Salah atau memakai probe: ulang cepat 10 menit (reps=0).";
    }
    const canCompact = wasReview && isCorrect && !usedProbe && !effectiveFull;
    explanationMode = canCompact ? "compact" : "full";
  } else {
    const scores = item.scoring.scores;
    score = Number(scores[chosen]);
    point5Key = getBestKey(item);
    isCorrect = score === 5;
    if (score === 5 && !usedProbe) {
      newReps = prevReps + 1;
      intervalDays = SRS_INTERVALS_DAYS[Math.min(newReps - 1, SRS_INTERVALS_DAYS.length - 1)];
      dueAt = addDays(nowDate, intervalDays);
      newLapses = prevLapses;
      newNearMiss = prevNearMiss;
      srsOutcome = "pass_5";
      status = "optimal_5";
      reviewNote = `Poin 5 tanpa probe: jadwal ulang ${intervalDays} hari (reps=${newReps}).`;
    } else if (score === 4 && !usedProbe) {
      newReps = prevReps;
      intervalDays = 1;
      dueAt = addDays(nowDate, 1);
      newLapses = prevLapses;
      newNearMiss = prevNearMiss + 1;
      srsOutcome = "near_miss_4";
      status = "near_miss_4";
      reviewNote =
        `Near-miss Poin 4: ulang cepat 1 hari, reps tetap ${newReps}, ` +
        `jumlah nyaris benar=${newNearMiss}.`;
    } else {
      newReps = 0;
      intervalDays = 0;
      dueAt = addMinutes(nowDate, 10);
      newLapses = prevLapses + 1;
      newNearMiss = prevNearMiss;
      srsOutcome = "lapse_or_probe";
      status = usedProbe ? "scored_with_probe" : "low_score";
      reviewNote = "Poin 1-3 atau memakai probe: ulang cepat 10 menit (reps=0).";
    }
    const canCompact = wasReview && score === 5 && !usedProbe && !effectiveFull;
    explanationMode = canCompact ? "compact" : "full";
  }

  const nowIso = formatIso(nowDate);
  const dueIso = formatIso(dueAt);

  state.cardStates[qid] = {
    question_id: qid,
    domain,
    subskill: item.subskill,
    reps: newReps,
    lapses: newLapses,
    near_miss_count: newNearMiss,
    interval_days: intervalDays,
    due_at: dueIso,
    last_chosen: chosen,
    last_score: score,
    last_answered_at: nowIso,
  };

  state.attemptLog.push({
    id: state.attemptLog.length + 1,
    session_id: session.session_id,
    question_id: qid,
    domain,
    subskill: item.subskill,
    mode: session.mode,
    chosen,
    is_correct: isCorrect ? 1 : 0,
    score,
    used_probe: usedProbe ? 1 : 0,
    was_review: wasReview ? 1 : 0,
    latency_sec: latencySec,
    answered_at: nowIso,
  });

  const prevAnsweredSet = new Set(session.answered_ids || []);
  const answeredList = Array.isArray(session.answered_ids) ? session.answered_ids.slice() : [];
  if (!prevAnsweredSet.has(qid)) answeredList.push(qid);
  session.answered_ids = answeredList;

  let pairComparison = null;
  if (item.item_type === "minimal_pair" && item.pair_id) {
    const pid = String(item.pair_id);
    const partner = bank.find((other) => other.pair_id === pid && other.id !== qid) || null;
    if (partner !== null && prevAnsweredSet.has(partner.id)) {
      pairComparison = buildPairComparison(state, session.session_id, partner, item);
      const activePair = session.active_pair;
      if (activePair && activePair.pair_id === pid) session.active_pair = null;
    }
  }

  const target = Number(session.target);
  const sessionComplete = answeredList.length >= target;
  if (sessionComplete) session.completed = true;
  state.activeSession = session;

  const overTriage =
    session.mode === "cat-timed" && latencySec !== null && latencySec > CAT_TRIAGE_SEC;

  const out = {
    status,
    srs_outcome: srsOutcome,
    question_id: qid,
    domain,
    subskill: item.subskill,
    chosen,
    score,
    is_correct: isCorrect,
    used_probe: usedProbe,
    was_review: wasReview,
    reps: newReps,
    lapses: newLapses,
    near_miss_count: newNearMiss,
    interval_days: intervalDays,
    due_at: dueIso,
    explanation_mode: explanationMode,
    review_note: reviewNote,
    over_triage: overTriage,
    session_progress: { answered: answeredList.length, target },
    session_complete: sessionComplete,
  };
  if (domain === "TWK") {
    out.correct_key = correctKey;
  } else {
    out.point_5_key = point5Key;
    out.discriminator_axis = item.discriminator_axis;
    out.point_5_vs_4_diff = item.rationale.point_5_vs_4_diff ?? null;
  }
  if (pairComparison !== null) out.pair_comparison = pairComparison;
  if (sessionComplete) out.session_summary = buildSessionSummary(state, session);
  return out;
}

export function computeStatus(state, bank, now = new Date()) {
  const nowDate = toDate(now);
  const session = state.activeSession;
  const cardRows = Object.values(state.cardStates || {});
  const attempts = state.attemptLog || [];

  const subTotals = {};
  for (const item of bank) subTotals[item.subskill] = (subTotals[item.subskill] || 0) + 1;

  let dueTwk = 0;
  let dueTkp = 0;
  for (const row of cardRows) {
    if (parseIso(row.due_at) <= nowDate) {
      if (row.domain === "TWK") dueTwk += 1;
      else dueTkp += 1;
    }
  }

  const attBySub = new Map();
  for (const row of attempts) {
    const sub = String(row.subskill);
    if (!attBySub.has(sub)) attBySub.set(sub, []);
    attBySub.get(sub).push(row);
  }

  const mastery = {};
  for (const sub of [...TWK_SUBSKILLS, ...TKP_SUBSKILLS]) {
    const subCards = cardRows.filter((row) => row.subskill === sub);
    const subDue = subCards.filter((row) => parseIso(row.due_at) <= nowDate).length;
    const subMastered = subCards.filter((row) => Number(row.reps) >= 2).length;
    const subAtts = attBySub.get(sub) || [];
    const entry = {
      total_items: subTotals[sub] || 0,
      seen_items: subCards.length,
      mastered_items: subMastered,
      due_items: subDue,
      attempts: subAtts.length,
    };
    if (sub.startsWith("TWK-")) {
      const corr = subAtts.reduce((sum, row) => sum + (Number(row.is_correct) ? 1 : 0), 0);
      entry.accuracy_pct = subAtts.length ? pyRound((corr / subAtts.length) * 100.0, 1) : null;
    } else {
      const scoreSum = subAtts.reduce((sum, row) => sum + Number(row.score), 0);
      entry.avg_score = subAtts.length ? pyRound(scoreSum / subAtts.length, 2) : null;
    }
    mastery[sub] = entry;
  }

  const twkTotal = bank.filter((item) => item.domain === "TWK").length;
  const tkpTotal = bank.filter((item) => item.domain === "TKP").length;

  let activeSummary = null;
  if (session !== null) {
    activeSummary = {
      session_id: session.session_id,
      mode: session.mode,
      domain: session.domain,
      source: session.source ?? "all",
      subskill: session.subskill ?? null,
      answered: (session.answered_ids || []).length,
      target: session.target,
      allow_probe: session.allow_probe ?? true,
      always_full: session.always_full ?? false,
      completed: Boolean(session.completed),
      started_at: session.started_at,
    };
  }

  return {
    active_session: activeSummary,
    bank_counts: { twk: twkTotal, tkp: tkpTotal, total: bank.length, skipped: 0 },
    due_now: { twk: dueTwk, tkp: dueTkp, total: dueTwk + dueTkp },
    subskill_mastery: mastery,
  };
}

export function computeStats(state, bank) {
  const allById = indexBank(bank);
  const attempts = (state.attemptLog || []).filter((row) => allById.has(String(row.question_id)));
  const cardRows = Object.values(state.cardStates || {});

  let twkCount = 0;
  let twkCorrect = 0;
  let tkpCount = 0;
  let tkpScoreSum = 0;
  const subTwk = new Map();
  const subTkp = new Map();
  const tagStats = new Map();

  for (const att of attempts) {
    const qid = String(att.question_id);
    const item = allById.get(qid);
    const sub = item.subskill;
    let isMiss;
    if (item.domain === "TWK") {
      const corr = Number(att.is_correct) ? 1 : 0;
      twkCount += 1;
      twkCorrect += corr;
      if (!subTwk.has(sub)) subTwk.set(sub, []);
      subTwk.get(sub).push(corr);
      isMiss = corr === 0 || Number(att.used_probe) === 1;
    } else {
      const sc = Number(att.score);
      tkpCount += 1;
      tkpScoreSum += sc;
      if (!subTkp.has(sub)) subTkp.set(sub, []);
      subTkp.get(sub).push(sc);
      isMiss = sc <= 4 || Number(att.used_probe) === 1;
    }
    for (const tag of item.trap_tags || []) {
      if (!tagStats.has(tag)) tagStats.set(tag, [0, 0]);
      const entry = tagStats.get(tag);
      entry[1] += 1;
      if (isMiss) entry[0] += 1;
    }
  }

  const perSubskill = {};
  for (const sub of TWK_SUBSKILLS) {
    const vals = subTwk.get(sub) || [];
    const corr = vals.reduce((sum, v) => sum + v, 0);
    perSubskill[sub] = {
      domain: "TWK",
      attempts: vals.length,
      correct: corr,
      accuracy_pct: vals.length ? pyRound((corr / vals.length) * 100.0, 1) : null,
    };
  }
  for (const sub of TKP_SUBSKILLS) {
    const vals = subTkp.get(sub) || [];
    perSubskill[sub] = {
      domain: "TKP",
      attempts: vals.length,
      point_5_count: vals.filter((v) => v === 5).length,
      near_miss_count: vals.filter((v) => v === 4).length,
      avg_score: vals.length
        ? pyRound(vals.reduce((sum, v) => sum + v, 0) / vals.length, 2)
        : null,
    };
  }

  const weakestTags = [];
  for (const [tag, [misses, total]] of tagStats.entries()) {
    if (misses > 0 && total > 0) {
      weakestTags.push({
        trap_tag: tag,
        miss_count: misses,
        attempts: total,
        miss_rate: pyRound(misses / total, 3),
      });
    }
  }
  weakestTags.sort((a, b) => {
    if (b.miss_count !== a.miss_count) return b.miss_count - a.miss_count;
    if (b.miss_rate !== a.miss_rate) return b.miss_rate - a.miss_rate;
    return compareStrings(a.trap_tag, b.trap_tag);
  });

  const nearMissTotal = cardRows.reduce((sum, row) => sum + Number(row.near_miss_count || 0), 0);
  return {
    total_attempts: attempts.length,
    total_cards_seen: cardRows.length,
    near_miss_count: nearMissTotal,
    per_subskill: perSubskill,
    weakest_trap_tags: weakestTags.slice(0, 3),
    cat_bkn_projection: computeCatProjection(twkCount, twkCorrect, tkpCount, tkpScoreSum),
  };
}

export function getHistory(state, limit = 20) {
  const lim = Number(limit);
  if (!Number.isFinite(lim) || lim <= 0) throw new EngineError("limit must be a positive integer");
  const rows = Object.values(state.cardStates || {}).sort((a, b) => {
    const cmp = compareStrings(
      String(b.last_answered_at || ""),
      String(a.last_answered_at || ""),
    );
    return cmp !== 0 ? cmp : compareStrings(String(a.question_id), String(b.question_id));
  });
  const limited = rows.slice(0, Math.trunc(lim));
  const items = limited.map((row) => ({
    question_id: String(row.question_id),
    domain: String(row.domain),
    subskill: String(row.subskill),
    last_chosen: row.last_chosen ?? null,
    last_score: row.last_score === null || row.last_score === undefined ? null : Number(row.last_score),
    reps: Number(row.reps),
    lapses: Number(row.lapses),
    near_miss_count: Number(row.near_miss_count),
    interval_days: Number(row.interval_days),
    due_at: String(row.due_at),
    last_answered_at: row.last_answered_at ?? null,
  }));
  return {
    total_seen: rows.length,
    total_attempts: (state.attemptLog || []).length,
    items,
  };
}
