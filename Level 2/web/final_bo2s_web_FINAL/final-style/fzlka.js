// ===================================================
// TIMER & SESSION STATE
// ===================================================
const CACHE_KEY = "pomodoro:active_session";
const HISTORY_KEY = "pomodoro:sessions";
const ARC_LENGTH = 60;

const $ = (id) => document.getElementById(id);
const sessionMinsInput = $("session-mins-input");
const breakPoolInput = $("break-pool-input");
const arcProgress = $("arc-progress");
const phaseBadge = $("phase-badge");
const timeDisplay = $("time-display");
const breakRemainingText = $("break-remaining-text");
const startPauseBtn = $("start-pause-btn");
const breakBtn = $("break-btn");
const finishBtn = $("finish-btn");
const resetBtn = $("reset-btn");
const breakLogsBox = $("break-logs-box");
const breakLogsList = $("break-logs-list");
const announcer = $("a11y-announcer");

const breakModal = $("break-modal");
const breakModalInfo = $("break-modal-info");
const breakForm = $("break-form");
const breakChoiceInput = $("break-choice-input");
const beforeBreakNote = $("before-break-note");
const cancelBreakBtn = $("cancel-break-btn");

const finishModal = $("finish-modal");
const finishForm = $("finish-form");
const overallDoneNote = $("overall-done-note");

let state = {
  phase: "idle", // "idle" | "work" | "break"
  isRunning: false,
  workTotalSec: 50 * 60,
  workRemainingSec: 50 * 60,
  allowedBreakRemainingSec: 15 * 60,
  breakTotalSec: 0,
  breakRemainingSec: 0,
  start_date: null,
  breaks: []
};

let timerId = null;
let prevFocus = null;

const saveCache = () => localStorage.setItem(CACHE_KEY, JSON.stringify(state));
const clearCache = () => localStorage.removeItem(CACHE_KEY);

const escapeHTML = (str) => {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
};

function formatClock(sec) {
  const s = Math.max(0, sec);
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

function renderUI() {
  const isBreak = state.phase === "break";
  const totalSec = isBreak ? state.breakTotalSec : state.workTotalSec;
  const remSec = isBreak ? state.breakRemainingSec : state.workRemainingSec;
  const clock = formatClock(remSec);

  timeDisplay.textContent = clock;
  document.title = state.phase === "idle" ? "The ultimate" : `${clock} - ${isBreak ? "Break" : "Focus"}`;

  const elapsed = totalSec > 0 ? (totalSec - remSec) / totalSec : 0;
  arcProgress.style.strokeDashoffset = (elapsed * ARC_LENGTH).toFixed(2);
  arcProgress.classList.toggle("is-break", isBreak);

  phaseBadge.classList.toggle("is-break", isBreak);
  phaseBadge.textContent =
    state.phase === "idle"
      ? "READY"
      : isBreak
      ? state.isRunning ? "ON BREAK" : "BREAK PAUSED"
      : state.isRunning ? "FOCUSING" : "PAUSED";

  const leftMins = Math.floor(state.allowedBreakRemainingSec / 60);
  breakRemainingText.innerHTML = `Allowed Break Left: <strong>${leftMins} min</strong>`;

  const active = state.phase !== "idle";
  sessionMinsInput.disabled = active;
  breakPoolInput.disabled = active;
  startPauseBtn.textContent = !active ? "Start Session" : state.isRunning ? "Pause" : "Resume";
  breakBtn.disabled = state.phase !== "work" || leftMins < 1;
  finishBtn.disabled = !active;

  breakLogsBox.classList.toggle("hidden", state.breaks.length === 0);
  breakLogsList.innerHTML = state.breaks
    .map((b, i) => `<li><strong>Break ${i + 1} (${b.minutes}m):</strong> ${escapeHTML(b.note)}</li>`)
    .join("");
}

function pauseTimer() {
  clearInterval(timerId);
  timerId = null;
  state.isRunning = false;
  saveCache();
  renderUI();
}

function startTimer() {
  clearInterval(timerId);
  state.isRunning = true;

  timerId = setInterval(() => {
    if (state.phase === "work") {
      state.workRemainingSec -= 1;
      saveCache();
      renderUI();
      if (state.workRemainingSec <= 0) {
        pauseTimer();
        announcer.textContent = "Session completed! Please write what you have done overall.";
        openFinishModal();
      }
    } else if (state.phase === "break") {
      state.breakRemainingSec -= 1;
      saveCache();
      renderUI();
      if (state.breakRemainingSec <= 0) {
        pauseTimer();
        state.phase = "work";
        saveCache();
        renderUI();
        announcer.textContent = "Break ended! Press Resume or Space to continue your session.";
      }
    }
  }, 1000);

  renderUI();
}

function handleStartPause() {
  if (state.phase === "idle") {
    const workMins = Math.max(1, parseInt(sessionMinsInput.value, 10) || 25);
    const breakMins = Math.max(0, parseInt(breakPoolInput.value, 10) || 0);
    state = {
      phase: "work",
      isRunning: true,
      workTotalSec: workMins * 60,
      workRemainingSec: workMins * 60,
      allowedBreakRemainingSec: breakMins * 60,
      breakTotalSec: 0,
      breakRemainingSec: 0,
      start_date: new Date().toISOString(),
      breaks: []
    };
    announcer.textContent = `Focus session started for ${workMins} minutes.`;
    startTimer();
  } else if (state.isRunning) {
    pauseTimer();
    announcer.textContent = "Timer paused.";
  } else {
    announcer.textContent = "Timer resumed.";
    startTimer();
  }
}

function handleReset() {
  clearInterval(timerId);
  timerId = null;
  clearCache();
  const workMins = Math.max(1, parseInt(sessionMinsInput.value, 10) || 50);
  const breakMins = Math.max(0, parseInt(breakPoolInput.value, 10) || 15);
  state = {
    phase: "idle",
    isRunning: false,
    workTotalSec: workMins * 60,
    workRemainingSec: workMins * 60,
    allowedBreakRemainingSec: breakMins * 60,
    breakTotalSec: 0,
    breakRemainingSec: 0,
    start_date: null,
    breaks: []
  };
  announcer.textContent = "Timer reset.";
  renderUI();
}

function openModal(modal, target) {
  prevFocus = document.activeElement;
  modal.classList.remove("hidden");
  setTimeout(() => target?.focus(), 20);
}

function closeModal(modal) {
  modal.classList.add("hidden");
  prevFocus?.focus();
}

function openBreakModal() {
  const maxMins = Math.floor(state.allowedBreakRemainingSec / 60);
  if (state.phase !== "work" || maxMins < 1) return;
  pauseTimer();
  breakModalInfo.textContent = `Remaining allowed break time: ${maxMins} min`;
  breakChoiceInput.max = maxMins;
  breakChoiceInput.value = Math.min(5, maxMins);
  beforeBreakNote.value = "";
  openModal(breakModal, breakChoiceInput);
}

breakForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const maxMins = Math.floor(state.allowedBreakRemainingSec / 60);
  const chosenMins = Math.min(maxMins, Math.max(1, parseInt(breakChoiceInput.value, 10) || 1));
  const note = beforeBreakNote.value.trim();
  if (!note) return;

  state.allowedBreakRemainingSec -= chosenMins * 60;
  state.breaks.push({ minutes: chosenMins, note, taken_at: new Date().toISOString() });
  state.phase = "break";
  state.breakTotalSec = state.breakRemainingSec = chosenMins * 60;

  closeModal(breakModal);
  announcer.textContent = `Break started for ${chosenMins} minutes.`;
  startTimer();
});

