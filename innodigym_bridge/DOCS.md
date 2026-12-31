# Innodigym Bridge — Documentation

This app runs the `innodigym-web` server (from the `innodigym-ble` project) inside Home Assistant OS / Supervised as a container App.

## What it gives you
- Live gym telemetry (force L/R, set weight L/R, reps, position, velocity, load state) via HTTP JSON and Server-Sent Events (`/api/state`, `/api/events`).
- A web UI with a live force chart, weight/mode setting while unloaded, **Unload (`05 02`)**, volume, and an optional confirmation-gated **Load (`05 04`)** button. All six dashboard cards stack vertically one under another at full width in a single column — **Connection, Workouts, Resistance & Mode, Buzzer Volume, Event Log, Live Telemetry** — and are collapsible with live summary values in each header and per-browser memory of your open/closed choices. Connection auto-collapses when connected; Workouts defaults open and auto-opens when a workout starts; Resistance & Mode, Live Telemetry, Buzzer Volume, and Event Log default collapsed on first visit.
- A standard backend URL for the **Innodigym** Home Assistant custom integration, HA's **Innodigym** LLM Tool Provider, and the `innodigym-mcp` MCP server.

## Option A — Using an ESPHome Bluetooth Proxy (recommended for most HA boxes)

Most mini-PCs / HA boxes don't have good Bluetooth signal to the gym (or no BT adapter at all). An ESP32 running ESPHome **Bluetooth Proxy** placed near the gym solves that.

### ESP32 requirements
- ESPHome `bluetooth_proxy:` enabled with **active connections** supported (advertisement-only `passive` proxies cannot connect GATT or write commands).
- Native API reachable on TCP port `6053` from the HA host.
- If `api.encryption.key` (Noise) is set in your ESPHome YAML, put that exact base64 key in **`esphome_noise_psk`**. If the proxy uses no encryption, leave `esphome_noise_psk` blank.
  - Note: `bleak-esphome` connects with `noise_psk` (or unencrypted); legacy plaintext `api.password` is not used.
- The ESP proxy must be **within Bluetooth range of the P1 gym** and have **free BLE connection slots** (ESPHome default is usually 3–5 slots; close other clients using the proxy if slots are full).

### App settings
- `esphome_proxy`: ESP32 IP or hostname (e.g. `192.168.2.50` — `:6053` suffix optional).
- `esphome_noise_psk`: Noise encryption key (masked field in UI; never returned by `/api/state`).
- `address`: your gym's BLE MAC, or leave blank to auto-find.

**Leave `esphome_proxy` blank to use local Bluetooth instead.**

## Option B — Using Bluetooth on the Home Assistant host

- Leave `esphome_proxy` blank.
- The app uses BlueZ over host D-Bus (`host_dbus: true` is set in `config.yaml`).
- Requires working Bluetooth hardware on the HA machine within range of the gym.
- `apparmor: false` is set because BlueZ GATT D-Bus socket mediation commonly trips default AppArmor profiles on BLE add-ons. **Protection mode stays ON** (`full_access` is not requested).

## Configuration options

| Option | Default | Description |
|---|---|---|
| `address` | `""` | BLE MAC of gym (auto-connects on startup). Empty = auto-find a unique nearby Innodigym machine. |
| `name_hint` | `"P1 Plus"` | Advertised name hint (`P1 Plus` / `P1 Max` / `P1 Lite`). |
| `auto_connect` | `true` | Auto-connect to the gym on app startup (also after updates/restarts) and auto-reconnect while disconnected. Set `false` to disable completely. |
| `reconnect_interval_min` | `10` | Minutes between auto-reconnect attempts while disconnected (default 10 min). Set `0` to disable periodic retries (startup auto-connect still runs). |
| `allow_load` | `false` | Enables remote Load (`05 04`) button in UI and `/api/load`. Off by default. |
| `force_limits` | `false` | Allow target weights below machine's UI minimum (hard max 75 kg/cable still applies). |
| `esphome_proxy` | `""` | ESPHome proxy IP/hostname. Blank = local BlueZ Bluetooth. |
| `esphome_noise_psk` | `""` | Noise encryption key (`api.encryption.key`), masked in UI. |

