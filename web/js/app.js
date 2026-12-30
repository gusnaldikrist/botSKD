// UI controller for botSKD Mobile-First Web Simulation v2.0.
// All bank/JSON text is rendered through textContent or DOM nodes — never innerHTML.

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
  SUBSKILL_LABELS,
  MODE_LABELS,
  TWK_SUBSKILLS,
  TKP_SUBSKILLS,
  OPTION_KEYS,
  CAT_TRIAGE_SEC,
} from "./engine.js";

import { createStorage, exportProgress, validateImport } from "./storage.js";

const $ = (id) => document.getElementById(id);

const MODE_SHORT_LABELS = Object.freeze({
  mix: "Campuran",
  twk: "Khusus TWK",
  tkp: "Khusus TKP",
  "minimal-pair": "Minimal-Pair",
  "cat-timed": "CAT 45 detik",
  "weak-axis": "Fokus kelemahan",
});

const SOURCE_SHORT_LABELS = Object.freeze({
  all: "Semua sumber",
  berasn: "berASN",
  fandiap: "Fandi AP",
  dhedi: "Dhedi R Ghazali",
});

const SOURCE_OPTION_LABELS = Object.freeze({
  all: "Semua sumber",
  berasn: "berASN — TWK & TKP",
  fandiap: "Fandi AP — TKP",
  dhedi: "Dhedi R Ghazali — TWK",
});

function getSourceBadgeLabel(item) {
  const source = getItemSource(item);
  if (source === "dhedi") return "Dhedi R Ghazali";
  if (source === "fandiap") return "Fandi AP";
  return "berASN";
}

const storageWarnings = [];
let storage = null;

function showStorageWarning(code) {
  if (code === "corrupt_state") {
    storageWarnings.push("Data tersimpan tidak bisa dibaca. Aplikasi memulai progres baru yang bersih.");
  } else if (code === "quota_exceeded") {
    storageWarnings.push("Penyimpanan browser penuh. Ekspor progres di menu Statistik untuk menyimpan cadangan.");
  } else if (code === "storage_unavailable" || code === "storage_error") {
    storageWarnings.push("Browser memblokir penyimpanan lokal. Progres hanya tersimpan sementara selama halaman terbuka.");
  } else {
    storageWarnings.push("Penyimpanan lokal bermasalah. Ekspor progres untuk menyimpan cadangan.");
  }
  renderStorageWarnings();
}

function renderStorageWarnings() {
  const box = $("storage-warning");
  if (!box) return;
  if (!storageWarnings.length) {
    box.hidden = true;
    box.textContent = "";
    return;
  }
  box.hidden = false;
  box.textContent = [...new Set(storageWarnings)].join(" ");
}

function getLocalStorageAdapter() {
  try {
    return window.localStorage;
  } catch (_err) {
    return null;
  }
}

function prefersReducedMotion() {
  return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
}

function isCoarsePointer() {
  return Boolean(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);
}

function subtleHaptic(ms = 8) {
  if (prefersReducedMotion()) return;
  if (navigator && typeof navigator.vibrate === "function") {
    try {
      navigator.vibrate(ms);
    } catch (_err) {
      // ignore unsupported environments
    }
  }
}

const app = {
  bank: [],
  byId: new Map(),
  meta: null,
  state: createEmptyState(),
  prefs: { theme: "system", fullExplanation: false },
  view: "home",
  current: null,
  phase: "answering",
  selectedKey: null,
  probeUsed: false,
  pendingProbe: null,
  lastResult: null,
  explanationExpanded: false,
  questionStartMs: 0,
  timerRaf: 0,
  timerActive: false,
  summary: null,
  importCandidate: null,
  loadError: false,
  bankReady: false,
  preferredTarget: null,
};

function saveState() {
  if (!storage) return;
  storage.saveState(app.state);
}

function savePrefs() {
  if (!storage) return;
  storage.savePrefs(app.prefs);
}

function el(tag, options = {}, children = []) {
  const node = document.createElement(tag);
  if (options.className) node.className = options.className;
  if (options.text !== undefined && options.text !== null) node.textContent = String(options.text);
  if (options.attrs) {
    for (const [key, value] of Object.entries(options.attrs)) {
      if (value === false || value === null || value === undefined) continue;
      if (value === true) node.setAttribute(key, "");
      else node.setAttribute(key, String(value));
    }
  }
  if (options.on) {
    for (const [event, handler] of Object.entries(options.on)) {
      node.addEventListener(event, handler);
    }
  }
  const list = Array.isArray(children) ? children : [children];
  for (const child of list) {
    if (child === null || child === undefined || child === false) continue;
    if (typeof child === "string") node.appendChild(document.createTextNode(child));
    else node.appendChild(child);
  }
  return node;
}

function formatNumber(value, digits = 0) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  return new Intl.NumberFormat("id-ID", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(Number(value));
}

function formatDateId(iso) {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(date);
}

function formatDurationId(sec) {
  if (sec === null || sec === undefined || Number.isNaN(Number(sec))) return "—";
  const num = Number(sec);
  if (num < 1) return "< 1 detik";
  return `${formatNumber(num, 1)} detik`;
}

function formatScoreTag(raw) {
  if (!raw) return "";
  const cleaned = String(raw).replaceAll("_", " ").trim();
  if (!cleaned) return "";
  return cleaned.charAt(0).toUpperCase() + cleaned.slice(1);
}

function formatProjectionShort(proj) {
  if (!proj) return "Belum ada";
  const parts = [];
  if (proj.twk.count > 0) parts.push(`TWK ${formatNumber(proj.twk.projected_score, 0)}`);
  if (proj.tkp.count > 0) parts.push(`TKP ${formatNumber(proj.tkp.projected_score, 0)}`);
  return parts.length ? parts.join(" · ") : "Belum ada";
}

function showMessage(boxId, message) {
  const box = $(boxId);
  if (!box) return;
  if (!message) {
    box.hidden = true;
    box.textContent = "";
    return;
  }
  box.hidden = false;
  box.textContent = message;
}

function setView(view) {
  app.view = view;
  for (const name of ["home", "quiz", "summary", "stats"]) {
    const section = $(`view-${name}`);
    if (section) section.hidden = name !== view;
  }
  document.body.dataset.view = view;
  const examBar = $("exam-bar");
  if (examBar) examBar.hidden = view !== "quiz";
  const progress = $("quiz-progress");
  if (progress) progress.hidden = view !== "quiz";

  for (const navEl of document.querySelectorAll("[data-nav]")) {
    const target = navEl.getAttribute("data-nav");
    if (target === view) navEl.setAttribute("aria-current", "page");
    else navEl.removeAttribute("aria-current");
  }
  window.scrollTo({ top: 0, behavior: "auto" });
}

function applyTheme(theme) {
  const root = document.documentElement;
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (theme === "dark") {
    root.dataset.theme = "dark";
    if (meta) meta.setAttribute("content", "dark");
  } else if (theme === "light") {
    root.dataset.theme = "light";
    if (meta) meta.setAttribute("content", "light");
  } else {
    root.dataset.theme = "system";
    if (meta) meta.setAttribute("content", "light dark");
  }
  const names = { system: "sistem", light: "terang", dark: "gelap" };
  const label = names[theme] ?? "sistem";
  const themeButton = $("theme-toggle");
  if (themeButton) {
    themeButton.setAttribute("aria-label", `Tema tampilan: ${label}. Ketuk untuk ganti.`);
    themeButton.setAttribute("title", `Tema: ${label}`);
  }
  const themeLabel = $("theme-label");
  if (themeLabel) themeLabel.textContent = theme === "system" ? "Tema" : label[0].toUpperCase() + label.slice(1);
}