cancelBreakBtn.addEventListener("click", () => {
  closeModal(breakModal);
  startTimer();
});

function openFinishModal() {
  pauseTimer();
  overallDoneNote.value = state.breaks.map((b, i) => `Break ${i + 1}: ${b.note}`).join(" | ");
  openModal(finishModal, overallDoneNote);
}

finishForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const overallText = overallDoneNote.value.trim();
  if (!overallText) return;

  let sessions = [];
  try {
    sessions = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {}

  sessions.push({
    id: `sess-${Date.now()}`,
    description: overallText,
    total_session_time: Math.max(1, state.workTotalSec - state.workRemainingSec),
    start_date: state.start_date || new Date().toISOString(),
    end_date: new Date().toISOString(),
    breaks: state.breaks
  });
  localStorage.setItem(HISTORY_KEY, JSON.stringify(sessions));

  closeModal(finishModal);
  handleReset();
  announcer.textContent = "Session saved to history page.";
});

sessionMinsInput.addEventListener("input", () => {
  if (state.phase === "idle") {
    state.workTotalSec = state.workRemainingSec = Math.max(1, parseInt(sessionMinsInput.value, 10) || 1) * 60;
    renderUI();
  }
});

breakPoolInput.addEventListener("input", () => {
  if (state.phase === "idle") {
    state.allowedBreakRemainingSec = Math.max(0, parseInt(breakPoolInput.value, 10) || 0) * 60;
    renderUI();
  }
});

startPauseBtn.addEventListener("click", handleStartPause);
breakBtn.addEventListener("click", openBreakModal);
finishBtn.addEventListener("click", openFinishModal);
resetBtn.addEventListener("click", handleReset);

document.addEventListener("keydown", (e) => {
  if (!breakModal.classList.contains("hidden")) {
    if (e.key === "Escape") {
      closeModal(breakModal);
      startTimer();
    }
    return;
  }
  if (!finishModal.classList.contains("hidden")) return;
  if (["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) return;

  if (e.code === "Space") {
    e.preventDefault();
    handleStartPause();
  } else if (e.key.toLowerCase() === "b" && !breakBtn.disabled) {
    e.preventDefault();
    openBreakModal();
  } else if (e.key.toLowerCase() === "r") {
    e.preventDefault();
    handleReset();
  }
});

// Restore cached session on load
try {
  const cached = JSON.parse(localStorage.getItem(CACHE_KEY) || "null");
  if (cached && cached.phase !== "idle") {
    state = { ...state, ...cached, isRunning: false };
    sessionMinsInput.value = Math.round(state.workTotalSec / 60);
    breakPoolInput.value = Math.floor(state.allowedBreakRemainingSec / 60);
  }
} catch {
  clearCache();
}
renderUI();