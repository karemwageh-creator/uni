# Pomodoro Timer – Implementation Details

Companion to `pomodoro-spec.md`. The spec says **what** the app does; this document says **how** it is built and how session data is stored.

---

## 1. Constraints

- **Pure front end.** There is no backend.
- **Plain HTML and JavaScript only.** No frameworks or libraries.
- **No CSS for now.** A unified design for the web app will be applied later, so markup must not depend on styling.
- **Multi-page app.** This page is the timer. A separate page, built by another developer, views the saved session data.
- **Scope of this page:** run the timer and store the session data. Displaying the data is the viewer page's job.

---

## 2. Session Data

One record is created when a session ends, after the user writes the description.

| Field | Type | Description |
| ------- | ------ | ------------- |
| `id` | string | Unique identifier, generated with `crypto.randomUUID()` |
| `start_date` | string | When the session started, ISO 8601 in UTC |
| `end_date` | string | When the session ended, ISO 8601 in UTC |
| `total_session_time` | number | Total elapsed time in whole **seconds**, including paused time |
| `description` | string | Free-text summary written by the user |

### Example

```json
{
  "id": "3f1b9c2e-7a54-4e0b-9d1a-5c8e2b6f4a10",
  "start_date": "2026-12-07T09:30:00Z",
  "end_date": "2026-12-07T10:55:00Z",
  "total_session_time": 5100,
  "description": "Worked on the quarterly report."
}
```

### Format Decisions

- **Dates:** ISO 8601 in UTC. They are unambiguous and easy to parse.
- **Duration:** a number of seconds, not an `HH:MM` string. The `HH:MM` format is only used for custom mode input in the UI.
- **Fixed format:** the record format will not change (university project), so there is no version field.

---

## 3. Storage Strategy

Session data is stored in the browser's `localStorage`, serialized as JSON. There are no files on disk.

### 3.1 Why `localStorage`

- Both pages (timer and viewer) are served from the same origin, so they **share the same `localStorage`**.
- The timer page writes sessions; the viewer page reads them directly. Neither page needs to load data from files.
- It is built in, synchronous, and needs no setup. Session records are tiny, so the roughly 5 MB limit is not a concern.

### 3.2 Keys

All keys use the prefix `pomodoro:` so the app does not collide with other projects on the same origin.

| Key | Contents |
|-----|----------|
| `pomodoro:sessions` | JSON array of session records, holding the **full history** |
| `pomodoro:ui_style` | `"circular"` or `"seven-segment"` |

### 3.3 Saving a Session

1. The session ends and the user writes the description.
2. The page reads the existing array from `pomodoro:sessions` (or starts with an empty array if there is none).
3. The new record is appended to the array.
4. The array is written back to `pomodoro:sessions`.

### 3.4 Contract with the Viewer Page

- **Key:** `pomodoro:sessions`
- **Value:** a JSON array of records in the format from section 2, in the order they were saved
- **Writer:** only the timer page adds sessions
- **Reader:** the viewer page reads the array (see Open Decisions for deleting and editing)
- **Live updates (optional):** if both pages can be open at once, the viewer can listen for the browser's `storage` event to refresh when a new session is saved

---

## 4. Timer Persistence and Closing

### 4.1 Timer State

- The timer is based on **timestamps, not tick counting**. The app stores when the current phase started, the mode, the current phase, whether it is paused (and how long it has been paused), and the session start date. The remaining time is calculated from the current clock whenever it is needed.
- This keeps the timer correct when the page is hidden (browsers slow down timers in background tabs) or reloaded.
- The state is kept in **`sessionStorage`** under the key `pomodoro:active_session`. It survives navigation and reloads within the same tab, and it is **wiped when the tab is closed**. This gives the required behavior with no extra work: closing the app ends the session and nothing is restored later, so there is **no crash recovery**.
- `sessionStorage` is per tab, so the running timer is not visible to other tabs.
- When a session ends, `pomodoro:active_session` is cleared and the record is saved to `pomodoro:sessions` as described in section 3.
- `total_session_time` can be calculated as `end_date` minus `start_date`, since paused time counts.

### 4.2 Keeping the Timer Running Across Pages

**Decision: the viewer page opens in a new tab.**

- The timer page stays open in its own tab and keeps running while the user looks at the viewer page.
- The timer page never navigates away in its own tab, so its JavaScript and alerts keep working.
- Any link from the timer page to the viewer page must open a **new tab**.
- The viewer page needs no timer code, so nothing has to be coordinated with the viewer developer beyond the data format.
- The viewer page should **not link back to the timer page**. A link back would open a second timer page with no running session, and the user could start a second timer by accident.

### 4.3 Closing Warning

- Implemented with the browser's `beforeunload` event.
- Active only while a session is in progress. It is removed when the session ends.
- The browser shows its **own generic message**. A custom message cannot be set in modern browsers.
- Browsers only show it if the user has interacted with the page, which pressing Start already satisfies.
- It also appears on reloads. Because the viewer opens in a new tab, opening it never triggers the warning.

### 4.4 Background Tab Limitations

- Browsers throttle ordinary timers in hidden tabs, so an alert could be **late** (up to about a minute in the worst case). A Web Worker for the timing can reduce this.
- Browsers may block sound until the user has interacted with the page. Pressing Start on the timer page counts, so alerts can play while the user is in another tab.

---

## 5. Requirements and Limitations

- **Same origin.** Both pages must be served from the same protocol, host and port, or they will not see each other's data.
- **Use a local server, not `file://`.** Opening pages straight from disk is unreliable for `localStorage` sharing. Run a simple static server (for example `python -m http.server` or the VS Code Live Server extension) and open the app through `http://localhost`.
- **Data lives in one browser on one device.** It is lost if the user clears site data, and it is not visible from other browsers.
- **`localStorage` can fail** in private browsing or when storage is full or disabled. Reads and writes must be wrapped in error handling, and the user must be warned if a session could not be saved.
- **A session is saved only when it ends.** Closing the app mid-session loses that session by design (see section 4).

---

## 6. Open Decisions

- [ ] **Deleting and editing sessions.** Not decided yet. If the viewer page only displays sessions, the append-only array above is enough. If sessions can be deleted or edited, the viewer would need to write to `pomodoro:sessions` too, and records are found by `id`. This should be agreed with the viewer developer.
- [ ] **Serving the page.** Which local server or static host will be used for development and for the demo.
