const SESSIONS_KEY = "pomodoro:sessions";
const UI_STYLE_KEY = "pomodoro:ui_style";
const ACTIVE_SESSION_KEY = "pomodoro:active_session";

const VALID_STYLES = new Set(["circular", "seven-segment"]);

/**
 * Reads and parses the saved UI style from localStorage.
 * Falls back to "circular" if unset, invalid, or storage is inaccessible.
 * @returns {{ style: "circular" | "seven-segment", error: string | null }}
 */
export function loadUiStyle() {
  try {
    const raw = window.localStorage.getItem(UI_STYLE_KEY);
    if (raw && VALID_STYLES.has(raw)) {
      return { style: raw, error: null };
    }
    return { style: "circular", error: null };
  } catch (err) {
    return {
      style: "circular",
      error: `Could not read display preference from localStorage: ${err.message}`
    };
  }
}

/**
 * Persists the chosen UI style to localStorage.
 * @param {"circular" | "seven-segment"} style
 * @returns {{ ok: boolean, error: string | null }}
 */
export function saveUiStyle(style) {
  if (!VALID_STYLES.has(style)) {
    return { ok: false, error: `Invalid UI style: ${style}` };
  }
  try {
    window.localStorage.setItem(UI_STYLE_KEY, style);
    return { ok: true, error: null };
  } catch (err) {
    return {
      ok: false,
      error: `Could not save display preference to localStorage: ${err.message}`
    };
  }
}

/**
 * Appends a completed session record to localStorage under pomodoro:sessions.
 * Wraps reads and writes in error handling so callers can warn the user on failure.
 * @param {{
 *   id: string,
 *   start_date: string,
 *   end_date: string,
 *   total_session_time: number,
 *   description: string
 * }} record
 * @returns {{ ok: boolean, error: string | null }}
 */
export function appendSessionRecord(record) {
  let sessions = [];
  try {
    const raw = window.localStorage.getItem(SESSIONS_KEY);
    if (raw !== null && raw !== "") {
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        return {
          ok: false,
          error: "Existing session history in localStorage is corrupted (expected an array)."
        };
      }
      sessions = parsed;
    }
  } catch (err) {
    return {
      ok: false,
      error: `Could not read session history from localStorage: ${err.message}`
    };
  }

  sessions.push(record);

  try {
    window.localStorage.setItem(SESSIONS_KEY, JSON.stringify(sessions));
    return { ok: true, error: null };
  } catch (err) {
    return {
      ok: false,
      error: `Could not save session to localStorage: ${err.message}`
    };
  }
}

/**
 * Loads the active in-tab session state from sessionStorage.
 * @returns {object | null}
 */
export function loadActiveSession() {
  try {
    const raw = window.sessionStorage.getItem(ACTIVE_SESSION_KEY);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? parsed : null;
  } catch {
    return null;
  }
}

/**
 * Saves the active in-tab session state to sessionStorage.
 * @param {object} state
 */
export function saveActiveSession(state) {
  try {
    window.sessionStorage.setItem(ACTIVE_SESSION_KEY, JSON.stringify(state));
  } catch {
    // sessionStorage failure does not stop the running in-memory timer.
  }
}

/**
 * Clears the active in-tab session state from sessionStorage.
 */
export function clearActiveSession() {
  try {
    window.sessionStorage.removeItem(ACTIVE_SESSION_KEY);
  } catch {
    // Ignore storage removal errors.
  }
}