After changing options, **restart the app** (Supervisor offers *Restart* after saving).

## Using with the Innodigym Home Assistant integration & Assist Tool Provider

1. Install the companion HACS integration from **https://github.com/Aulos/homeassistant-innodigym** (v0.2.0+ gives you both entities and the native **Innodigym** Tool Provider chip).
2. Point its **Bridge URL** at this app:
   - If already added pointing elsewhere (e.g. `http://192.168.2.18:8080`), use **Settings → Devices & Services → Innodigym → ⋮ menu → Reconfigure** and enter `http://<HA-host-IP>:8088` (e.g. `http://192.168.2.2:8088`).
   - If not added yet: **Settings → Devices & Services → Add Integration → Innodigym** and enter `http://<HA-host-IP>:8088`.
3. Reconfigure reloads the integration itself — entities, automations and LLM API keep working.

### Important: one BLE central at a time
An Innodigym P1 serves **one BLE connection cleanly**. Before starting this app with BLE enabled:
- Stop any `innodigym-web` process running on another PC (e.g. `192.168.2.18:8080`).
- Close INNODIGYM / VT Fit phone apps.
- Make sure no other Home Assistant integration connects directly to the P1's BLE MAC.

## Auto-connect after updates & 10-minute reconnect loop (App v0.3.5+)
You can configure this in **two ways** (both survive app updates):
1. **App Configuration tab (Supervisor options)** — two settings control the policy on startup:
   - `auto_connect` (`true` by default): enables startup auto-connect and auto-reconnect while disconnected. Set to `false` and restart the app to turn it off completely.
   - `reconnect_interval_min` (`10` by default): how many minutes between reconnect attempts while the gym is disconnected. Set `0` to disable periodic retries (startup connect still happens).
   - `address` (optional): if you put your gym's BLE MAC here, startup auto-connect uses this exact MAC. You can leave `address` blank and still get auto-connect (see below).
2. **Automatic last-connected memory (recommended — zero App options editing needed for the MAC)**:
   - Whenever you click **Connect** and it succeeds in the web UI (or call `/api/connect`), the bridge saves that gym's BLE address and name to **`/data/bridge_state.json`** inside Supervisor's persistent `/data` volume (the same place your workout plans live).
   - On every app restart or app update, if `auto_connect` is enabled, the bridge auto-connects to `address` option (if non-empty), otherwise to the remembered address from `/data/bridge_state.json`.
   - Because `/data` survives app updates, reconnects also work automatically **after every app update** — you never need to click Connect by hand again.
- **Disconnect button behavior**: clicking **Disconnect** in the web UI unloads resistance safely, disconnects BLE, and **pauses auto-reconnect** for the running session so the bridge doesn't immediately reconnect against your wish. Clicking **Connect** manually re-enables auto-connect, and restarting the app re-applies `auto_connect` from App Configuration (`true` by default).
- **Works with both Bluetooth modes**: local BlueZ (`esphome_proxy` blank) and ESPHome Bluetooth proxy (`esphome_proxy` set — reconnect calls go through the same proxy link).
- **API / UI**: The **Connection** card auto-collapses into a one-line summary when connected (click to expand; stays open if you opened it yourself) and auto-expands when disconnected. Disconnected view offers a one-tap **Connect now** (or **Connect & resume auto-connect** if auto-reconnect was paused by a manual Disconnect). It also has an **Auto-connect & auto-reconnect** checkbox and shows the saved target address and interval. `GET /api/state` includes `auto_connect` (`enabled`, `address`, `interval_s`, `active`). `POST /api/autoconnect` accepts `{"enabled": true, "address": "AA:BB:CC:DD:EE:FF", "name_hint": "P1 Plus", "interval_s": 600, "connect_now": true}` to set/save target and trigger an immediate connection attempt (`interval_s` in seconds: `600` = 10 min).

