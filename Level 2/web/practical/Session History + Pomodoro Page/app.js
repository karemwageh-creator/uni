import {
  loadUiStyle,
  saveUiStyle,
  appendSessionRecord,
  loadActiveSession,
  saveActiveSession,
  clearActiveSession
} from "./storage.js";
import {
  unlockAudio,
  playWorkCompleteAlert,
  playBreakCompleteAlert
} from "./audio.js";
import {
  createTimerDisplay,
  formatTotalTime
} from "./timer-ui.js";

const PRESET_MODES = {
  standard: { type: "standard", label: "Standard", workSeconds: 50 * 60, breakSeconds: 10 * 60 },
  quick: { type: "quick", label: "Quick", workSeconds: 25 * 60, breakSeconds: 5 * 60 }
};

/**
 * Parses an HH:MM string into whole seconds. Returns null if invalid or 00:00.
 * @param {string} raw
 * @returns {{ seconds: number, normalized: string } | null}
 */
function parseHhMm(raw) {
  const trimmed = raw.trim();
  const match = /^(\d{1,2}):([0-5]\d)$/.exec(trimmed);
  if (!match) {
    return null;
  }
  const hours = Number(match[1]);
  const minutes = Number(match[2]);
  const totalSeconds = hours * 3600 + minutes * 60;
  if (totalSeconds <= 0) {
    return null;
  }
  const normalized = `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
  return { seconds: totalSeconds, normalized };
}

function toWholeSecondMs(ms = Date.now()) {
  return Math.floor(ms / 1000) * 1000;
}

function formatUtcIso(ms) {
  return new Date(toWholeSecondMs(ms)).toISOString().replace(/\.\d{3}Z$/, "Z");
}

function init() {
  // DOM elements
  const styleRadios = document.querySelectorAll('input[name="ui-style"]');
  const modeRadios = document.querySelectorAll('input[name="work-mode"]');
  const customInputsFieldset = document.getElementById("custom-mode-fields");
  const customWorkInput = document.getElementById("custom-work-input");
  const customBreakInput = document.getElementById("custom-break-input");
  const modeErrorEl = document.getElementById("mode-error");
  const modeLockNoteEl = document.getElementById("mode-lock-note");

  const phaseStatusEl = document.getElementById("phase-status");
  const circularContainer = document.getElementById("circular-display");
  const circularProgressCircle = document.getElementById("circular-progress");
  const circularTimeText = document.getElementById("circular-time-text");
  const sevenSegmentContainer = document.getElementById("seven-segment-display");
  const sevenSegmentSvg = document.getElementById("seven-segment-svg");

  const startBtn = document.getElementById("start-btn");
  const pauseBtn = document.getElementById("pause-btn");
  const resetBtn = document.getElementById("reset-btn");
  const endCycleBtn = document.getElementById("end-cycle-btn");
  const endSessionBtn = document.getElementById("end-session-btn");

  const endCyclePromptEl = document.getElementById("end-cycle-prompt");
  const endCycleCompletelyBtn = document.getElementById("end-cycle-completely-btn");
  const skipToBreakBtn = document.getElementById("skip-to-break-btn");
  const cancelEndCycleBtn = document.getElementById("cancel-end-cycle-btn");

  const continuePromptEl = document.getElementById("continue-prompt");
  const continueYesBtn = document.getElementById("continue-yes-btn");
  const continueNoBtn = document.getElementById("continue-no-btn");

  const descriptionPromptEl = document.getElementById("description-prompt");
  const descriptionForm = document.getElementById("description-form");
  const sessionSummaryEl = document.getElementById("session-summary");
  const descriptionInput = document.getElementById("session-description");
  const descriptionErrorEl = document.getElementById("description-error");

  const storageWarningEl = document.getElementById("storage-warning");
  const feedbackEl = document.getElementById("feedback-message");

  const display = createTimerDisplay({
    circularContainer,
    circularProgressCircle,
    circularTimeText,
    sevenSegmentContainer,
    sevenSegmentSvg
  });

  // Application state
  let state = {
    status: "idle", // "idle" | "running" | "paused" | "ready_next_cycle" | "continue_prompt" | "description_prompt"
    phase: "work", // "work" | "break"
    cycleInProgress: false,
    showEndCyclePrompt: false,
    sessionStartMs: null,
    sessionEndMs: null,
    mode: { ...PRESET_MODES.standard },
    customWorkRaw: "00:50",
    customBreakRaw: "00:10",
    phaseDurationMs: PRESET_MODES.standard.workSeconds * 1000,
    phaseStartedAtMs: null,
    totalPausedMs: 0,
    pausedAtMs: null
  };

  // Web Worker setup with fallback interval for background tab reliability
  let worker = null;
  let fallbackIntervalId = null;

  function initWorker() {
    if (typeof Worker === "undefined") {
      return;
    }
    try {
      worker = new Worker("./timer-worker.js");
      worker.addEventListener("message", (event) => {
        if (event.data && event.data.type === "tick") {
          handleTick();
        }
      });
    } catch {
      worker = null;
    }
  }

  function startTicker(remainingMs) {
    stopTicker();
    if (worker) {
      worker.postMessage({ type: "start", remainingMs });
    } else {
      fallbackIntervalId = window.setInterval(handleTick, 250);
    }
  }

  function stopTicker() {
    if (worker) {
      worker.postMessage({ type: "stop" });
    }
    if (fallbackIntervalId !== null) {
      window.clearInterval(fallbackIntervalId);
      fallbackIntervalId = null;
    }
  }

  // Closing warning while a session is in progress
  function handleBeforeUnload(event) {
    if (state.status !== "idle") {
      event.preventDefault();
      event.returnValue = "";
    }
  }
  window.addEventListener("beforeunload", handleBeforeUnload);

  function showWarning(message) {
    if (message) {
      storageWarningEl.textContent = message;
      storageWarningEl.hidden = false;
    } else {
      storageWarningEl.textContent = "";
      storageWarningEl.hidden = true;
    }
  }

  function showFeedback(message) {
    if (message) {
      feedbackEl.textContent = message;
      feedbackEl.hidden = false;
    } else {
      feedbackEl.textContent = "";
      feedbackEl.hidden = true;
    }
  }

  function getSelectedModeType() {
    for (const radio of modeRadios) {
      if (radio.checked) {
        return radio.value;
      }
    }
    return "standard";
  }

  function setSelectedModeRadio(type) {
    for (const radio of modeRadios) {
      radio.checked = radio.value === type;
    }
  }

  /**
   * Validates and resolves the currently selected mode from UI controls.
   * Returns null and shows an inline error if Custom mode is invalid.
   */
  function resolveSelectedModeFromInputs({ showValidationErrors }) {
    const modeType = getSelectedModeType();
    if (modeType !== "custom") {
      modeErrorEl.textContent = "";
      modeErrorEl.hidden = true;
      return { ...PRESET_MODES[modeType] };
    }

    const workParsed = parseHhMm(customWorkInput.value);
    const breakParsed = parseHhMm(customBreakInput.value);

    if (!workParsed || !breakParsed) {
      if (showValidationErrors) {
        modeErrorEl.textContent =
          "Custom work and break durations must use HH:MM format and be greater than 00:00.";
        modeErrorEl.hidden = false;
      }
      return null;
    }

    modeErrorEl.textContent = "";
    modeErrorEl.hidden = true;
    return {
      type: "custom",
      label: "Custom",
      workSeconds: workParsed.seconds,
      breakSeconds: breakParsed.seconds
    };
  }

  function getCurrentRemainingMs(nowMs = Date.now()) {
    if (state.status === "running" && state.phaseStartedAtMs !== null) {
      const elapsedMs = nowMs - state.phaseStartedAtMs - state.totalPausedMs;
      return Math.max(0, state.phaseDurationMs - elapsedMs);
    }
    if (state.status === "paused" && state.phaseStartedAtMs !== null && state.pausedAtMs !== null) {
      const elapsedMs = state.pausedAtMs - state.phaseStartedAtMs - state.totalPausedMs;
      return Math.max(0, state.phaseDurationMs - elapsedMs);
    }
    if (state.status === "idle" || state.status === "ready_next_cycle") {
      return state.mode.workSeconds * 1000;
    }
    return 0;
  }

  function persistState() {
    if (state.status === "idle") {
      clearActiveSession();
      return;
    }
    saveActiveSession({
      status: state.status,
      phase: state.phase,
      cycleInProgress: state.cycleInProgress,
      sessionStartMs: state.sessionStartMs,
      sessionEndMs: state.sessionEndMs,
      mode: state.mode,
      customWorkRaw: state.customWorkRaw,
      customBreakRaw: state.customBreakRaw,
      phaseDurationMs: state.phaseDurationMs,
      phaseStartedAtMs: state.phaseStartedAtMs,
      totalPausedMs: state.totalPausedMs,
      pausedAtMs: state.pausedAtMs
    });
  }

  function syncUi() {
    const modeLocked = state.cycleInProgress || state.status === "continue_prompt" || state.status === "description_prompt";
    for (const radio of modeRadios) {
      radio.disabled = modeLocked;
    }
    const isCustomSelected = getSelectedModeType() === "custom";
    customInputsFieldset.hidden = !isCustomSelected;
    customWorkInput.disabled = modeLocked || !isCustomSelected;
    customBreakInput.disabled = modeLocked || !isCustomSelected;
    modeLockNoteEl.hidden = !state.cycleInProgress;

    // Button enablement
    const isRunning = state.status === "running";
    const isPaused = state.status === "paused";
    const canStart = state.status === "idle" || state.status === "paused" || state.status === "ready_next_cycle";
    const inSession = state.status !== "idle";
    const atPrompt = state.status === "continue_prompt" || state.status === "description_prompt";

    startBtn.disabled = !canStart;
    pauseBtn.disabled = !isRunning;
    resetBtn.disabled = !(isRunning || isPaused);
    endCycleBtn.disabled = !state.cycleInProgress || atPrompt;
    endSessionBtn.disabled = !inSession || state.status === "description_prompt";

    // Prompts visibility
    endCyclePromptEl.hidden = !state.showEndCyclePrompt;
    skipToBreakBtn.disabled = state.phase !== "work";

    continuePromptEl.hidden = state.status !== "continue_prompt";
    descriptionPromptEl.hidden = state.status !== "description_prompt";

    if (state.status === "description_prompt" && state.sessionStartMs !== null && state.sessionEndMs !== null) {
      const totalSec = Math.max(0, Math.round((state.sessionEndMs - state.sessionStartMs) / 1000));
      sessionSummaryEl.textContent =
        `Session started ${formatUtcIso(state.sessionStartMs)}, ended ${formatUtcIso(state.sessionEndMs)}. ` +
        `Total time: ${formatTotalTime(totalSec)} (${totalSec} seconds).`;
    }

    // Status heading text
    const phaseLabel = state.phase === "work" ? "Work" : "Break";
    let statusText = `${state.mode.label} — Ready (${phaseLabel})`;
    if (state.status === "running") {
      statusText = `${state.mode.label} — ${phaseLabel} running`;
    } else if (state.status === "paused") {
      statusText = `${state.mode.label} — ${phaseLabel} paused`;
    } else if (state.status === "ready_next_cycle") {
      statusText = `${state.mode.label} — Ready for next cycle (Work)`;
    } else if (state.status === "continue_prompt") {
      statusText = `${state.mode.label} — Break finished`;
    } else if (state.status === "description_prompt") {
      statusText = "Session ended — Enter description to save";
    }
    phaseStatusEl.textContent = statusText;

    // Render timer display
    const totalMs = state.status === "idle" || state.status === "ready_next_cycle"
      ? state.mode.workSeconds * 1000
      : state.phaseDurationMs;
    display.render(getCurrentRemainingMs(), totalMs);
  }

  /**
   * Advances timer state if a running phase has elapsed past 0.
   * Handles both live ticks and catching up after a page reload.
   * @param {{ playSounds: boolean }} opts
   */
  function advanceIfExpired({ playSounds }) {
    if (state.status !== "running" || state.phaseStartedAtMs === null) {
      return;
    }

    const nowMs = Date.now();
    const phaseEndMs = state.phaseStartedAtMs + state.totalPausedMs + state.phaseDurationMs;
    if (nowMs < phaseEndMs) {
      return;
    }

    if (state.phase === "work") {
      if (playSounds) {
        playWorkCompleteAlert();
      }
      const breakDurationMs = state.mode.breakSeconds * 1000;
      const breakEndMs = phaseEndMs + breakDurationMs;

      if (nowMs >= breakEndMs) {
        // Both work and break already finished while page was reloading
        if (playSounds) {
          playBreakCompleteAlert();
        }
        state.phase = "break";
        state.status = "continue_prompt";
        state.cycleInProgress = false;
        state.showEndCyclePrompt = false;
        state.phaseDurationMs = breakDurationMs;
        state.phaseStartedAtMs = null;
        state.totalPausedMs = 0;
        state.pausedAtMs = null;
        stopTicker();
      } else {
        // Transition into break phase preserving exact finish timestamp
        state.phase = "break";
        state.status = "running";
        state.cycleInProgress = true;
        state.showEndCyclePrompt = false;
        state.phaseDurationMs = breakDurationMs;
        state.phaseStartedAtMs = phaseEndMs;
        state.totalPausedMs = 0;
        state.pausedAtMs = null;
        startTicker(breakEndMs - nowMs);
      }
      persistState();
      syncUi();
      return;
    }

    if (state.phase === "break") {
      if (playSounds) {
        playBreakCompleteAlert();
      }
      state.status = "continue_prompt";
      state.cycleInProgress = false;
      state.showEndCyclePrompt = false;
      state.phaseStartedAtMs = null;
      state.totalPausedMs = 0;
      state.pausedAtMs = null;
      stopTicker();
      persistState();
      syncUi();
    }
  }

  function handleTick() {
    if (state.status !== "running") {
      return;
    }
    advanceIfExpired({ playSounds: true });
    if (state.status === "running") {
      display.render(getCurrentRemainingMs(), state.phaseDurationMs);
    }
  }

  function startOrResume() {
    showFeedback("");
    unlockAudio();

    if (state.status === "paused") {
      const nowMs = Date.now();
      if (state.pausedAtMs !== null) {
        state.totalPausedMs += nowMs - state.pausedAtMs;
      }
      state.pausedAtMs = null;
      state.status = "running";
      persistState();
      startTicker(getCurrentRemainingMs(nowMs));
      syncUi();
      return;
    }

    if (state.status === "idle" || state.status === "ready_next_cycle") {
      const resolvedMode = resolveSelectedModeFromInputs({ showValidationErrors: true });
      if (!resolvedMode) {
        return;
      }
      const nowMs = Date.now();
      if (state.status === "idle") {
        state.sessionStartMs = toWholeSecondMs(nowMs);
        state.sessionEndMs = null;
      }
      state.mode = resolvedMode;
      state.phase = "work";
      state.status = "running";
      state.cycleInProgress = true;
      state.showEndCyclePrompt = false;
      state.phaseDurationMs = resolvedMode.workSeconds * 1000;
      state.phaseStartedAtMs = nowMs;
      state.totalPausedMs = 0;
      state.pausedAtMs = null;

      persistState();
      startTicker(state.phaseDurationMs);
      syncUi();
    }
  }

  function pauseTimer() {
    if (state.status !== "running") {
      return;
    }
    state.pausedAtMs = Date.now();
    state.status = "paused";
    stopTicker();
    persistState();
    syncUi();
  }

  function resetCurrentPhase() {
    if (state.status !== "running" && state.status !== "paused") {
      return;
    }
    const nowMs = Date.now();
    const durationSec = state.phase === "work" ? state.mode.workSeconds : state.mode.breakSeconds;
    state.phaseDurationMs = durationSec * 1000;
    state.phaseStartedAtMs = nowMs;
    state.totalPausedMs = 0;
    state.pausedAtMs = nowMs;
    state.status = "paused";
    state.showEndCyclePrompt = false;

    stopTicker();
    persistState();
    syncUi();
  }

  function openEndCyclePrompt() {
    if (!state.cycleInProgress) {
      return;
    }
    state.showEndCyclePrompt = true;
    syncUi();
  }

  function endCycleCompletely() {
    if (!state.cycleInProgress) {
      return;
    }
    stopTicker();
    state.showEndCyclePrompt = false;
    state.cycleInProgress = false;
    state.phase = "work";
    state.status = "ready_next_cycle";
    state.phaseDurationMs = state.mode.workSeconds * 1000;
    state.phaseStartedAtMs = null;
    state.totalPausedMs = 0;
    state.pausedAtMs = null;
    persistState();
    syncUi();
  }

  function skipToBreak() {
    if (!state.cycleInProgress || state.phase !== "work") {
      return;
    }
    unlockAudio();
    const nowMs = Date.now();
    state.showEndCyclePrompt = false;
    state.phase = "break";
    state.status = "running";
    state.cycleInProgress = true;
    state.phaseDurationMs = state.mode.breakSeconds * 1000;
    state.phaseStartedAtMs = nowMs;
    state.totalPausedMs = 0;
    state.pausedAtMs = null;

    persistState();
    startTicker(state.phaseDurationMs);
    syncUi();
  }

  function cancelEndCyclePrompt() {
    state.showEndCyclePrompt = false;
    syncUi();
  }

  function continueWithAnotherCycle() {
    if (state.status !== "continue_prompt") {
      return;
    }
    state.phase = "work";
    state.status = "ready_next_cycle";
    state.cycleInProgress = false;
    state.phaseDurationMs = state.mode.workSeconds * 1000;
    state.phaseStartedAtMs = null;
    state.totalPausedMs = 0;
    state.pausedAtMs = null;
    persistState();
    syncUi();
  }

  function beginEndSessionFlow() {
    if (state.status === "idle" || state.status === "description_prompt") {
      return;
    }
    stopTicker();
    const nowWholeMs = toWholeSecondMs(Date.now());
    state.sessionEndMs = Math.max(state.sessionStartMs ?? nowWholeMs, nowWholeMs);
    state.status = "description_prompt";
    state.cycleInProgress = false;
    state.showEndCyclePrompt = false;
    state.phaseStartedAtMs = null;
    state.totalPausedMs = 0;
    state.pausedAtMs = null;
    descriptionInput.value = "";
    descriptionErrorEl.hidden = true;
    descriptionErrorEl.textContent = "";

    persistState();
    syncUi();
    descriptionInput.focus();
  }

  function handleDescriptionSubmit(event) {
    event.preventDefault();
    const description = descriptionInput.value.trim();
    if (!description) {
      descriptionErrorEl.textContent = "Please enter a description before saving the session.";
      descriptionErrorEl.hidden = false;
      descriptionInput.focus();
      return;
    }

    descriptionErrorEl.textContent = "";
    descriptionErrorEl.hidden = true;

    const startMs = state.sessionStartMs ?? toWholeSecondMs(Date.now());
    const endMs = Math.max(startMs, state.sessionEndMs ?? toWholeSecondMs(Date.now()));
    const record = {
      id: crypto.randomUUID(),
      start_date: formatUtcIso(startMs),
      end_date: formatUtcIso(endMs),
      total_session_time: Math.max(0, Math.round((endMs - startMs) / 1000)),
      description
    };

    const result = appendSessionRecord(record);
    if (!result.ok) {
      showWarning(result.error);
      return;
    }

    showWarning("");
    clearActiveSession();

    // Reset back to idle with currently selected mode
    const selectedMode = resolveSelectedModeFromInputs({ showValidationErrors: false }) || { ...PRESET_MODES.standard };
    state = {
      status: "idle",
      phase: "work",
      cycleInProgress: false,
      showEndCyclePrompt: false,
      sessionStartMs: null,
      sessionEndMs: null,
      mode: selectedMode,
      customWorkRaw: customWorkInput.value,
      customBreakRaw: customBreakInput.value,
      phaseDurationMs: selectedMode.workSeconds * 1000,
      phaseStartedAtMs: null,
      totalPausedMs: 0,
      pausedAtMs: null
    };

    descriptionInput.value = "";
    showFeedback("Session saved.");
    syncUi();
  }

  function handleModeChange() {
    if (state.cycleInProgress || state.status === "continue_prompt" || state.status === "description_prompt") {
      return;
    }
    state.customWorkRaw = customWorkInput.value;
    state.customBreakRaw = customBreakInput.value;

    const modeType = getSelectedModeType();
    if (modeType !== "custom") {
      state.mode = { ...PRESET_MODES[modeType] };
      modeErrorEl.textContent = "";
      modeErrorEl.hidden = true;
    } else {
      const parsed = resolveSelectedModeFromInputs({ showValidationErrors: false });
      if (parsed) {
        state.mode = parsed;
      }
    }

    if (state.status === "idle" || state.status === "ready_next_cycle") {
      state.phaseDurationMs = state.mode.workSeconds * 1000;
      if (state.status === "ready_next_cycle") {
        persistState();
      }
    }
    syncUi();
  }

  function handleStyleChange(event) {
    const newStyle = event.target.value;
    display.setStyle(newStyle);
    const saved = saveUiStyle(newStyle);
    if (!saved.ok) {
      showWarning(saved.error);
    } else {
      showWarning("");
    }
  }

  // Event bindings
  for (const radio of styleRadios) {
    radio.addEventListener("change", handleStyleChange);
  }
  for (const radio of modeRadios) {
    radio.addEventListener("change", handleModeChange);
  }
  customWorkInput.addEventListener("input", handleModeChange);
  customBreakInput.addEventListener("input", handleModeChange);

  startBtn.addEventListener("click", startOrResume);
  pauseBtn.addEventListener("click", pauseTimer);
  resetBtn.addEventListener("click", resetCurrentPhase);
  endCycleBtn.addEventListener("click", openEndCyclePrompt);
  endSessionBtn.addEventListener("click", beginEndSessionFlow);

  endCycleCompletelyBtn.addEventListener("click", endCycleCompletely);
  skipToBreakBtn.addEventListener("click", skipToBreak);
  cancelEndCycleBtn.addEventListener("click", cancelEndCyclePrompt);

  continueYesBtn.addEventListener("click", continueWithAnotherCycle);
  continueNoBtn.addEventListener("click", beginEndSessionFlow);

  descriptionForm.addEventListener("submit", handleDescriptionSubmit);

  // Sync display immediately if tab becomes visible again after background sleep
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && state.status === "running") {
      handleTick();
    }
  });

  // Restore saved UI style
  const loadedStyle = loadUiStyle();
  if (loadedStyle.error) {
    showWarning(loadedStyle.error);
  }
  for (const radio of styleRadios) {
    radio.checked = radio.value === loadedStyle.style;
  }
  display.setStyle(loadedStyle.style);

  // Restore active in-tab session if page was reloaded
  initWorker();
  const savedActive = loadActiveSession();
  if (savedActive) {
    state = {
      ...state,
      ...savedActive,
      showEndCyclePrompt: false
    };
    setSelectedModeRadio(state.mode.type);
    customWorkInput.value = state.customWorkRaw || "00:50";
    customBreakInput.value = state.customBreakRaw || "00:10";

    if (state.status === "running") {
      advanceIfExpired({ playSounds: false });
      if (state.status === "running") {
        startTicker(getCurrentRemainingMs());
      }
    }
  } else {
    setSelectedModeRadio("standard");
    customWorkInput.value = state.customWorkRaw;
    customBreakInput.value = state.customBreakRaw;
  }

  syncUi();
}

document.addEventListener("DOMContentLoaded", init);
