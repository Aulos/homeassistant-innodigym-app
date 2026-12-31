# Changelog

## 0.2.0
- Guided **Workouts**: starter plans + custom plan builder/editor, per-set weights/dropsets, automatic target weight setting between sets while unloaded, handle-button load/release detection, rep tracking from machine counter deltas, rest timers with skip, optional opt-in auto-unload on target reps, per-session set logging with peak force, and session history.
- Plans and workout history persist in Supervisor `/data` (`workout_plans.json`, `workout_history.json`) — survive app updates and container rebuilds.
- ESPHome proxy connect timeouts return fast clean errors; duplicate concurrent connect attempts rejected immediately; Home Assistant Ingress sidebar UI support.

## 0.1.0
- Initial release of the Innodigym Bridge App (HAOS / Supervised).
- Supports ESPHome Bluetooth proxy (via `bleak-esphome` + `aioesphomeapi` over TCP 6053 with optional Noise PSK) OR local BlueZ Bluetooth via host D-Bus.
- Embedded web UI via Home Assistant Ingress (relative API URLs, Ingress-safe CSRF checks, SSE fallback polling) plus direct HTTP port 8088.
- Bundled `innodigym_ble` protocol/client/bridge; `allow_load` off by default; clean shutdown unloads and disconnects.
