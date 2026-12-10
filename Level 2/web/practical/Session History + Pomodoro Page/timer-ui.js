const SVG_NS = "http://www.w3.org/2000/svg";
const RING_RADIUS = 92;
const RING_CIRCUMFERENCE = 2 * Math.PI * RING_RADIUS;

// Segment bitmasks for digits 0-9: [a, b, c, d, e, f, g]
//   a
// f   b
//   g
// e   c
//   d
const DIGIT_SEGMENTS = {
  "0": [1, 1, 1, 1, 1, 1, 0],
  "1": [0, 1, 1, 0, 0, 0, 0],
  "2": [1, 1, 0, 1, 1, 0, 1],
  "3": [1, 1, 1, 1, 0, 0, 1],
  "4": [0, 1, 1, 0, 0, 1, 1],
  "5": [1, 0, 1, 1, 0, 1, 1],
  "6": [1, 0, 1, 1, 1, 1, 1],
  "7": [1, 1, 1, 0, 0, 0, 0],
  "8": [1, 1, 1, 1, 1, 1, 1],
  "9": [1, 1, 1, 1, 0, 1, 1]
};

// Polygons in a 40x72 coordinate box per digit
const SEGMENT_POLYGONS = [
  "7,3 33,3 29,9 11,9",     // a (top)
  "34,5 37,8 37,33 34,35 31,31 31,10", // b (top-right)
  "34,37 37,39 37,64 34,67 31,62 31,41", // c (bottom-right)
  "7,69 11,63 29,63 33,69", // d (bottom)
  "6,37 9,41 9,62 6,67 3,64 3,39", // e (bottom-left)
  "6,5 9,10 9,31 6,35 3,33 3,8", // f (top-left)
  "8,36 11,33 29,33 32,36 29,39 11,39" // g (middle)
];

const SEGMENT_ON_COLOR = "#111111";
const SEGMENT_OFF_COLOR = "#e6e6e6";

/**
 * Formats whole seconds as MM:SS, or HH:MM:SS when duration is >= 1 hour.
 * @param {number} totalSeconds
 * @returns {string}
 */
export function formatDuration(totalSeconds) {
  const clamped = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(clamped / 3600);
  const minutes = Math.floor((clamped % 3600) / 60);
  const seconds = clamped % 60;

  const pad = (n) => String(n).padStart(2, "0");
  if (hours > 0) {
    return `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
  }
  return `${pad(minutes)}:${pad(seconds)}`;
}

/**
 * Formats a session total in human-friendly HH:MM:SS for summary display.
 * @param {number} totalSeconds
 * @returns {string}
 */
export function formatTotalTime(totalSeconds) {
  const clamped = Math.max(0, Math.floor(totalSeconds));
  const hours = Math.floor(clamped / 3600);
  const minutes = Math.floor((clamped % 3600) / 60);
  const seconds = clamped % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
}

function createSvgElement(tag, attrs = {}) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) {
    el.setAttribute(key, String(value));
  }
  return el;
}

/**
 * Creates the controller that renders and updates both Circular and Seven-Segment
 * timer displays using pure SVG attributes (no CSS dependencies).
 */
export function createTimerDisplay({
  circularContainer,
  circularProgressCircle,
  circularTimeText,
  sevenSegmentContainer,
  sevenSegmentSvg
}) {
  let currentStyle = "circular";
  let lastSevenSegmentLayout = "";
  let digitGroups = [];

  // Initialize circular ring geometry
  circularProgressCircle.setAttribute("r", String(RING_RADIUS));
  circularProgressCircle.setAttribute("stroke-dasharray", String(RING_CIRCUMFERENCE));
  circularProgressCircle.setAttribute("stroke-dashoffset", "0");

  function rebuildSevenSegmentLayout(timeText) {
    while (sevenSegmentSvg.firstChild) {
      sevenSegmentSvg.removeChild(sevenSegmentSvg.firstChild);
    }
    digitGroups = [];

    const DIGIT_WIDTH = 44;
    const COLON_WIDTH = 16;
    const PADDING = 10;

    let x = PADDING;
    for (const ch of timeText) {
      if (ch === ":") {
        const topDot = createSvgElement("circle", {
          cx: x + COLON_WIDTH / 2,
          cy: 26,
          r: 3.5,
          fill: SEGMENT_ON_COLOR
        });
        const bottomDot = createSvgElement("circle", {
          cx: x + COLON_WIDTH / 2,
          cy: 50,
          r: 3.5,
          fill: SEGMENT_ON_COLOR
        });
        sevenSegmentSvg.appendChild(topDot);
        sevenSegmentSvg.appendChild(bottomDot);
        x += COLON_WIDTH;
      } else {
        const g = createSvgElement("g", {
          transform: `translate(${x}, 6)`
        });
        const polygons = SEGMENT_POLYGONS.map((points) => {
          const poly = createSvgElement("polygon", {
            points,
            fill: SEGMENT_OFF_COLOR
          });
          g.appendChild(poly);
          return poly;
        });
        sevenSegmentSvg.appendChild(g);
        digitGroups.push(polygons);
        x += DIGIT_WIDTH;
      }
    }

    const totalWidth = x + PADDING;
    const totalHeight = 84;
    sevenSegmentSvg.setAttribute("viewBox", `0 0 ${totalWidth} ${totalHeight}`);
    sevenSegmentSvg.setAttribute("width", String(totalWidth));
    sevenSegmentSvg.setAttribute("height", String(totalHeight));
    lastSevenSegmentLayout = timeText.replace(/\d/g, "0");
  }

  function renderSevenSegmentDigits(timeText) {
    const layoutSignature = timeText.replace(/\d/g, "0");
    if (layoutSignature !== lastSevenSegmentLayout) {
      rebuildSevenSegmentLayout(timeText);
    }

    let digitIndex = 0;
    for (const ch of timeText) {
      if (ch === ":") {
        continue;
      }
      const mask = DIGIT_SEGMENTS[ch] || DIGIT_SEGMENTS["0"];
      const polygons = digitGroups[digitIndex];
      if (polygons) {
        for (let i = 0; i < 7; i += 1) {
          polygons[i].setAttribute("fill", mask[i] ? SEGMENT_ON_COLOR : SEGMENT_OFF_COLOR);
        }
      }
      digitIndex += 1;
    }
    sevenSegmentSvg.setAttribute("aria-label", `Remaining time ${timeText}`);
  }

  function setStyle(style) {
    currentStyle = style === "seven-segment" ? "seven-segment" : "circular";
    circularContainer.hidden = currentStyle !== "circular";
    sevenSegmentContainer.hidden = currentStyle !== "seven-segment";
  }

  function render(remainingMs, totalDurationMs) {
    const remainingSeconds = Math.ceil(Math.max(0, remainingMs) / 1000);
    const formatted = formatDuration(remainingSeconds);

    // Update circular ring (depletes from full to empty as remainingMs drops to 0)
    const ratio = totalDurationMs > 0
      ? Math.max(0, Math.min(1, remainingMs / totalDurationMs))
      : 0;
    const dashOffset = RING_CIRCUMFERENCE * (1 - ratio);
    circularProgressCircle.setAttribute("stroke-dashoffset", dashOffset.toFixed(2));
    circularTimeText.textContent = formatted;
    circularContainer.setAttribute("data-remaining", formatted);

    // Update seven-segment display
    renderSevenSegmentDigits(formatted);
    sevenSegmentContainer.setAttribute("data-remaining", formatted);
  }

  return {
    setStyle,
    render
  };
}
