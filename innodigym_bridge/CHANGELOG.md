# Changelog

## 0.4.6
- **Rep-counting & set-boundary reliability fixes** (diagnosed from a real P1 Plus workout where cross-cable counter routing and premature set endings dropped reps):
  - **Release debounce (1.3 s continuous unload)** before auto-ending a set on handle release — brief slack between reps or momentary load dips no longer split a set early and start rest while you keep pulling.
  - **Phantom-set protection:** sets that end with **0 counted reps in under 5 s** are treated as accidental touches/re-grips — the engine returns to `ready` **without logging a set or advancing the set pointer**.
  - **Carry-over rep baseline + early start from rest:** each set's starting counter baseline is the previous set's final counter (and session start for set 1), not the moment `ready` first sees load. Loading the handle during `rest` starts the next set immediately. Reps pulled between sets or during rest are therefore counted toward the upcoming set instead of being silently erased.
  - **Right load state parsed (`P[3]` `right_state_raw`):** `loaded` is now true when **left OR right** motor reports loaded (`loaded_any`); `0C 09` handle-button push events get a 1.5 s grace window against clobbering by an already in-flight stale telemetry poll. Fixes false "released" edges on right-cable exercises.
  - **Workout ticks decoupled from telemetry timeouts:** `09 04` telemetry requests now run in a background task (max **1 in flight**, 0.6 s single-attempt timeout) while `workouts.on_tick` runs on a steady `poll_interval` timer — dropped replies near set end no longer stall ticks for ~3 s or delay auto-unload.
  - **Per-set diagnostics in history/results:** each logged set now includes `start_counter_l/r`, `end_counter_l/r`, `unload_held_s` and `ended_wall` so future reviews can tell machine counter misses apart from app filtering.
  - Recommendation for cross-cable exercises (woodchopper, Bulgarian belt squats): use `rep_source: max` (or default) rather than `left`/`right` because motor L/R counters are per-cable and do not always match anatomical side.

## 0.4.5
- **All six dashboard panels now stack vertically one under another at full width on every screen size** (desktop, tablet and phone). Removed the legacy two-column `.grid-2` wrapper that put Resistance & Mode side-by-side next to Buzzer Volume / Event Log above 900px width.
- Exact linear order: **Connection → Workouts → Resistance & Mode → Buzzer Volume → Event Log → Live Telemetry**.
- Removed CSS `order` reordering overrides so keyboard Tab order matches visual order, and DOM order matches screen order.

## 0.4.4
- **Every dashboard card is now collapsible** — Resistance & Mode and Workouts join Connection, Live Telemetry, Buzzer Volume, and Event Log as uniform collapsible panels.
- **Resistance & Mode**: collapsed by default on first visit (live header shows target `5.0 kg` badge and `Mode: Standard · Unloaded — tap to adjust`, `LOADED — unload first to change`, or `Workout auto-weight ON`); open/closed choice remembered per browser.
- **Workouts**: open by default (Start workout stays above the fold) and remembers your choice — but automatically opens when a workout starts so the active player is never hidden. When collapsed, header shows live phase badge (`READY`/`ACTIVE SET`/`REST`/`COMPLETED`) and exercise/set progress. In Gym view, the outer Workouts header bar is hidden so nothing sits above the player.

## 0.4.3
- **Buzzer Volume and Event Log are now collapsible**, collapsed by default like Connection and Live Telemetry — cutting more mobile scrolling (Buzzer Volume + Event Log + spacer took ~450px when expanded).
- Collapsed headers still show live info: Buzzer Volume shows `Vol <level>` and muted/level hint; Event Log shows recent event count and a single-line preview of the latest event.
- Open/closed preference is remembered per browser (`localStorage`); manual toggles are never touched by SSE updates.

## 0.4.2
- **Live Telemetry is now collapsible** and collapsed by default (cutting ~750px of vertical scrolling on phones). Its collapsed summary bar still shows live values at a glance: load-state badge (`● LOADED` / `○ IDLE` / `○ Offline`) and `Mode · Set X kg · Force L/R kg`. Click to expand for the 6 metric tiles, 30 s force chart and samples table.
- Open/closed preference is remembered on that browser (`localStorage`); expanding immediately draws the chart from the live sample buffer (samples keep buffering while collapsed).