## Guided Workouts & Gym View (App v0.2.0+, redesigned in v0.4.0)
Open the **Workouts** section on the bridge web page (or `Innodigym` sidebar panel):
- Pick a plan from **Saved plans** (listed first, and your last-selected plan is remembered on that browser) or **Starter plans**. **Delete** asks for confirmation.
- **Gym view** (auto-active whenever a workout is running, or toggled anytime with the **`⛶ Gym`** button in the sticky top bar):
  - Hides setup/diagnostics panels and keeps only the workout screen: big artwork, target kg/mode, large rep/rest counters, and phase-relevant buttons.
  - **Sticky top HUD** is visible everywhere (even outside Gym view): browser↔bridge link health (`● Live` / `⚠ Stale`), cable `LOADED`/`IDLE` badge, target kg, Gym view toggle, and a one-tap amber **■ Unload** button (no confirmation, always reachable, never disabled while loaded).
  - The artwork (GIF, WebP, PNG or animated SVG) is shown large on a light background for legibility and is never reloaded/reset on SSE updates; during rest it already shows the **next** exercise (labeled **Up next:**) so you can set up early.
  - Beeps and 3-2-1 rest countdown cues play through **this browser device's speaker** (WebAudio — unmute your phone/tablet and tap once after reloading a page; machine buzzer volume is separate). Screen Wake Lock keeps the phone screen on while a workout runs, and vibration cues fire on phones that support it.
  - If the browser loses contact with the bridge for >5 s (Wi-Fi drop, app restart), HUD switches to **`⚠ Stale`** with a red warning banner even if BLE still says Connected — so you never trust frozen numbers.
- **Plan editor (exercise cards)**: click **New plan** or **Edit selected** to open cards — one card per exercise (cards never merge or split on save, so identical adjacent exercises stay separate). Each card has:
  - Exercise name, **Resistance mode**, **Count reps from** (`rep_source`: `max`/`min`/`left`/`right`), **Mirror** toggle, and reorder/duplicate/remove buttons.
  - Artwork dropdown grouped into **Your uploaded images & animations** and **Bundled sample images** (with live thumbnail preview), **Upload** button, or **URL…** for external `https://` links.
  - Nested set rows (`kg/cable`, `Reps`, `Rest s`) with per-set duplicate/remove, `+ Add set`, and **Set all = #1** to copy set 1's values to every set.
  - **+ Mirrored twin** on a card (or toolbar **+ Add L/R pair**) generates the opposite-side exercise automatically — swaps `L (lewa)` ↔ `P (prawa)` (or `L`/`R`) naming, flips `rep_source` `left`↔`right`, and flips `image_mirror` — making unilateral L/R plans quick to build.
  - Sticky **Save plan / Cancel** bar stays at the bottom of the screen while you scroll.
- Press **Start workout**:
  1. Bridge sets the first set's weight/mode while machine is **unloaded** (only if **Auto-set target weight** is on).
  2. Press the **handle button** to start the set (or click **Load now** if enabled, or **Begin set now** to count reps without a load command).
  3. Engine counts live reps (delta of machine's rep counters from set start, honoring the exercise's `rep_source` and showing L/R machine counters below), shows target progress and peak force, and beeps when target reps are reached.
  4. Release the handle for **~1.3 s continuously** (or click **■ Finish set & Unload**) — set is logged and the **rest timer** starts while the bridge **automatically applies the next set's weight**. Brief slack between reps does not end a set, and an accidental touch with **0 reps in <5 s** simply returns to ready without consuming a set. **Finish set & Unload** also works while paused.
  5. Starting to pull (**handle load**) during rest **starts the next set immediately**, and every rep since the previous set ended counts toward it (no reps pulled during rest are lost). You can also click **Skip rest** or **Skip set**; **Stop workout** asks for confirmation and saves partial sets.
