// Versioned localStorage persistence, auto-save session state, and JSON backup/restore.
// Pure ES module with injectable storage adapter so it can be tested under Node.

import { createEmptyState } from "./engine.js";

export const STATE_KEY = "botskd_state_v1";
export const PREFS_KEY = "botskd_prefs_v1";
export const SCHEMA_VERSION = 1;

export const DEFAULT_PREFS = Object.freeze({
  theme: "system",
  fullExplanation: false,
});

function normalizePrefs(raw) {
  const prefs = { ...DEFAULT_PREFS };
  if (!raw || typeof raw !== "object") return prefs;
  if (["system", "light", "dark"].includes(raw.theme)) prefs.theme = raw.theme;
  if (typeof raw.fullExplanation === "boolean") prefs.fullExplanation = raw.fullExplanation;
  if (raw.fontSize === "large") prefs.fontSize = "large";
  return prefs;
}

function isPlainObject(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

export function validateStateShape(candidate) {
  if (!isPlainObject(candidate)) return { ok: false, message: "Data harus berupa objek JSON." };
  if (!isPlainObject(candidate.cardStates)) {
    return { ok: false, message: "Data tidak memiliki kartu belajar yang valid." };
  }
  if (!Array.isArray(candidate.attemptLog)) {
    return { ok: false, message: "Data tidak memiliki riwayat jawaban yang valid." };
  }
  if (!isPlainObject(candidate.rotationCursor)) {
    return { ok: false, message: "Data tidak memiliki penanda rotasi yang valid." };
  }
  const counter = candidate.sessionCounter;
  if (typeof counter !== "number" || !Number.isFinite(counter) || counter < 0) {
    return { ok: false, message: "Data tidak memiliki nomor sesi yang valid." };
  }
  if (candidate.activeSession !== null && candidate.activeSession !== undefined) {
    const s = candidate.activeSession;
    if (!isPlainObject(s) || typeof s.session_id !== "string" || !Array.isArray(s.answered_ids)) {
      return { ok: false, message: "Data sesi aktif tidak valid." };
    }
  }
  return { ok: true };
}

export function normalizeState(candidate) {
  const base = createEmptyState();
  if (!isPlainObject(candidate)) return base;
  return {
    cardStates: isPlainObject(candidate.cardStates) ? candidate.cardStates : base.cardStates,
    attemptLog: Array.isArray(candidate.attemptLog) ? candidate.attemptLog : base.attemptLog,
    rotationCursor: isPlainObject(candidate.rotationCursor)
      ? {
          TWK_cursor: Number(candidate.rotationCursor.TWK_cursor) || 0,
          TKP_cursor: Number(candidate.rotationCursor.TKP_cursor) || 0,
          last_domain: candidate.rotationCursor.last_domain ?? null,
        }
      : base.rotationCursor,
    activeSession: isPlainObject(candidate.activeSession) ? candidate.activeSession : null,
    sessionCounter: Number(candidate.sessionCounter) || 0,
  };
}

export function createStorage(adapter, warn) {
  let memoryOnly = false;
  const memory = new Map();
  const emitWarning = typeof warn === "function" ? warn : () => {};

  const detect = () => {
    if (!adapter) {
      memoryOnly = true;
      emitWarning("storage_unavailable");
      return;
    }
    try {
      const probeKey = "__botskd_probe__";
      adapter.setItem(probeKey, "1");
      adapter.removeItem(probeKey);
    } catch (_err) {
      memoryOnly = true;
      emitWarning("storage_unavailable");
    }
  };
  detect();

  const readRaw = (key) => {
    try {
      return memoryOnly ? memory.get(key) ?? null : adapter.getItem(key);
    } catch (_err) {
      return memory.get(key) ?? null;
    }
  };

  const writeRaw = (key, value) => {
    memory.set(key, value);
    if (memoryOnly) return { ok: true, warning: null };
    try {
      adapter.setItem(key, value);
      return { ok: true, warning: null };
    } catch (err) {
      const name = err && err.name ? String(err.name) : "";
      const isQuota = name === "QuotaExceededError" || name === "NS_ERROR_DOM_QUOTA_REACHED";
      emitWarning(isQuota ? "quota_exceeded" : "storage_error");
      return { ok: false, warning: isQuota ? "quota_exceeded" : "storage_error" };
    }
  };

  const loadState = () => {
    const raw = readRaw(STATE_KEY);
    if (!raw) return createEmptyState();
    try {
      const parsed = JSON.parse(raw);
      if (!validateStateShape(parsed).ok) {
        emitWarning("corrupt_state");
        return createEmptyState();
      }
      return normalizeState(parsed);
    } catch (_err) {
      emitWarning("corrupt_state");
      return createEmptyState();
    }
  };

  const saveState = (state) => {
    const payload = JSON.stringify(state);
    return writeRaw(STATE_KEY, payload);
  };

  const loadPrefs = () => {
    const raw = readRaw(PREFS_KEY);
    if (!raw) return { ...DEFAULT_PREFS };
    try {
      return normalizePrefs(JSON.parse(raw));
    } catch (_err) {
      return { ...DEFAULT_PREFS };
    }
  };

  const savePrefs = (prefs) => writeRaw(PREFS_KEY, JSON.stringify(normalizePrefs(prefs)));

  const clearAll = () => {
    memory.delete(STATE_KEY);
    memory.delete(PREFS_KEY);
    if (!memoryOnly && adapter) {
      try {
        adapter.removeItem(STATE_KEY);
        adapter.removeItem(PREFS_KEY);
      } catch (_err) {
        /* ignore */
      }
    }
  };

  return {
    isMemoryOnly: () => memoryOnly,
    loadState,
    saveState,
    loadPrefs,
    savePrefs,
    clearAll,
  };
}

export function exportProgress(state, now = new Date()) {
  const date = now instanceof Date ? now : new Date(now);
  const iso = Number.isNaN(date.getTime()) ? new Date().toISOString() : date.toISOString();
  const day = iso.slice(0, 10);
  return {
    filename: `botskd-progres-${day}.json`,
    schema_version: SCHEMA_VERSION,
    exported_at: iso,
    state: normalizeState(state),
    payload: {
      schema_version: SCHEMA_VERSION,
      exported_at: iso,
      state: normalizeState(state),
    },
  };
}

export function validateImport(rawText) {
  if (typeof rawText !== "string" || !rawText.trim()) {
    return { ok: false, code: "empty", message: "File kosong. Pilih file JSON hasil ekspor dari aplikasi ini." };
  }
  let parsed;
  try {
    parsed = JSON.parse(rawText);
  } catch (_err) {
    return {
      ok: false,
      code: "parse",
      message: "File ini tidak bisa dibaca. Pastikan kamu memilih file JSON hasil ekspor dari aplikasi ini.",
    };
  }
  if (!isPlainObject(parsed)) {
    return { ok: false, code: "schema", message: "Isi file tidak sesuai. Data progres kamu saat ini tidak diubah." };
  }
  if (parsed.schema_version !== SCHEMA_VERSION) {
    return { ok: false, code: "schema", message: "Versi file tidak dikenali. Data progres kamu saat ini tidak diubah." };
  }
  if (typeof parsed.exported_at !== "string" || Number.isNaN(new Date(parsed.exported_at).getTime())) {
    return { ok: false, code: "schema", message: "Isi file tidak sesuai. Data progres kamu saat ini tidak diubah." };
  }
  const shape = validateStateShape(parsed.state);
  if (!shape.ok) {
    return { ok: false, code: "schema", message: "Isi file tidak sesuai. Data progres kamu saat ini tidak diubah." };
  }
  return { ok: true, state: normalizeState(parsed.state) };
}
