# Pomodoro Timer – Feature Spec

A focus timer with preset and custom work/break cycles, session history, and audible alerts.

---

## 1. Work Modes

| Mode | Work | Break | Notes |
| ------ | ------ | ------- | ------- |
| **Standard** | 50 min | 10 min | Default mode |
| **Quick** | 25 min | 5 min | Classic Pomodoro |
| **Custom** | User-defined | User-defined | Set in `HH:MM` format |

### Custom Mode

- The user sets the **work duration** in `HH:MM` format (e.g. `01:30`).
- The user sets the **break duration** in `HH:MM` format (e.g. `00:15`).
- Both values must be greater than `00:00`.

### Mode Locking

- The mode is **locked while a cycle is in progress**; it cannot be changed mid-cycle.
- To use a different mode, the user must **end the current cycle** and start a new one.
- When starting a new cycle after ending one, the user **can pick a different mode** for it.

---

## 2. Session Flow

A **session** consists of one or more **cycles**. Each cycle is one work period followed by one break period.

```
Start → Work → Break → "Continue with another cycle?"
                           ├─ Yes → Work → Break → ...
                           └─ No  → End Session → Write description → Save
```

1. The user selects a mode and starts the timer.
2. The work timer runs, followed by the break timer.
3. When the break ends, the app asks: **"Continue the session with another cycle?"**
   - **Yes** – a new cycle begins.
   - **No** – the session ends and the user is prompted to write a description.

### Ending a Cycle Early

While a cycle is running, the user can press **End Cycle**. The app then asks the user to choose:

| Choice | Result |
|--------|--------|
| **End cycle completely** | The current cycle ends with no break, and a new cycle starts. The session continues. |
| **Skip to break** | The work period ends immediately and the break timer starts, running for the **full break duration** of the current mode. |

- Time already spent in the ended cycle still counts toward the session total.
- Ending a cycle never ends the session.

---

## 3. Timer Controls

| Control | Behavior |
| --------- | ---------- |
| **Start** | Begins the countdown for the current phase |
| **Pause** | Freezes the countdown; Start resumes it |
| **Reset** | Resets the current phase timer to its full duration |
| **End Cycle** | Prompts the user to choose **End cycle completely** or **Skip to break**; the session continues |
| **End Session** | Ends the whole session at any point (including mid-cycle) and triggers the End Session flow |

---

## 4. End Session

Ending a session (manually, at any point, or by declining another cycle) saves it to **session history**.

### Saved Data

| Field | Description |
| ------- | ------------- |
| `id` | Unique identifier, generated with `crypto.randomUUID()` |
| `start_date` | When the session started, ISO 8601 in UTC |
| `end_date` | When the session ended, ISO 8601 in UTC |
| `total_session_time` | Total elapsed time in whole **seconds**, including paused time |
| `description` | Free-text summary written by the user |

### Description Prompt

- Shown after **every** session ends, including sessions ended mid-cycle.
- The description is required before the session is saved.
- The user writes a short description of what they worked on.

---

## 5. Timer UI

The countdown is displayed in one of two styles:

- **Circular** – a ring that depletes as time runs out
- **Seven-segment** – a digital-clock-style display

### Behavior

- The user can **switch styles at any time**, including while a timer is running.
- Switching styles must not affect the running timer.
- The chosen style is **remembered across sessions and projects**, so it is the same the next time the app is opened.

---

## 6. Alert Sound Effects

- Play an alert when the **work timer** finishes.
- Play an alert when the **break timer** finishes.
- The two alert sounds must be **different from each other**, so the user can tell by ear whether work or break has ended.

---

## 7. Background Behavior and Closing

- The timer **keeps running** when the user leaves the timer page, for example by switching tabs or opening other pages of the app.
- Alerts still play when a timer finishes while the user is elsewhere in the app.
- When the user tries to **close the app while a session is in progress** (timer running, paused, or waiting at the "continue with another cycle?" prompt), a **warning message** is shown first.
- If the user closes the app anyway, the session is **lost**. There is **no crash recovery**: an unfinished session is never restored on the next visit.