- **Tip on `rep_source` (`Count reps from`):** machine `left`/`right` counters count **per cable/motor**, not body side — for cross-cable movements (woodchopper) or two-cable/belt squats, `left`/`right` can hide reps counted by the other motor. Prefer **`max` (Max of L/R)** unless you have verified which motor counter your cable setup drives.
  6. On completion, a **Session summary** shows duration, sets met target, total reps, volume (kg×reps) and per-exercise results.
- **Auto-unload on target reps** is an opt-in checkbox at workout start (off by default). Engine **never** auto-loads resistance.
- **Manual Resistance & Mode**: weight/mode controls are disabled while LOADED with an inline `Unload first…` hint, and while guided auto-weight is running. Use `−1 / −0.5 / +0.5 / +1` buttons or slider/field (synced to the machine while you aren't editing).
- Plans are saved in `/data/workout_plans.json` and last 200 sessions in `/data/workout_history.json` — persisted by Supervisor across app updates.

### Exercise images & animated GIFs (App v0.3.0+)
- Each exercise can have an optional `image` reference: an uploaded filename, a bundled filename (5 WCS animated GIFs + PNG stills are bundled), an `https://` / `http://` URL, or a base64 PNG/JPEG/GIF/WebP data URI.
- Each exercise also accepts optional `"image_mirror": true` (or tick **Mirror** in the exercise card): flips the artwork left↔right with CSS `scaleX(-1)` without restarting animations (great for left vs right sides, e.g. set `image_mirror: true` on P/right entries so they face opposite to L/left). Text captions and labels outside the image never flip.
- **In the UI**: click **Edit selected** (or **New plan**) on a saved plan → in each exercise card pick an existing image/animation from the **Artwork / animation** dropdown (uploaded files are labeled with the exercise name that already uses them) or click **Upload** to add a PNG, JPG, GIF, or WebP (up to 4 MB) or SVG (up to 2 MB) → **Save plan** (sticky bar at bottom). **Count reps from** (`rep_source`) is directly editable per card.
- **In the workout player**: a large reference card shows the current exercise's image/GIF (during rest it already shows the **next** exercise so you can set up early). GIFs keep looping smoothly — SSE updates don't reset playback. Plan preview rows show small thumbnails.
- **Via HTTP API**:
  - `POST /api/images/upload` — send raw image bytes with `Content-Type: image/gif` (or `image/png`, `image/jpeg`, `image/webp`) or JSON `{"data_base64": "..."}`. Returns `{"ok": true, "name": "<hash>.gif", "mime": "image/gif", "url": "api/images/<hash>.gif"}`. Bytes are magic-byte verified and stored **unmodified** in `/data/images/` so GIF animation frames and loop metadata are preserved.

### Animated SVG images (App v0.3.1+)
- Animated vector SVGs (**SMIL** `<animate>` / `<animateTransform>` / `<animateMotion>` or inline `<style>` CSS `@keyframes`, infinite loop via `repeatCount="indefinite"` or `infinite`) work natively inside the workout player's `<img>` tag — resolution-independent and tiny.
- Upload an `.svg` from **Edit selected → Artwork / animation → Upload**, or send `POST /api/images/upload` with `Content-Type: image/svg+xml` (raw SVG XML body). Max size **2 MB**.
- **Allowed SVG elements** (keep your artwork within these so nothing gets stripped): `svg, g, defs, style, title, desc, path, rect, circle, ellipse, line, polyline, polygon, animate, animateTransform, animateMotion, animateColor, linearGradient, radialGradient, stop, clipPath`.
  - Do **not** use `<a>`, `<script>`, `<image>`, `<use>`, `<foreignObject>`, `<set>`, `<mpath>`, `href`/`xlink:href` attributes, `on*` event attributes, or inline `style="..."` attributes — they are stripped by the sanitizer.
  - `<animate>` `attributeName` is restricted to geometry/paint attributes (never `href`); `<animateTransform>` always animates `transform`. `<style>` must not use `url()`, `@import`, or `expression()`.
- Served with `Content-Type: image/svg+xml`, `X-Content-Type-Options: nosniff`, and `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'`, so scripts/network loads cannot run even if someone opens the SVG URL directly. Verified in Chrome inside `<img>` under that exact CSP.
  - `GET /api/images/<name>` — serves user-uploaded images from `/data/images/` first, then bundled `static/exercise_images/`, with `X-Content-Type-Options: nosniff`. Safe basenames only (no path traversal, no SVG).
  - Save plans via `POST /api/workouts/save` with `"image": "<name-or-URL>"` on any exercise object. Note: workout images appear in the bridge web UI / Ingress sidebar panel; Home Assistant sensor entities don't render images.

## Import / Export workout plans (App v0.3.4+ — ZIP archives with images)
In **Workouts** on the bridge web page (or **Innodigym** sidebar Ingress panel):
- **Export selected (.zip)** — downloads a `.zip` archive for the selected plan (works on starter plans too) **including all its image/animation files**. **Export all (.zip)** — downloads one `.zip` with all your saved custom plans **plus all images/animations they reference** (each image packed once). This is the recommended way to back up workouts or move/share them to another bridge — animations (SVG, GIF, WebP) come along inside the archive!
- **Export JSON** — downloads plain `.json` with plan definitions **only** (no image files), useful for quick sharing or git-friendly text diffs when plans use external URLs or bundled images.
- **Import ZIP / JSON…** — pick **either a `.zip` archive or a `.json` file** (auto-detected):
  - From a **`.zip`**: plans are imported and the `images/...` files inside the archive are restored into `/data/images/`, with plan image references wired to them automatically. If an image with the exact same bytes is already present, it is reused (no duplicates); if a *different* image happens to have the same filename, the imported copy gets a fresh filename and the imported plan is updated to point to it — your existing files and plans are never clobbered by an image name collision.
  - Duplicate **plan IDs** follow the **If an imported plan ID already exists** selector inside **Import / Export plans**: **Rename duplicates** (default — fresh IDs, never overwrites your plans), **Skip duplicates**, or **Overwrite same ID**.
- All Import / Export controls live inside the collapsible **Import / Export plans (backup & share)** section below **Delete** to keep the daily workout screen uncluttered.
  - External image URLs (`https://...`) are kept as URL references (not downloaded into the archive).
- **Validation & security**: zip-slip paths (`../`) are ignored, archive sizes/entry counts are bounded, raster files are checked by magic bytes and stored byte-for-byte (GIF/WebP loops unchanged), archived SVGs are sanitized with the strict SVG allowlist, and **everything** (all plans and all images) is validated before anything is written to disk — an invalid file in the archive imports nothing.
- **HTTP API** (for scripts/HA automations):
  - `GET http://<HA-IP>:8088/api/workouts/export.zip` (`?id=<plan_id>` for one plan, `?presets=1` to include starter plans) → `application/zip` archive (`workouts.json` + `images/...`).
  - `GET http://<HA-IP>:8088/api/workouts/export` (`?format=zip` also returns the archive) → plain JSON `{"format": "innodigym-workouts", "version": 1, "plans": [...]}` when called without `format=zip`.
  - `POST http://<HA-IP>:8088/api/workouts/import` (`?on_conflict=rename|skip|overwrite`) with raw `.zip` bytes (`Content-Type: application/zip`) or raw JSON → response includes `imported`, `renamed`, `overwritten`, `skipped`, `images_imported`, `images_reused`, `missing_images`, and `plan_ids`.

## Networking & Ingress
- **Sidebar Ingress (`Innodigym` panel)** is enabled and routes through Home Assistant — works over `https://` (no mixed-content warning) and uses relative API paths.
- Direct host port mapping: container `8099` → host `8088` by default (change or disable in the app's **Network** settings if needed). If you change the host port, update the HA integration's Bridge URL accordingly (Ingress keeps working without any host port).

## Security notes
- `innodigym-web` has **no built-in login**. Port `8088` on your LAN allows anyone on your Wi-Fi to read state and change weight/unload (and Load if `allow_load` is on). Restrict it to trusted LAN only, or keep the host port restricted by firewall to HA itself.
- Keep `allow_load: false` unless you actively want remote Load.
