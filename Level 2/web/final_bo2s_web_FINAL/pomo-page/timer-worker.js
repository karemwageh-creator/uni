let tickIntervalId = null;
let targetTimeoutId = null;

function clearTimers() {
  if (tickIntervalId !== null) {
    clearInterval(tickIntervalId);
    tickIntervalId = null;
  }
  if (targetTimeoutId !== null) {
    clearTimeout(targetTimeoutId);
    targetTimeoutId = null;
  }
}

self.addEventListener("message", (event) => {
  const msg = event.data;
  if (!msg || typeof msg !== "object") {
    return;
  }

  if (msg.type === "start") {
    clearTimers();

    tickIntervalId = setInterval(() => {
      self.postMessage({ type: "tick" });
    }, 250);

    if (typeof msg.remainingMs === "number") {
      const delay = Math.max(0, msg.remainingMs);
      targetTimeoutId = setTimeout(() => {
        self.postMessage({ type: "tick" });
      }, delay);
    }
  } else if (msg.type === "stop") {
    clearTimers();
  }
});