function cycleTheme() {
  const order = ["system", "light", "dark"];
  const next = order[(order.indexOf(app.prefs.theme) + 1) % order.length];
  app.prefs.theme = next;
  savePrefs();
  applyTheme(next);
}

function applyFontSize(fontSize) {
  const isLarge = fontSize === "large";
  document.documentElement.dataset.font = isLarge ? "large" : "normal";
  const btn = $("font-size-toggle");
  if (btn) {
    btn.setAttribute("aria-pressed", isLarge ? "true" : "false");
    btn.setAttribute("aria-label", isLarge ? "Ukuran teks besar aktif. Ketuk untuk ukuran normal." : "Perbesar ukuran teks soal");
  }
}

function toggleFontSize() {
  if (app.prefs.fontSize === "large") {
    delete app.prefs.fontSize;
  } else {
    app.prefs.fontSize = "large";
  }
  savePrefs();
  applyFontSize(app.prefs.fontSize);
}

/* ---------------- Data loading ---------------- */

async function fetchJson(path) {
  const response = await fetch(path, { cache: "no-cache" });
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${path}`);
  return response.json();
}

async function loadBank() {
  app.loadError = false;
  app.bankReady = false;
  const startBtn = $("start-button");
  if (startBtn) {
    startBtn.disabled = true;
    startBtn.textContent = "Memuat bank soal...";
  }
  showMessage("home-error", "");
  try {
    const [twk, tkp, meta] = await Promise.all([
      fetchJson("data/bank_twk_v1.json"),
      fetchJson("data/bank_tkp_v1.json"),
      fetchJson("data/web_meta.json"),
    ]);
    if (!Array.isArray(twk) || !Array.isArray(tkp)) throw new Error("format bank tidak valid");
    app.bank = [...twk, ...tkp];
    app.byId = new Map(app.bank.map((item) => [item.id, item]));
    app.meta = meta;
    app.bankReady = true;
    if (startBtn) {
      startBtn.disabled = false;
      startBtn.textContent = "Mulai latihan";
    }
    renderHome();
    if (app.view === "stats") renderStats();
  } catch (_err) {
    app.loadError = true;
    app.bankReady = false;
    if (startBtn) {
      startBtn.disabled = false;
      startBtn.textContent = "Coba lagi";
    }
    showMessage("home-error", "Gagal memuat bank soal. Periksa koneksi internet lalu coba lagi.");
  }
}

/* ---------------- Home & Form Sync ---------------- */

function getSelectedMode() {
  const checked = document.querySelector('#start-form input[name="mode"]:checked');
  return checked ? String(checked.value) : "mix";
}

function buildTargetChoices(mode, eligibleCount) {
  if (eligibleCount <= 0) return [];
  if (mode === "minimal-pair") {
    const presets = [2, 4, 6, 10, 12, 20, 24, 48];
    const values = presets.filter((n) => n <= eligibleCount);
    const maxEven = eligibleCount - (eligibleCount % 2);
    if (maxEven >= 2 && !values.includes(maxEven)) values.push(maxEven);
    values.sort((a, b) => a - b);
    return values.map((n) => ({
      value: n,
      label: `${n} soal (${n / 2} pasang)`,
    }));
  }
  const presets = [5, 10, 15, 20, 30];
  const values = presets.filter((n) => n <= eligibleCount);
  if (eligibleCount > 0 && !values.includes(eligibleCount) && (eligibleCount < 30 || values.length === 0)) {
    values.push(eligibleCount);
  }
  values.sort((a, b) => a - b);
  return values.map((n) => ({
    value: n,
    label: n === eligibleCount && !presets.includes(n) ? `${n} soal (semua)` : `${n} soal`,
  }));
}

function formatSubskillOptionLabel(sub, mode, summary) {
  const name = SUBSKILL_LABELS[sub] || sub;
  if (mode === "minimal-pair") {
    return `${sub} — ${name} (${summary.pair_count} pasang · ${summary.eligible_count} soal)`;
  }
  return `${sub} — ${name} (${summary.eligible_count} soal)`;
}

function syncStartFormControls({ modeChanged = false } = {}) {
  if (!app.bankReady) return;
  const now = new Date();
  const mode = getSelectedMode();
  const sourceSelect = $("source-filter");
  const subSelect = $("subskill-filter");
  const targetSelect = $("target-count");
  const summaryEl = $("selection-summary");
  const drawerMeta = $("filter-drawer-meta");
  const dockMeta = $("home-dock-meta");
  const startBtn = $("start-button");

  let source = sourceSelect ? String(sourceSelect.value || "all") : "all";
  if (sourceSelect) {
    const sourceCounts = new Map();
    for (const option of Array.from(sourceSelect.options)) {
      const key = String(option.value || "all");
      const baseLabel = SOURCE_OPTION_LABELS[key] || option.dataset.baseLabel || option.textContent || key;
      option.dataset.baseLabel = baseLabel;
      const count = getSelectionSummary(app.state, app.bank, { mode, subskill: null, source: key }, now).eligible_count;
      sourceCounts.set(key, count);
      option.disabled = count === 0;
      option.textContent = `${baseLabel} (${count} soal)`;
    }
    if (source !== "all" && (sourceCounts.get(source) ?? 0) === 0) {
      source = "all";
      sourceSelect.value = "all";
    }
  }

  const prevSub = subSelect ? String(subSelect.value || "") : "";
  const baseSummary = getSelectionSummary(app.state, app.bank, { mode, subskill: null, source }, now);
  const allowed = baseSummary.allowed_subskills;
  const subSummaries = new Map();
  for (const sub of [...TWK_SUBSKILLS, ...TKP_SUBSKILLS]) {
    subSummaries.set(sub, getSelectionSummary(app.state, app.bank, { mode, subskill: sub, source }, now));
  }
  const prevSubSummary = prevSub ? subSummaries.get(prevSub) : null;
  const activeSub =
    prevSub && allowed.includes(prevSub) && prevSubSummary && prevSubSummary.eligible_count > 0
      ? prevSub
      : "";

  if (subSelect) {
    subSelect.textContent = "";
    let allLabel = `Semua materi TWK & TKP (${baseSummary.eligible_count} soal)`;
    if (mode === "twk") allLabel = `Semua pilar TWK (${baseSummary.eligible_count} soal)`;
    else if (mode === "tkp") allLabel = `Semua aspek TKP (${baseSummary.eligible_count} soal)`;
    else if (mode === "minimal-pair") {
      allLabel = `Semua pasangan kembar (${baseSummary.pair_count} pasang · ${baseSummary.eligible_count} soal)`;
    }
    subSelect.appendChild(el("option", { attrs: { value: "" }, text: allLabel }));

    const appendGroup = (parent, subskills) => {
      for (const sub of subskills) {
        const subSummary = subSummaries.get(sub);
        parent.appendChild(
          el("option", {
            attrs: { value: sub, disabled: subSummary.eligible_count === 0 },
            text: formatSubskillOptionLabel(sub, mode, subSummary),
          }),
        );
      }
    };

    if (mode === "twk") {
      appendGroup(subSelect, TWK_SUBSKILLS);
    } else if (mode === "tkp") {
      appendGroup(subSelect, TKP_SUBSKILLS);
    } else {
      const twkGroup = el("optgroup", { attrs: { label: "TWK — 5 pilar" } });
      appendGroup(twkGroup, TWK_SUBSKILLS);
      const tkpGroup = el("optgroup", { attrs: { label: "TKP — 6 aspek" } });
      appendGroup(tkpGroup, TKP_SUBSKILLS);
      subSelect.appendChild(twkGroup);
      subSelect.appendChild(tkpGroup);
    }
    subSelect.value = activeSub;
  }

  const sel = getSelectionSummary(
    app.state,
    app.bank,
    { mode, subskill: activeSub || null, source },
    now,
  );

  let chosenTarget = 0;
  if (targetSelect) {
    const choices = buildTargetChoices(mode, sel.eligible_count);
    targetSelect.textContent = "";
    if (!choices.length) {
      targetSelect.appendChild(el("option", { attrs: { value: "0" }, text: "Tidak tersedia" }));
      targetSelect.disabled = true;
    } else {
      targetSelect.disabled = false;
      for (const choice of choices) {
        targetSelect.appendChild(
          el("option", { attrs: { value: String(choice.value) }, text: choice.label }),
        );
      }
      const validValues = choices.map((c) => c.value);
      const desired =
        modeChanged && mode === "minimal-pair"
          ? sel.default_target
          : app.preferredTarget ?? sel.default_target;
      let nextTarget;
      if (validValues.includes(desired)) {
        nextTarget = desired;
      } else {
        const below = validValues.filter((v) => v <= desired);
        nextTarget = below.length ? below[below.length - 1] : validValues[validValues.length - 1];
      }
      targetSelect.value = String(nextTarget);
      chosenTarget = nextTarget;
    }
  }

  if (startBtn) {
    startBtn.disabled = sel.eligible_count === 0;
  }

  const subShort = sel.subskill
    ? `${SUBSKILL_LABELS[sel.subskill] || sel.subskill}`
    : mode === "twk"
      ? "Semua TWK"
      : mode === "tkp"
        ? "Semua TKP"
        : "Semua materi";
  const countShort =
    mode === "minimal-pair" && chosenTarget > 0
      ? `${chosenTarget / 2} pasang (${chosenTarget} soal)`
      : `${chosenTarget} soal`;
  const sourceShort = source !== "all" ? SOURCE_SHORT_LABELS[source] || source : null;

  if (drawerMeta) {
    drawerMeta.textContent = sourceShort
      ? `${subShort} · ${sourceShort} · ${countShort}`
      : `${subShort} · ${countShort}`;
  }

  if (dockMeta) {
    const modeShort = MODE_SHORT_LABELS[mode] || mode;
    const parts = [modeShort];
    if (sel.subskill) parts.push(subShort);
    if (sourceShort) parts.push(sourceShort);
    parts.push(countShort);
    dockMeta.textContent = parts.join(" · ");
  }

  if (summaryEl) {
    if (sel.eligible_count === 0) {
      if (source === "dhedi" && mode === "tkp") {
        summaryEl.textContent =
          "Sumber Dhedi R Ghazali hanya berisi soal TWK (0 soal TKP). Pilih mode TWK/Campuran atau ganti sumber soal.";
      } else if (source === "dhedi" && mode === "minimal-pair") {
        summaryEl.textContent =
          "Belum ada soal Minimal-Pair pada sumber Dhedi R Ghazali. Pilih mode lain atau ganti ke Semua sumber.";
      } else if (source !== "all") {
        summaryEl.textContent =
          "Belum ada soal yang cocok dengan kombinasi mode, materi, dan sumber ini. Coba ganti mode atau sumber soal.";
      } else {
        summaryEl.textContent =
          "Belum ada soal yang cocok dengan pilihan ini. Coba ganti mode atau filter materi.";
      }
    } else {
      const subText = sel.subskill ? `${sel.subskill} — ${SUBSKILL_LABELS[sel.subskill] || sel.subskill}` : null;
      if (mode === "minimal-pair") {
        summaryEl.textContent = subText
          ? `Tersedia ${sel.pair_count} pasang (${sel.eligible_count} soal kembar) untuk ${subText}.`
          : `Tersedia ${sel.pair_count} pasang (${sel.eligible_count} soal kembar). Setiap pasangan muncul berurutan.`;
      } else if (mode === "cat-timed") {
        summaryEl.textContent = subText
          ? `Filter aktif: ${subText} (${sel.eligible_count} soal) · target 45 detik per soal tanpa pancingan.`
          : `Tersedia ${sel.eligible_count} soal · target 45 detik per soal tanpa pancingan.`;
      } else if (mode === "mix" && subText) {
        summaryEl.textContent = `Filter aktif: hanya ${subText} (${sel.eligible_count} soal tersedia, ${sel.due_count} jatuh tempo hari ini).`;
      } else {
        summaryEl.textContent = subText
          ? `Tersedia ${sel.eligible_count} soal untuk ${subText} · ${sel.due_count} jatuh tempo hari ini.`
          : `Tersedia ${sel.eligible_count} soal · ${sel.due_count} jatuh tempo hari ini.`;
      }
    }
  }
}

function translateEngineError(err) {
  const raw = err && err.message ? String(err.message) : "";
  if (raw.includes("does not belong to domain")) {
    return "Materi yang dipilih tidak cocok dengan mode latihan. Pilih materi lain atau pilih semua materi.";
  }
  if (raw.includes("target must be a positive integer")) {
    return "Jumlah soal tidak valid. Pilih jumlah soal yang tersedia.";
  }
  return "Sesi tidak bisa dimulai. Coba pilih ulang mode dan filter materi.";
}

function renderHome() {
  if (!app.bankReady) return;
  const now = new Date();
  const status = computeStatus(app.state, app.bank, now);
  const stats = computeStats(app.state, app.bank);

  const dueEl = $("stat-due");
  if (dueEl) dueEl.textContent = formatNumber(status.due_now.total);
  const seenEl = $("stat-seen");
  if (seenEl) {
    seenEl.textContent = `${formatNumber(Object.keys(app.state.cardStates).length)}/${formatNumber(status.bank_counts.total)}`;
  }
  const projEl = $("stat-projection");
  if (projEl) projEl.textContent = formatProjectionShort(stats.cat_bkn_projection);

  const banner = $("resume-banner");
  const session = app.state.activeSession;
  if (banner) {
    if (session && !session.completed) {
      banner.hidden = false;
      const target = Number(session.target);
      const answered = (session.answered_ids || []).length;
      const modeLabel = MODE_LABELS[session.mode] || session.mode;
      const resumeText = $("resume-text");
      if (resumeText) {
        resumeText.textContent = `Sesi ${modeLabel} belum selesai (${answered}/${target}). Lanjutkan sekarang?`;
      }
    } else {
      banner.hidden = true;
    }
  }

  syncStartFormControls();
}

/* ---------------- Quiz rendering ---------------- */

function stopTimer() {
  app.timerActive = false;
  if (app.timerRaf) {
    cancelAnimationFrame(app.timerRaf);
    app.timerRaf = 0;
  }
}

function updateTimerDisplay(elapsedSec) {
  const timerWrap = $("timer-wrap");
  const timerValue = $("timer-value");
  const timerStatus = $("timer-status");
  if (!timerWrap || !timerValue || !timerStatus) return;
  const whole = Math.floor(elapsedSec);
  const mm = String(Math.floor(whole / 60)).padStart(2, "0");
  const ss = String(whole % 60).padStart(2, "0");
  timerValue.textContent = `${mm}:${ss}`;
  timerWrap.classList.remove("amber", "red");
  if (elapsedSec > CAT_TRIAGE_SEC) {
    timerWrap.classList.add("red");
    timerStatus.textContent = "Lewat batas 45 detik";
  } else if (elapsedSec >= 35) {
    timerWrap.classList.add("amber");
    timerStatus.textContent = "Waktu rawan";
  } else {
    timerStatus.textContent = "Tempo aman";
  }
}

function startTimer() {
  stopTimer();
  const timerWrap = $("timer-wrap");
  const session = app.state.activeSession;
  if (!timerWrap) return;
  if (!session || session.mode !== "cat-timed" || app.phase === "explained") {
    timerWrap.hidden = true;
    return;
  }
  timerWrap.hidden = false;
  app.questionStartMs = performance.now();
  app.timerActive = true;
  updateTimerDisplay(0);
  const tick = () => {
    if (!app.timerActive) return;
    const elapsed = (performance.now() - app.questionStartMs) / 1000;
    updateTimerDisplay(elapsed);
    app.timerRaf = requestAnimationFrame(tick);
  };
  app.timerRaf = requestAnimationFrame(tick);
}

function elapsedSeconds() {
  if (!app.questionStartMs) return 0;
  return Math.round(((performance.now() - app.questionStartMs) / 1000) * 10) / 10;
}

function renderStem(container, stemText) {
  container.textContent = "";
  const raw = String(stemText || "").trim();
  // Split narrative context from final question sentence for comfortable mobile scanning
  const match = raw.match(/^(.*[.!])\s+([^.!?\n]+\?)$/);
  if (match && match[1].length >= 40) {
    container.appendChild(el("span", { className: "stem-context", text: match[1] }));
    container.appendChild(el("span", { className: "stem-question", text: match[2] }));
  } else {
    container.appendChild(el("span", { className: "stem-context", text: raw }));
  }
}

function renderOptions(item, interactive, result) {
  const container = $("options");
  if (!container) return;
  container.textContent = "";
  for (const key of OPTION_KEYS) {
    const isSelected = app.selectedKey === key;
    let classes = "option";
    if (!interactive && result) {
      if (item.domain === "TWK") {
        if (key === result.correct_key) classes += " is-result-correct";
        else if (isSelected) classes += " is-result-wrong";
      } else {
        const sc = Number(item.scoring.scores[key]);
        if (sc === 5) classes += " is-result-correct";
        else if (isSelected && sc === 4) classes += " is-result-near";
        else if (isSelected && sc <= 3) classes += " is-result-wrong";
      }
    }
    const button = el(
      "button",
      {
        className: classes,
        attrs: {
          type: "button",
          role: "radio",
          "aria-checked": isSelected ? "true" : "false",
          "data-key": key,
          disabled: !interactive,
        },
        on: {
          click: () => selectOption(key),
        },
      },
      [
        el("span", { className: "option-key", text: key }),
        el("span", { className: "option-text", text: item.options[key] }),
      ],
    );
    container.appendChild(button);
  }
}

function updateQuizDock() {
  const answerRow = $("dock-answer-row");
  const nextRow = $("dock-next-row");
  const dockSelection = $("dock-selection");
  const submit = $("submit-answer");
  const toggleBtn = $("toggle-full");
  const nextBtn = $("next-question");

  const interactive = ["answering", "retry"].includes(app.phase);
  if (answerRow) answerRow.hidden = !interactive;
  if (nextRow) nextRow.hidden = app.phase !== "explained";

  if (dockSelection) {
    if (app.selectedKey) {
      dockSelection.textContent = `Opsi ${app.selectedKey} dipilih`;
      dockSelection.classList.add("is-selected");
    } else {
      dockSelection.textContent = app.phase === "retry" ? "Pilih ulang jawabanmu" : "Pilih satu jawaban";
      dockSelection.classList.remove("is-selected");
    }
  }
  if (submit) {
    submit.disabled = !(interactive && app.selectedKey);
  }
  if (app.phase === "explained" && app.lastResult) {
    const isCompact = app.lastResult.explanation_mode === "compact";
    if (toggleBtn) {
      toggleBtn.hidden = !isCompact;
      toggleBtn.textContent = app.explanationExpanded ? "Ringkas" : "Lengkap";
    }
    if (nextBtn) {
      nextBtn.textContent = app.lastResult.session_complete ? "Lihat ringkasan" : "Soal berikutnya";
    }
  }
}

function selectOption(key) {
  if (!app.current) return;
  if (app.view !== "quiz") return;
  if (!["answering", "retry"].includes(app.phase)) return;
  if (!OPTION_KEYS.includes(key)) return;
  subtleHaptic(8);
  app.selectedKey = key;
  const session = app.state.activeSession;
  if (session) session.selected_key = key;
  saveState();
  const buttons = document.querySelectorAll("#options .option");
  for (const button of buttons) {
    button.setAttribute("aria-checked", button.dataset.key === key ? "true" : "false");
  }
  updateQuizDock();
}

function renderQuizQuestion({ collapseForExplanation = false } = {}) {
  const session = app.state.activeSession;
  const item = app.current;
  if (!session || !item) return;
  setView("quiz");
  document.body.dataset.phase = app.phase;
  stopTimer();

  const answered = (session.answered_ids || []).length;
  const displayNumber = app.phase === "explained" ? answered : answered + 1;
  const target = Number(session.target);
  const progress = $("quiz-progress");
  if (progress) {
    progress.max = target;
    progress.value = displayNumber;
  }
  const count = $("exam-count");
  if (count) count.textContent = `${displayNumber}/${target}`;
  const domainPill = $("exam-domain-pill");
  if (domainPill) {
    domainPill.textContent = item.domain;
    domainPill.dataset.domain = item.domain;
  }
  const mode = $("exam-mode");
  if (mode) mode.textContent = MODE_SHORT_LABELS[session.mode] || session.mode;

  const numberEl = $("question-number");
  if (numberEl) numberEl.textContent = `Soal ${displayNumber} dari ${target}`;
  const domainBadge = $("badge-domain");
  if (domainBadge) {
    domainBadge.textContent = item.domain;
    domainBadge.dataset.domain = item.domain;
  }
  const subBadge = $("badge-subskill");
  if (subBadge) subBadge.textContent = `${item.subskill} · ${SUBSKILL_LABELS[item.subskill] || item.subskill}`;
  const reviewBadge = $("badge-review");
  if (reviewBadge) reviewBadge.hidden = !session.current_is_review;
  const pairBadge = $("badge-pair");
  if (pairBadge) {
    if (session.current_pair_status === "first") {
      pairBadge.hidden = false;
      pairBadge.textContent = "Kembar 1/2";
    } else if (session.current_pair_status === "second") {
      pairBadge.hidden = false;
      pairBadge.textContent = "Kembar 2/2";
    } else {
      pairBadge.hidden = true;
    }
  }

  const stem = $("question-stem");
  if (stem) {
    renderStem(stem, item.stem);
    stem.setAttribute("tabindex", "-1");
  }

  const interactive = ["answering", "retry"].includes(app.phase);
  renderOptions(item, interactive, app.phase === "explained" ? app.lastResult : null);

  const hintEl = $("option-hint");
  if (hintEl) {
    hintEl.hidden = !interactive;
    hintEl.textContent = isCoarsePointer()
      ? "Ketuk satu jawaban, lalu kirim lewat tombol di bawah."
      : "Pilih satu jawaban (A–E), lalu tekan Enter atau tombol kirim.";
  }

  // Collapse question card cleanly during explanation so verdict appears immediately at top!
  const qDrawer = $("question-review-drawer");
  const qToggle = $("question-drawer-toggle");
  const qTitle = $("question-drawer-title");
  if (qDrawer && qToggle) {
    if (app.phase === "explained") {
      qToggle.hidden = false;
      if (qTitle) {
        qTitle.textContent = `Lihat ulang soal (Pilihanmu: ${app.selectedKey || "—"})`;
      }
      if (collapseForExplanation) qDrawer.open = false;
    } else {
      qToggle.hidden = true;
      qDrawer.open = true;
    }
  }

  const probeBackdrop = $("probe-backdrop");
  const probeBox = $("probe-box");
  if (probeBox) {
    if (app.phase === "probe") {
      probeBox.hidden = false;
      if (probeBackdrop) probeBackdrop.hidden = false;
      const hint = $("probe-hint");
      if (hint) hint.textContent = buildProbeHint(item);
    } else {
      probeBox.hidden = true;
      if (probeBackdrop) probeBackdrop.hidden = true;
    }
  }

  const explanation = $("explanation");
  if (explanation) {
    if (app.phase === "explained" && app.lastResult) {
      explanation.hidden = false;
      renderExplanationContent(item, app.lastResult);
    } else {
      explanation.hidden = true;
    }
  }

  updateQuizDock();

  if (interactive && session.mode === "cat-timed") {
    startTimer();
  } else {
    const timerWrap = $("timer-wrap");
    if (timerWrap) timerWrap.hidden = true;
  }
}

/* ---------------- Answer flow ---------------- */

function submitAnswer() {
  if (!app.current) return;
  if (!["answering", "retry"].includes(app.phase)) return;
  if (!app.selectedKey) return;
  const session = app.state.activeSession;
  const item = app.current;
  if (!session) return;

  subtleHaptic(10);
  const allowProbe = Boolean(session.allow_probe);
  const probeAlreadyUsed = app.phase === "retry" || Boolean(session.probe_used);
  if (shouldOfferProbe(item, app.selectedKey, allowProbe, probeAlreadyUsed)) {
    app.phase = "probe";
    app.pendingProbe = { question_id: item.id, chosen: app.selectedKey };
    session.phase = "probe";
    session.pending_probe = app.pendingProbe;
    saveState();
    renderQuizQuestion();
    const retryBtn = $("probe-retry");
    if (retryBtn) retryBtn.focus();
    const statusRegion = $("quiz-status");
    if (statusRegion) statusRegion.textContent = "Petunjuk pancingan terbuka. Kamu bisa coba pilih ulang atau lihat pembahasan.";
    return;
  }

  const usedProbe = app.phase === "retry" || Boolean(session.probe_used);
  finalizeAnswer(item.id, app.selectedKey, usedProbe);
}

function finalizeAnswer(questionId, chosen, usedProbe) {
  const item = app.byId.get(questionId) || app.current;
  const session = app.state.activeSession;
  if (!item || !session) return;
  const latencySec = elapsedSeconds();
  let result;
  try {
    result = recordAnswer(
      app.state,
      app.bank,
      {
        questionId,
        chosen,
        usedProbe,
        latencySec,
        full: Boolean(app.prefs.fullExplanation),
      },
      new Date(),
    );
  } catch (err) {
    showMessage("home-error", translateEngineError(err));
    return;
  }
  stopTimer();
  app.lastResult = result;
  app.phase = "explained";
  app.selectedKey = chosen;
  app.pendingProbe = null;
  app.explanationExpanded = false;
  session.phase = "explained";
  session.selected_key = chosen;
  session.pending_probe = null;
  session.probe_used = usedProbe || Boolean(session.probe_used);
  session.last_result = result;
  saveState();
  renderQuizQuestion({ collapseForExplanation: true });
  window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? "auto" : "smooth" });

  const statusRegion = $("quiz-status");
  if (statusRegion) {
    const statusText =
      result.domain === "TWK"
        ? result.is_correct
          ? "Jawaban benar."
          : "Jawaban belum tepat."
        : `Skor ${result.score} poin.`;
    statusRegion.textContent = `${statusText} Pembahasan sudah terbuka.`;
  }
  const verdict = document.querySelector("#explanation-content .verdict-card");
  if (verdict) {
    verdict.setAttribute("tabindex", "-1");
    verdict.focus({ preventScroll: true });
  }
}

function handleProbeRetry() {
  const session = app.state.activeSession;
  if (!session) return;
  app.phase = "retry";
  app.probeUsed = true;
  app.pendingProbe = null;
  app.selectedKey = null;
  session.phase = "retry";
  session.probe_used = true;
  session.pending_probe = null;
  session.selected_key = null;
  saveState();
  renderQuizQuestion();
  const firstOption = document.querySelector("#options .option");
  if (firstOption) firstOption.focus({ preventScroll: true });
  const statusRegion = $("quiz-status");
  if (statusRegion) statusRegion.textContent = "Silakan pilih ulang jawabanmu.";
}

function handleProbeSkip() {
  const pending = app.pendingProbe;
  if (!pending) return;
  finalizeAnswer(pending.question_id, pending.chosen, true);
}

function nextQuestion() {
  const session = app.state.activeSession;
  if (!session) return;
  if (app.phase === "explained" && app.lastResult && app.lastResult.session_complete) {
    showSummary(app.lastResult.session_summary);
    return;
  }
  let next;
  try {
    next = selectNextQuestion(app.state, app.bank, {}, new Date());
  } catch (err) {
    showMessage("home-error", translateEngineError(err));
    return;
  }
  if (next.done) {
    showSummary(next.session_summary);
    return;
  }
  session.current_question_id = next.question_id;
  session.current_is_review = Boolean(next.is_review);
  session.current_pair_status = next.pair_status ?? null;
  session.selected_key = null;
  session.phase = "answering";
  session.probe_used = false;
  session.pending_probe = null;
  session.last_result = null;
  saveState();

  app.current = app.byId.get(next.question_id);
  app.phase = "answering";
  app.selectedKey = null;
  app.probeUsed = false;
  app.pendingProbe = null;
  app.lastResult = null;
  app.explanationExpanded = false;
  app.questionStartMs = performance.now();
  renderQuizQuestion();
  const stem = $("question-stem");
  if (stem) stem.focus({ preventScroll: true });
}

/* ---------------- Explanation rendering (Progressive Disclosure) ---------------- */

function makeChevronSvg() {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "icon chevron");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", "m6 9 6 6 6-6");
  svg.appendChild(path);
  return svg;
}

function renderExplanationContent(item, result) {
  const container = $("explanation-content");
  if (!container) return;
  container.textContent = "";

  const isCompact = result.explanation_mode === "compact";
  const showDetails = !isCompact || app.explanationExpanded;
  updateQuizDock();

  // 1. Verdict Card + Key Reason right at the top
  let verdictTone = "ok";
  let badgeText = "Benar";
  let keyText = "";
  if (result.domain === "TWK") {
    verdictTone = result.is_correct ? "ok" : "wrong";
    badgeText = result.is_correct ? "Benar" : "Belum tepat";
    keyText = `Kunci: ${result.correct_key}`;
  } else {
    verdictTone = result.score === 5 ? "ok" : result.score === 4 ? "near" : "wrong";
    badgeText = `Poin ${result.score}`;
    keyText = `Kunci Poin 5: ${result.point_5_key}`;
  }

  const sourceKey = getItemSource(item);
  const verdictTop = el("div", { className: "verdict-top" }, [
    el("span", { className: `status-badge ${verdictTone}`, text: badgeText }),
    el("span", { className: "verdict-key", text: keyText }),
  ]);
  if (result.over_triage) {
    verdictTop.appendChild(el("span", { className: "verdict-triage", text: "Lewat 45 detik" }));
  }
  verdictTop.appendChild(
    el("span", {
      className: "badge badge-source",
      attrs: { "data-source": sourceKey },
      text: getSourceBadgeLabel(item),
    }),
  );

  container.appendChild(
    el("div", { className: `verdict-card ${verdictTone}` }, [
      verdictTop,
      el("p", { className: "verdict-reason", text: item.rationale.key_reason }),
    ]),
  );

  // 2. Priority Learning Highlight: TKP Poin 5 vs 4
  if (result.domain === "TKP" && item.rationale.point_5_vs_4_diff) {
    container.appendChild(
      el("div", { className: "explanation-block diff-box" }, [
        el("h3", { text: "Beda Poin 5 vs Poin 4" }),
        el("p", { text: item.rationale.point_5_vs_4_diff }),
      ]),
    );
  }

  // 3. Priority Learning Highlight: Minimal-Pair Comparison (promoted above 5-option list!)
  if (result.pair_comparison) {
    const pc = result.pair_comparison;
    const pairBlock = el("div", { className: "explanation-block pair-box" }, [
      el("h3", { text: "Perbandingan soal kembar" }),
      el("p", { className: "pair-var", text: `Variabel pembeda: ${pc.pair_variable}` }),
    ]);
    const grid = el("div", { className: "pair-grid" });
    for (const sibling of pc.siblings) {
      const keyLabel =
        sibling.correct_key !== undefined
          ? `Kunci ${sibling.correct_key}`
          : `Poin 5: ${sibling.point_5_key}`;
      const col = el("div", { className: "pair-col" }, [
        el("h4", { text: `${sibling.question_id} · ${sibling.topic_tag}` }),
        el("p", {
          className: "pair-col-meta",
          text: `${keyLabel} · Pilihanmu: ${sibling.chosen ?? "—"} (skor ${sibling.score ?? "—"})`,
        }),
        el("p", { text: sibling.key_reason }),
      ]);
      grid.appendChild(col);
    }
    pairBlock.appendChild(grid);
    pairBlock.appendChild(el("p", { className: "pair-var", text: pc.comparison_summary }));
    container.appendChild(pairBlock);
  }

  // 4. Mnemonic (always quick & high-retention)
  if (showDetails && item.rationale.mnemonic) {
    container.appendChild(
      el("div", { className: "explanation-block mnemonic-box" }, [
        el("h3", { text: "Jembatan keledai" }),
        el("p", { text: item.rationale.mnemonic }),
      ]),
    );
  }

  // 5. Progressive Disclosure Accordion: All 5 Options Analysis
  if (showDetails) {
    const list = el("ul", { className: "analysis-list" });
    let keys = OPTION_KEYS.slice();
    if (item.domain === "TKP") {
      keys = keys.sort((a, b) => Number(item.scoring.scores[b]) - Number(item.scoring.scores[a]));
    }
    for (const key of keys) {
      const isChosen = result.chosen === key;
      let classes = "analysis-item";
      const head = el("div", { className: "analysis-head" }, [
        el("span", { className: "analysis-letter", text: `${key}.` }),
      ]);
      if (isChosen) {
        classes += " is-chosen";
        head.appendChild(el("span", { className: "mini-badge chosen", text: "Pilihanmu" }));
      }
      if (item.domain === "TWK") {
        if (key === result.correct_key) {
          classes += " is-key";
          head.appendChild(el("span", { className: "mini-badge key", text: "Kunci" }));
        } else if (isChosen) {
          classes += " is-wrong";
        }
      } else {
        const score = Number(item.scoring.scores[key]);
        head.appendChild(
          el("span", {
            className: `mini-badge ${score === 5 ? "key" : score === 4 ? "near" : ""}`,
            text: `Poin ${score}`,
          }),
        );
        const tag = item.scoring.score_tags ? formatScoreTag(item.scoring.score_tags[key]) : "";
        if (tag) head.appendChild(el("span", { className: "mini-badge", text: tag }));
        if (score === 5) classes += " is-key";
        else if (score === 4) classes += " is-near";
        else if (isChosen) classes += " is-wrong";
      }
      const optText = el("p", { className: "analysis-option-text", text: item.options[key] });
      const reasonText = el("p", {
        className: "analysis-reason",
        text: item.rationale.option_analysis ? item.rationale.option_analysis[key] : "",
      });
      list.appendChild(el("li", { className: classes }, [head, optText, reasonText]));
    }

    const analysisTitle =
      item.domain === "TKP" ? "Lihat analisis 5 opsi (Poin 5 ke 1)" : "Lihat analisis semua 5 opsi";
    const summary = el("summary", { className: "accordion-toggle" }, [
      el("span", { text: analysisTitle }),
      makeChevronSvg(),
    ]);
    const analysisDrawer = el(
      "details",
      { className: "accordion-card", attrs: { open: app.explanationExpanded } },
      [summary, el("div", { className: "accordion-body" }, [list])],
    );
    container.appendChild(analysisDrawer);
  }

  // 6. Compact Accordion: Reference & SRS Schedule
  const dueShort = formatDateId(result.due_at);
  const metaBody = el("div", { className: "meta-grid" });
  if (item.grounding && item.grounding.primary_ref) {
    metaBody.appendChild(
      el("div", {}, [
        el("span", { className: "meta-row-label", text: "Rujukan materi" }),
        el("span", { text: item.grounding.primary_ref }),
      ]),
    );
  }
  metaBody.appendChild(
    el("div", {}, [
      el("span", { className: "meta-row-label", text: "Jadwal review berikutnya" }),
      el("span", { text: `${dueShort} — ${result.review_note}` }),
    ]),
  );

  container.appendChild(
    el("details", { className: "accordion-card" }, [
      el("summary", { className: "accordion-toggle" }, [
        el("span", { text: `Rujukan dan jadwal review · ${dueShort}` }),
        makeChevronSvg(),
      ]),
      el("div", { className: "accordion-body" }, [metaBody]),
    ]),
  );
}

/* ---------------- Summary ---------------- */

function showSummary(summary) {
  stopTimer();
  app.summary = summary || null;
  setView("summary");
  const container = $("summary-content");
  if (!container) return;
  container.textContent = "";
  const s = app.summary;
  if (!s) {
    container.appendChild(el("p", { text: "Belum ada ringkasan sesi." }));
    return;
  }

  const modeLabel = MODE_LABELS[s.mode] || s.mode;
  container.appendChild(
    el("p", {
      className: "summary-meta",
      text: `Sesi ${s.session_id} · ${modeLabel} · ${s.answered}/${s.target} soal dijawab.`,
    }),
  );

  const grid = el("div", { className: "summary-grid" });
  const proj = s.cat_bkn_projection;
  for (const domain of ["twk", "tkp"]) {
    const d = proj[domain];
    if (d.count === 0) continue; // Hide empty domain card for cleaner mobile summary
    const title = domain === "twk" ? "Proyeksi TWK" : "Proyeksi TKP";
    const tile = el("div", { className: "summary-tile" }, [
      el("span", { className: "label", text: title }),
      el("span", {
        className: "value",
        text: `${formatNumber(d.projected_score, 1)}/${d.max_score}`,
      }),
      el("span", {
        className: `pass-text ${d.passed ? "ok" : "not-yet"}`,
        text: d.passed
          ? `Lulus acuan (≥ ${d.passing_grade})`
          : `Belum lulus acuan (≥ ${d.passing_grade})`,
      }),
      el("span", {
        className: "history-meta",
        text:
          domain === "twk"
            ? ` · ${d.correct}/${d.count} benar`
            : ` · rata-rata ${formatNumber(d.avg_score, 2)}`,
      }),
    ]);
    grid.appendChild(tile);
  }

  grid.appendChild(
    el("div", { className: "summary-tile" }, [
      el("span", { className: "label", text: "Rata-rata waktu jawab" }),
      el("span", {
        className: "value",
        text: formatDurationId(s.avg_latency_sec),
      }),
    ]),
  );
  if (s.mode === "cat-timed") {
    grid.appendChild(
      el("div", { className: "summary-tile" }, [
        el("span", { className: "label", text: "Soal lewat batas 45 detik" }),
        el("span", { className: "value", text: formatNumber(s.over_triage_count) }),
      ]),
    );
  }
  container.appendChild(grid);
}

function startWeaknessSessionFromSummary() {
  const s = app.summary;
  let weakestSub = null;
  if (s) {
    const attempts = app.state.attemptLog.filter((row) => row.session_id === s.session_id);
    const perf = new Map();
    for (const row of attempts) {
      const item = app.byId.get(row.question_id);
      if (!item) continue;
      let value;
      if (item.domain === "TWK") value = Number(row.is_correct) ? 1 : 0;
      else value = Number(row.score) / 5;
      if (Number(row.used_probe)) value = Math.min(value, 0.4);
      if (!perf.has(item.subskill)) perf.set(item.subskill, []);
      perf.get(item.subskill).push(value);
    }
    let lowest = Infinity;
    for (const [sub, values] of perf.entries()) {
      const avg = values.reduce((sum, v) => sum + v, 0) / values.length;
      if (avg < lowest) {
        lowest = avg;
        weakestSub = sub;
      }
    }
  }
  const domain = weakestSub
    ? weakestSub.startsWith("TWK")
      ? "twk"
      : "tkp"
    : "mix";
  try {
    startSession(
      app.state,
      app.bank,
      { mode: "weak-axis", domain, target: 10 },
      new Date(),
    );
  } catch (_err) {
    return;
  }
  loadNextQuestion();
}

function loadNextQuestion() {
  const session = app.state.activeSession;
  if (!session) return;
  let next;
  try {
    next = selectNextQuestion(app.state, app.bank, {}, new Date());
  } catch (_err) {
    return;
  }
  if (next.done) {
    showSummary(next.session_summary);
    return;
  }
  session.current_question_id = next.question_id;
  session.current_is_review = Boolean(next.is_review);
  session.current_pair_status = next.pair_status ?? null;
  session.selected_key = null;
  session.phase = "answering";
  session.probe_used = false;
  session.pending_probe = null;
  session.last_result = null;
  saveState();

  app.current = app.byId.get(next.question_id);
  app.phase = "answering";
  app.selectedKey = null;
  app.probeUsed = false;
  app.pendingProbe = null;
  app.lastResult = null;
  app.explanationExpanded = false;
  app.questionStartMs = performance.now();
  renderQuizQuestion();
  const stem = $("question-stem");
  if (stem) stem.focus({ preventScroll: true });
}

function resumeActiveSession() {
  const session = app.state.activeSession;
  if (!session) return;
  if (session.completed && session.last_result && session.last_result.session_summary) {
    showSummary(session.last_result.session_summary);
    return;
  }
  const item = app.byId.get(session.current_question_id);
  if (item && session.phase && session.phase !== "answering") {
    app.current = item;
    app.phase = session.phase;
    app.selectedKey = session.selected_key ?? null;
    app.probeUsed = Boolean(session.probe_used);
    app.pendingProbe = session.pending_probe ?? null;
    app.lastResult = session.last_result ?? null;
    app.explanationExpanded = false;
    app.questionStartMs = performance.now();
    renderQuizQuestion({ collapseForExplanation: session.phase === "explained" });
    return;
  }
  loadNextQuestion();
}

/* ---------------- Stats ---------------- */

function renderStats() {
  if (!app.bankReady) return;
  const now = new Date();
  const status = computeStatus(app.state, app.bank, now);
  const stats = computeStats(app.state, app.bank);
  const history = getHistory(app.state, 20);

  const projBox = $("stats-projection");
  if (projBox) {
    projBox.textContent = "";
    projBox.appendChild(el("h2", { text: "Proyeksi CAT BKN" }));
    const proj = stats.cat_bkn_projection;
    if (proj.twk.count === 0 && proj.tkp.count === 0) {
      projBox.appendChild(el("p", { className: "empty-state", text: "Belum ada data latihan. Kerjakan satu sesi untuk melihat proyeksi skor." }));
    } else {
      const grid = el("div", { className: "summary-grid" });
      for (const domain of ["twk", "tkp"]) {
        const d = proj[domain];
        const tile = el("div", { className: "summary-tile" }, [
          el("span", { className: "label", text: domain === "twk" ? "Proyeksi TWK" : "Proyeksi TKP" }),
          el("span", {
            className: "value",
            text: d.count > 0 ? `${formatNumber(d.projected_score, 1)}/${d.max_score}` : "—",
          }),
        ]);
        if (d.count > 0) {
          tile.appendChild(
            el("span", {
              className: `pass-text ${d.passed ? "ok" : "not-yet"}`,
              text: d.passed
                ? `Lulus acuan (≥ ${d.passing_grade})`
                : `Belum lulus acuan (≥ ${d.passing_grade})`,
            }),
          );
        } else {
          tile.appendChild(el("span", { className: "history-meta", text: "Belum dikerjakan" }));
        }
        grid.appendChild(tile);
      }
      projBox.appendChild(grid);
    }
  }

  const masteryList = $("mastery-list");
  if (masteryList) {
    masteryList.textContent = "";
    for (const sub of [...TWK_SUBSKILLS, ...TKP_SUBSKILLS]) {
      const entry = status.subskill_mastery[sub];
      const total = entry.total_items || 0;
      const mastered = entry.mastered_items || 0;
      const domain = sub.startsWith("TWK") ? "TWK" : "TKP";
      const nameNode = el("span", { className: "mastery-name" }, [
        el("span", { className: "mastery-code", text: sub }),
        SUBSKILL_LABELS[sub] || sub,
      ]);
      const row = el("div", { className: "mastery-row" }, [
        el("div", { className: "mastery-top" }, [
          nameNode,
          el("span", { className: "mastery-count", text: `${mastered}/${total}` }),
        ]),
        el("progress", {
          className: "mastery-progress",
          attrs: {
            max: String(total),
            value: String(mastered),
            "data-domain": domain,
            "aria-label": `Penguasaan ${SUBSKILL_LABELS[sub] || sub}`,
          },
        }),
        el("span", {
          className: "mastery-sub",
          text: `${entry.seen_items} dilihat · ${entry.due_items} jatuh tempo`,
        }),
      ]);
      masteryList.appendChild(row);
    }
  }

  const weakBox = $("weakest-tags");
  if (weakBox) {
    weakBox.textContent = "";
    if (!stats.weakest_trap_tags.length) {
      weakBox.appendChild(el("p", { className: "empty-state", text: "Belum ada pola jebakan yang tercatat." }));
    } else {
      const list = el("ul", { className: "plain-list" });
      for (const tag of stats.weakest_trap_tags) {
        list.appendChild(
          el("li", {
            text: `${formatScoreTag(tag.trap_tag)} — ${tag.miss_count}/${tag.attempts} meleset (${Math.round(tag.miss_rate * 100)}%)`,
          }),
        );
      }
      weakBox.appendChild(list);
    }
  }

  const historyBox = $("history-list");
  if (historyBox) {
    historyBox.textContent = "";
    if (!history.items.length) {
      historyBox.appendChild(el("p", { className: "empty-state", text: "Belum ada soal yang dikerjakan." }));
    } else {
      const list = el("ul", { className: "plain-list" });
      for (const row of history.items) {
        const left = el("span", {
          text: `${row.question_id} · ${SUBSKILL_LABELS[row.subskill] || row.subskill}`,
        });
        const right = el("span", {
          text: `Pilih ${row.last_chosen ?? "—"} · skor ${row.last_score ?? "—"}`,
        });
        const meta = el("div", {
          className: "history-meta",
          text: `Dijawab ${formatDateId(row.last_answered_at)} · review ${formatDateId(row.due_at)}${row.near_miss_count ? ` · near-miss ${row.near_miss_count}` : ""}`,
        });
        list.appendChild(
          el("li", {}, [el("div", { className: "history-item" }, [left, right]), meta]),
        );
      }
      historyBox.appendChild(list);
    }
  }
}

function exportCurrentProgress() {
  const exported = exportProgress(app.state, new Date());
  const blob = new Blob([JSON.stringify(exported.payload, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = exported.filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  showMessage("stats-message", `Progres diekspor ke ${exported.filename}.`);
}

/* ---------------- Dialogs & events ---------------- */

function openDialog(id) {
  const dialog = $(id);
  if (dialog && typeof dialog.showModal === "function" && !dialog.open) dialog.showModal();
}

function setupDialogs() {
  const exitDialog = $("dialog-exit");
  exitDialog?.addEventListener("close", () => {
    const value = exitDialog.returnValue;
    exitDialog.returnValue = "";
    if (value === "exit") {
      stopTimer();
      setView("home");
      renderHome();
    }
  });

  const resetDialog = $("dialog-reset");
  resetDialog?.addEventListener("close", () => {
    const value = resetDialog.returnValue;
    resetDialog.returnValue = "";
    if (value === "confirm") {
      app.state = createEmptyState();
      app.current = null;
      app.phase = "answering";
      app.lastResult = null;
      app.summary = null;
      saveState();
      renderStats();
      renderHome();
      showMessage("stats-message", "Progres sudah dihapus.");
    }
  });

  const importDialog = $("dialog-import");
  importDialog?.addEventListener("close", () => {
    const value = importDialog.returnValue;
    importDialog.returnValue = "";
    if (value === "confirm" && app.importCandidate) {
      app.state = app.importCandidate;
      app.importCandidate = null;
      app.current = null;
      app.phase = "answering";
      app.lastResult = null;
      app.summary = null;
      saveState();
      renderStats();
      renderHome();
      showMessage("stats-message", "Progres berhasil diimpor.");
    } else {
      app.importCandidate = null;
    }
  });

  const helpDialog = $("dialog-help");
  helpDialog?.addEventListener("close", () => {
    helpDialog.returnValue = "";
  });
}

function navigateTo(target) {
  stopTimer();
  if (target === "stats") {
    setView("stats");
    renderStats();
  } else {
    setView("home");
    renderHome();
  }
}

function setupEventHandlers() {
  $("theme-toggle")?.addEventListener("click", cycleTheme);
  $("font-size-toggle")?.addEventListener("click", toggleFontSize);
  $("open-help")?.addEventListener("click", () => openDialog("dialog-help"));

  for (const navEl of document.querySelectorAll("[data-nav]")) {
    navEl.addEventListener("click", () => {
      navigateTo(navEl.getAttribute("data-nav"));
    });
  }

  $("resume-session")?.addEventListener("click", () => {
    resumeActiveSession();
  });
  $("new-session")?.addEventListener("click", () => {
    if (app.state.activeSession) {
      app.state.activeSession = null;
      saveState();
    }
    renderHome();
    const form = $("start-form");
    if (form) form.querySelector('input[name="mode"]')?.focus();
  });

  for (const radio of document.querySelectorAll('#start-form input[name="mode"]')) {
    radio.addEventListener("change", () => {
      showMessage("home-error", "");
      if (getSelectedMode() === "minimal-pair") app.preferredTarget = null;
      syncStartFormControls({ modeChanged: true });
    });
  }
  $("source-filter")?.addEventListener("change", () => {
    showMessage("home-error", "");
    syncStartFormControls();
  });
  $("subskill-filter")?.addEventListener("change", () => {
    showMessage("home-error", "");
    syncStartFormControls();
  });
  $("target-count")?.addEventListener("change", (event) => {
    const val = Number(event.currentTarget.value);
    app.preferredTarget = Number.isFinite(val) && val > 0 ? val : null;
    showMessage("home-error", "");
    syncStartFormControls();
  });

  $("start-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!app.bankReady) {
      loadBank();
      return;
    }
    syncStartFormControls();
    const formData = new FormData(event.currentTarget);
    const mode = String(formData.get("mode") || "mix");
    const source = String($("source-filter")?.value || "all");
    const subskillRaw = $("subskill-filter")?.value || "";
    const subskill = subskillRaw || null;
    const target = Number($("target-count")?.value || 10);
    showMessage("home-error", "");
    try {
      startSession(app.state, app.bank, { mode, subskill, source, target }, new Date());
      saveState();
      loadNextQuestion();
    } catch (err) {
      showMessage("home-error", translateEngineError(err));
    }
  });

  $("submit-answer")?.addEventListener("click", submitAnswer);
  $("probe-retry")?.addEventListener("click", handleProbeRetry);
  $("probe-skip")?.addEventListener("click", handleProbeSkip);
  $("next-question")?.addEventListener("click", nextQuestion);
  $("toggle-full")?.addEventListener("click", () => {
    app.explanationExpanded = !app.explanationExpanded;
    if (app.current && app.lastResult) renderExplanationContent(app.current, app.lastResult);
  });

  $("exit-session")?.addEventListener("click", () => openDialog("dialog-exit"));
  $("summary-home")?.addEventListener("click", () => {
    app.state.activeSession = null;
    saveState();
    navigateTo("home");
  });
  $("summary-weakness")?.addEventListener("click", startWeaknessSessionFromSummary);

  $("export-progress")?.addEventListener("click", exportCurrentProgress);
  $("import-progress")?.addEventListener("click", () => {
    const input = $("import-file");
    if (input) {
      input.value = "";
      input.click();
    }
  });
  $("import-file")?.addEventListener("change", async (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    let text = "";
    try {
      text = await file.text();
    } catch (_err) {
      text = "";
    }
    const result = validateImport(text);
    const messageEl = $("import-message");
    const confirmBtn = $("import-confirm-btn");
    if (result.ok) {
      app.importCandidate = result.state;
      if (messageEl) {
        messageEl.textContent = "File progres valid. Ganti data saat ini dengan data dari file?";
      }
      if (confirmBtn) confirmBtn.disabled = false;
    } else {
      app.importCandidate = null;
      if (messageEl) messageEl.textContent = result.message;
      if (confirmBtn) confirmBtn.disabled = true;
    }
    openDialog("dialog-import");
    event.target.value = "";
  });
  $("reset-progress")?.addEventListener("click", () => openDialog("dialog-reset"));

  document.addEventListener("keydown", (event) => {
    const openDialogEl = document.querySelector("dialog[open]");
    if (openDialogEl) return;
    const target = event.target;
    if (target && ["INPUT", "SELECT", "TEXTAREA"].includes(target.tagName)) return;
    if (app.view !== "quiz") return;
    const key = event.key;
    if (["answering", "retry"].includes(app.phase)) {
      const upper = key.length === 1 ? key.toUpperCase() : "";
      if (OPTION_KEYS.includes(upper)) {
        event.preventDefault();
        selectOption(upper);
        return;
      }
      if (/^[1-5]$/.test(key)) {
        event.preventDefault();
        selectOption(OPTION_KEYS[Number(key) - 1]);
        return;
      }
      if (key === "Enter" && app.selectedKey) {
        event.preventDefault();
        submitAnswer();
      }
    } else if (app.phase === "explained") {
      if (key === "Enter") {
        const active = document.activeElement;
        if (active && ["BUTTON", "SUMMARY"].includes(active.tagName) && active.id !== "toggle-full") {
          return;
        }
        event.preventDefault();
        nextQuestion();
      }
    }
  });

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && app.timerActive) {
      const elapsed = (performance.now() - app.questionStartMs) / 1000;
      updateTimerDisplay(elapsed);
    }
  });
}

function registerServiceWorker() {
  if (!("serviceWorker" in navigator)) return;
  const secure =
    location.protocol === "https:" ||
    location.hostname === "localhost" ||
    location.hostname === "127.0.0.1";
  if (!secure) return;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  });
}

async function init() {
  storage = createStorage(getLocalStorageAdapter(), showStorageWarning);
  app.prefs = storage.loadPrefs();
  app.state = storage.loadState();
  applyTheme(app.prefs.theme);
  applyFontSize(app.prefs.fontSize);
  renderStorageWarnings();
  setupDialogs();
  setupEventHandlers();
  registerServiceWorker();
  setView("home");
  renderHome();
  await loadBank();
  if (app.state.activeSession && app.state.activeSession.completed) {
    renderHome();
  }
}

init();
