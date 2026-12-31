# Changelog

## 0.1.0
- Initial release of the Innodigym Bridge App (HAOS / Supervised).
- Supports ESPHome Bluetooth proxy (via `bleak-esphome` + `aioesphomeapi` over TCP 6053 with optional Noise PSK) OR local BlueZ Bluetooth via host D-Bus.
- Embedded web UI via Home Assistant Ingress (relative API URLs, Ingress-safe CSRF checks, SSE fallback polling) plus direct HTTP port 8088.
- Bundled `innodigym_ble` protocol/client/bridge; `allow_load` off by default; clean shutdown unloads and disconnects.
