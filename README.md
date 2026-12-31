# Innodigym Home Assistant App repository

Custom Home Assistant **Apps** repository (Apps were renamed from Add-ons in Home Assistant 2026) for running the **Innodigym BLE bridge** inside Home Assistant on HAOS / Supervised.

## App included
- **`innodigym_bridge`** — runs `innodigym-web` inside a Supervisor-managed Docker container with:
  - **Two Bluetooth modes (pick one in the Configuration tab):**
    1. **ESPHome Bluetooth proxy** — set `esphome_proxy` to your ESP32 Bluetooth proxy's IP/hostname (TCP 6053), plus `esphome_noise_psk` (`api.encryption.key`) if encryption is enabled. **No Bluetooth adapter required on your Home Assistant machine.** Uses HA's `bleak-esphome` + `aioesphomeapi` stack.
    2. **Local Bluetooth adapter** — leave `esphome_proxy` blank to use the Bluetooth adapter attached to the Home Assistant host via BlueZ (`host_dbus: true` included).
  - Live telemetry + controls web UI, embedded directly into Home Assistant's sidebar (**Innodigym** panel via Ingress, works over HTTPS without mixed-content issues) and reachable directly on port `8088` by default.
  - Auto-start on HA boot (`boot: auto`), auto-restart on crash (S6 overlay), built-in watchdog, S6-supervised clean shutdown (sends Unload `05 02` and disconnects before exit).
  - Local Docker build by Supervisor from bundled source — works on `amd64` and `aarch64` without needing a prebuilt image registry.

## Install in Home Assistant

1. In Home Assistant go to **Settings → Apps** (formerly *Add-ons*) → **App Store** (top right / ⋮ menu) → **Repositories**.
2. Add repository URL:
   ```
   https://github.com/Aulos/homeassistant-innodigym-app
   ```
   Click **Add** → **Close**.
3. Find **Innodigym Bridge** in the store and click **Install**.
   - First install builds the Docker image locally on your HA machine — can take **2–5 minutes**.
4. Open the **Configuration** tab:
   - **Using an ESPHome Bluetooth proxy:** set `esphome_proxy` to your ESP32's IP (e.g. `192.168.2.50`), set `esphome_noise_psk` to `api.encryption.key` from your ESPHome YAML (if encryption enabled), and set `address` to your P1's BLE MAC (or leave blank).
   - **Using Bluetooth on the HA host:** leave `esphome_proxy` blank; make sure HAOS Bluetooth works on that host (or a USB Bluetooth dongle is plugged in) and is close enough to the gym.
   - Optionally toggle `allow_load` on if you want remote Load (`05 04`) enabled.
   - Click **Save**, then go to the **Info** tab and click **Start** (leave **Start on boot** enabled).
5. Open the **Innodigym** panel in the Home Assistant sidebar (or open `http://<HA-IP>:8088`) to watch live telemetry and control the gym.

See `innodigym_bridge/DOCS.md` for pairing with the Home Assistant Innodigym integration (`custom_components/innodigym`), LLM Tool Provider, MCP, and important single-BLE-owner notes.

## Pair with the Home Assistant integration (`custom_components/innodigym`)

The companion integration lives at **https://github.com/Aulos/homeassistant-innodigym** (HACS / Marketplace compatible).

- **If you already use the bridge on PC `192.168.2.18:8080`:** Home Assistant, Assist's Tool Provider, and the web UI already point at it — you do **not** need to change anything unless you want the bridge moved into the HA App.
- **If you move BLE into this App** (e.g. via ESPHome proxy, or Bluetooth on the HA host):
  1. Stop/disable the old bridge on `192.168.2.18:8080` first — **the P1 serves one BLE central cleanly**.
  2. In Home Assistant go to **Settings → Devices & Services → Innodigym → ⋮ menu → Reconfigure** and set Bridge URL to `http://<HA-host-IP>:8088` (e.g. `http://192.168.2.2:8088`).
  3. Entities, Automations, and the native **Innodigym** Tool Provider chip continue working — no re-adding required.