## 0.4.1
- **Connection section auto-collapses when connected** into a compact summary bar (`● Connected · <model>` and `<MAC> · Auto-reconnect on (every 10 min)`). Click to expand anytime — your manual open/close choice is respected until connection state actually changes (live SSE updates never snap it shut while you're using it).
- **Auto-expands when disconnected or connecting**, with a clear status callout and a one-tap primary button:
  - When auto-reconnect is ON: **Connect now** tries your saved gym MAC immediately instead of waiting for the periodic timer.
  - When auto-reconnect is paused (e.g. after pressing **Disconnect**): **Connect & resume auto-connect** both reconnects and re-enables auto-connect.
- **Explicit Disconnect side effects made clear**: Disconnect pauses and saves auto-reconnect off and stops any running workout — now stated in plain text next to Disconnect and in the confirmation toast.
- **Scan results are state-aware**: the machine you are already connected to shows `● Connected` instead of a dead `Connect` button; other machines show **Switch** while connected. Connecting to another MAC is explained up front.
- **Daily section order on desktop & mobile**: removed rigid `1.–6.` numbers and ordered sections **Connection (compact bar) → Workouts → Resistance & Mode (with Buzzer Volume & Event Log) → Live Telemetry & chart** — plan picker sits near the top of the screen when connected, without scrolling past the telemetry chart.
- **Start workout button moved directly under the plan dropdown** (above the automation options and exercise preview list) and the long workout explainer paragraph folded into a collapsible help line — on a 390×844 phone, Start workout now sits around y≈480px instead of >1,800px.
- Polish: symmetric set weight displays as `5.0 kg` instead of wrapping `5.0 / 5.0` with orphaned `kg`; removed `(stored in data dir)` technical wording from auto-connect info.

## 0.4.0
- **Web UI overhaul (Wave 3 — exercise-card plan builder & artwork picker)**:
  - Replaced the flat 30-row per-set table (and its implicit "consecutive identical rows merge" grouping) with **explicit exercise cards**: one card per exercise with nested set rows. Cards never merge or split on save — identical adjacent exercises stay separate exercises.
  - New **Count reps from (`rep_source`)** selector per card (`max`, `min`, `left`, `right`) — Left/Right unilateral plans like WCS can now be built and edited fully in the UI without hand-editing JSON. New plans still preserve `left`/`right` values when opened in Edit.
  - **Artwork dropdown picker** listing your uploaded images/animations and bundled sample images (with live thumbnail preview and friendly labels instead of raw hash filenames), **Upload** button, and **URL…** option for external links. **Mirror** checkbox sits beside the picker at normal checkbox size.
  - Per-card **↑ / ↓** reorder, **Duplicate**, **Remove**, **+ Add set**, per-set duplicate/remove, and **Set all = #1** to copy set 1 values to all sets.
  - **+ Mirrored twin** (per card) and **+ Add L/R pair** (toolbar) generate opposite-side unilateral entries automatically: swaps `L (lewa)` ↔ `P (prawa)` / `L` ↔ `R` naming, flips `rep_source` `left`↔`right`, and flips `image_mirror`.
  - Sticky **Save plan / Cancel** bar stays visible at the bottom while editing long plans. Full-resistance-mode labels and 44–48px touch targets; mobile card layout fits 390px screens without horizontal page scrolling.
  - `GET /api/workouts` now also returns top-level `images` (bundled + uploaded artwork with `name`, `origin`, `label`, `url`) for the picker.
  - Updated `DOCS.md` and README for Gym view, HUD, card builder, and safety behavior.

- **Web UI overhaul (Wave 2 — Gym view, sticky HUD & gym-floor controls)**:
  - **Sticky top HUD** on every screen: bridge link health (`● Live` / `⚠ Stale`), cable `LOADED`/`IDLE` state, target kg/cable, **Gym view** toggle, and an always-reachable one-tap **Unload** button (no confirmation, visually distinct from Load).
  - **Stream staleness detection**: if no live update arrives from the bridge for >5 s (Wi-Fi drop, bridge restart, phone sleep), HUD shows `⚠ Stale` and a persistent warning bar — even if BLE still reports Connected. Recovers automatically when updates resume.
  - **Gym view** activates automatically whenever `workout.phase !== 'idle'` (or manually via the HUD `Gym view` toggle): setup panels are hidden, workout controls move to the top, and the exercise image/GIF/animated SVG is displayed large on a light backing for legibility (side-by-side with stats on desktop; sized to fit one phone screen on mobile).
  - **Active player polish**: only phase-relevant primary buttons are shown (`Begin set now`/`Load now` in ready, `Finish set & Unload` in active, `Skip rest` in rest); new **Skip set** button (ready/rest); `Up next:` label during rest; prominent target kg/mode/rep-source line; live left/right machine rep breakdown; elapsed workout time; phase-irrelevant `Load now` hidden outside `ready`.
  - **Completion summary**: duration, sets met target, total reps, volume (kg×reps), and per-exercise aggregation replace the live rep/rest cards (raw set table tucked into a details block).
  - **Screen Wake Lock** while a workout/Gym view is active, browser audio unlocked on any tap/key press and resumed on tab return, **3-2-1 rest countdown beeps**, rest urgency highlight, and haptic vibration cues where supported.
  - **Manual weight controls**: disabled while LOADED with inline reason (`Unload first…`) and while guided auto-weight owns target weight; weight/mode form stays synced to machine state when you aren't editing it; new `−1 / −0.5 / +0.5 / +1` kg stepper buttons.
  - Workout API snapshot now includes live `reps_l` and `reps_r` per-set deltas.

- **Web UI overhaul (Wave 1 — visual bugs, feedback & daily picker safety)**:
  - Fixed CSS bug where `PAUSED` badge stayed visible during active sets (`[hidden]` rule).
  - Restored large hero rep/rest numbers (`.metric dd.wo-hero` specificity) and valid `<dl>` markup.
  - Fixed mobile layout overflow and oversized builder checkboxes; fixed broken auto-connect label wrapping on phones.
  - Action confirmations/errors now appear as a fixed bottom toast in the current viewport (errors persist until dismissed with `role="alert"`; successes auto-hide after 5 s), so refusals are never missed off-screen.
  - Delete plan and Stop workout now ask for confirmation (Unload stays instant with no confirmation). Delete styled as danger.
  - `aria-invalid` is only set for real input validation errors, not server/BLE refusals.
  - Saved workout plans are listed above Starter plans and your last-selected plan is remembered in `localStorage` (so returning users don't accidentally start the 5 kg Starter Push instead of their own plan).
  - Import/Export controls folded into a labeled collapsible section; plan preview summarizes varied sets accurately; workout history renders immediately and shows duration + per-exercise breakdown.
  - Safety buttons no longer show raw protocol hex codes on their labels (moved to tooltips); Unload uses a distinct high-contrast amber style instead of sharing red with Load.
  - **Finish set & Unload** now also works while paused (safely unloads first, then logs the set and starts rest).

## 0.3.5
- **Auto-connect & auto-reconnect settings in App Configuration**:
  - New App option **`auto_connect`** (default `true`): connect automatically when the app starts (including after **app updates and restarts**) and keep reconnecting while disconnected. Set to `false` to turn auto-connect off completely.
  - New App option **`reconnect_interval_min`** (default `10` minutes): how often to retry reconnecting while disconnected. Set to `0` to disable periodic retries (startup auto-connect still runs).
- **Remembers your gym across updates without changing App `address`**: every successful manual connection in the web UI saves the gym's BLE address to `/data/bridge_state.json` (persistent Supervisor `/data`), and on startup the bridge connects to `address` option if set, otherwise that remembered address. Works whether connecting via local BlueZ or ESPHome Bluetooth proxy.
- Explicit **Disconnect** in the web UI pauses auto-reconnect until the next manual Connect (or app restart with `auto_connect: true`, since the App option is authoritative on startup). Clean App restarts never clear auto-connect state.
- Connection card in web UI now shows an **Auto-connect & auto-reconnect** checkbox and the current target address + interval. HTTP API: `POST /api/autoconnect` (`enabled`, `address`, `name_hint`, `interval_s`, `connect_now`) and `auto_connect` block in `/api/state`.

## 0.3.4
- **Self-contained ZIP workout archives (plans + images/animations)**:
  - **Export selected (.zip)** and **Export all (.zip)** now download a `.zip` archive containing `workouts.json` **plus every referenced image/animation file** (`images/...` — SVGs, animated GIFs, WebPs, PNGs) so exports work on another bridge with zero broken images!
  - **Import ZIP / JSON…** accepts either a `.zip` archive or a `.json` file in one button: ZIP imports restore the image files into `/data/images/` and link plans to them automatically (reusing identical files already present, and renaming colliding filenames with different content so nothing on your server is overwritten accidentally).
  - **Export JSON** button still gives plain `.json` plan definitions without images when you want that.
  - Security: zip-slip and zip-bomb protection, magic-byte verification on raster images (stored byte-identical so GIF/WebP animations stay intact), SVG sanitizer on archived SVGs, and full pre-validation of both plans and images before anything is written (an invalid item in the archive writes nothing).

## 0.3.3
- **Workout Import / Export (JSON)**:
  - **Export selected** downloads one plan as JSON (works on starter plans too, exported as editable copies); **Export all** downloads all your saved custom plans into `innodigym-workouts-export.json`.
  - **Import JSON…** loads an exported `.json` file (or single plan / array via API) with a duplicate-ID mode selector: **Rename duplicates** (default — never overwrites your plans), **Skip duplicates**, or **Overwrite same ID**.
  - Imports are validated **atomically** (an invalid plan anywhere in the file rejects the whole file with an error message and imports nothing), keep `image`, `image_mirror`, `rep_source`, weights/reps/rests, and persist to `/data/workout_plans.json` across restarts and updates.
  - HTTP API: `GET /api/workouts/export` (`?id=`, `?presets=1`) and `POST /api/workouts/import` (`?on_conflict=` or body field, accepts envelope/list/single plan/`{"data": ...}`).

## 0.3.2
- **Mirror artwork option**: new per-exercise `image_mirror` boolean (`Mirror` checkbox in each row of the plan editor). Flips images, GIFs, WebPs, and SVGs horizontally via CSS `scaleX(-1)` — animations keep playing uninterrupted, motion arrows mirror too, and captions stay unflipped.
- Works per exercise entry, so L (left) and P (right) rows in a plan can have different mirror settings and are never merged by the editor. Also mirrored in plan preview thumbnails.

## 0.3.1
- **Animated SVG exercise images** (SMIL `animate`/`animateTransform`/`animateMotion` and inline CSS `@keyframes`): upload `.svg` in the plan editor or via `POST /api/images/upload` (`Content-Type: image/svg+xml`) and reference as `"image": "<name>.svg"` in workout plans.
- SVG safety hardening: allowlist XML sanitizer strips scripts, event handlers, external `href`s, `foreignObject`, DTD/entities, and non-geometry animations on upload; `.svg` responses are served with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'` and `X-Content-Type-Options: nosniff`.
- Animated WebP images remain fully supported (and are packaged in Python wheels alongside PNG/GIF).

## 0.3.0
- **Exercise reference images & animated GIFs**: set a per-exercise `image` (uploaded file, bundled image, external URL, or data URI). Workout player shows a large reference card (switches to the next exercise's image during rest) without restarting GIFs on SSE updates, and the plan preview shows thumbnails.
- **Upload images/GIFs from the plan editor**: new Image / GIF column with file upload (`POST /api/images/upload`, max 4 MB, PNG/JPEG/GIF/WebP verified by magic bytes) and `GET /api/images/{name}` serving. Uploaded files are stored byte-for-byte in Supervisor `/data/images/`, so animated GIF loops survive unchanged and persist across app updates.
- Bundled 5 looping animated reference GIFs (+ PNG stills) for the WCS P1 Plus routine (`wcs_hip_hinge_cable`, `wcs_bulgarian_belt`, `wcs_one_arm_row`, `wcs_woodchopper`, `wcs_hip_abduction`).
- Plan editor now preserves per-exercise `rep_source` (left/right/min/max) and image when editing plans (previously editing a plan reset `rep_source` to `max`).
- `/api/state` now reports bridge `version`.

## 0.2.0
- Guided **Workouts**: starter plans + custom plan builder/editor, per-set weights/dropsets, automatic target weight setting between sets while unloaded, handle-button load/release detection, rep tracking from machine counter deltas, rest timers with skip, optional opt-in auto-unload on target reps, per-session set logging with peak force, and session history.
- Plans and workout history persist in Supervisor `/data` (`workout_plans.json`, `workout_history.json`) — survive app updates and container rebuilds.
- ESPHome proxy connect timeouts return fast clean errors; duplicate concurrent connect attempts rejected immediately; Home Assistant Ingress sidebar UI support.

## 0.1.0
- Initial release of the Innodigym Bridge App (HAOS / Supervised).
- Supports ESPHome Bluetooth proxy (via `bleak-esphome` + `aioesphomeapi` over TCP 6053 with optional Noise PSK) OR local BlueZ Bluetooth via host D-Bus.
- Embedded web UI via Home Assistant Ingress (relative API URLs, Ingress-safe CSRF checks, SSE fallback polling) plus direct HTTP port 8088.
- Bundled `innodigym_ble` protocol/client/bridge; `allow_load` off by default; clean shutdown unloads and disconnects.
