let audioContext = null;

/**
 * Lazily creates or resumes the shared AudioContext.
 * Must be called from a user interaction (such as clicking Start) so later
 * timer-completion alerts are allowed to play while the tab is in the background.
 * @returns {AudioContext | null}
 */
export function unlockAudio() {
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  if (!AudioCtx) {
    return null;
  }
  if (!audioContext) {
    audioContext = new AudioCtx();
  }
  if (audioContext.state === "suspended") {
    audioContext.resume().catch(() => {});
  }
  return audioContext;
}

/**
 * Schedules a single tone with a clean attack and exponential decay envelope.
 * @param {AudioContext} ctx
 * @param {{
 *   frequency: number,
 *   startTime: number,
 *   duration: number,
 *   type: OscillatorType,
 *   gainPeak: number
 * }} opts
 */
function scheduleTone(ctx, { frequency, startTime, duration, type, gainPeak }) {
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();

  osc.type = type;
  osc.frequency.setValueAtTime(frequency, startTime);

  gain.gain.setValueAtTime(0.0001, startTime);
  gain.gain.linearRampToValueAtTime(gainPeak, startTime + 0.015);
  gain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

  osc.connect(gain);
  gain.connect(ctx.destination);

  osc.start(startTime);
  osc.stop(startTime + duration + 0.02);
}

/**
 * Plays a distinct ascending 3-note bell chime when the work timer finishes.
 */
export function playWorkCompleteAlert() {
  const ctx = unlockAudio();
  if (!ctx) {
    return;
  }
  const now = ctx.currentTime;
  const notes = [523.25, 659.25, 783.99]; // C5 -> E5 -> G5
  notes.forEach((frequency, index) => {
    scheduleTone(ctx, {
      frequency,
      startTime: now + index * 0.18,
      duration: 0.45,
      type: "sine",
      gainPeak: 0.25
    });
  });
}

/**
 * Plays a distinct two-pulse descending alert when the break timer finishes.
 * Uses a lower triangle waveform and rhythm so it is clearly distinguishable
 * by ear from the work-complete chime.
 */
export function playBreakCompleteAlert() {
  const ctx = unlockAudio();
  if (!ctx) {
    return;
  }
  const now = ctx.currentTime;
  const pulses = [
    { frequency: 440.0, offset: 0, duration: 0.22 },    // A4
    { frequency: 349.23, offset: 0.28, duration: 0.22 }, // F4
    { frequency: 440.0, offset: 0.62, duration: 0.22 },  // A4
    { frequency: 349.23, offset: 0.9, duration: 0.35 }   // F4
  ];
  pulses.forEach((pulse) => {
    scheduleTone(ctx, {
      frequency: pulse.frequency,
      startTime: now + pulse.offset,
      duration: pulse.duration,
      type: "triangle",
      gainPeak: 0.22
    });
  });
}
