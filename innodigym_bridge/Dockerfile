FROM ghcr.io/home-assistant/base-python:3.14-alpine3.24

ARG BUILD_ARCH
ARG BUILD_VERSION

# Exact HA 2026.12 tested bleak / bleak-esphome / habluetooth combination (musllinux wheels):
RUN pip install --no-cache-dir --root-user-action=ignore \
      "bleak==3.0.2" \
      "aiohttp>=3.9" \
      "bleak-esphome==4.0.0" \
      "habluetooth==7.2.1" \
      "aioesphomeapi==46.30.0"

# Bundled innodigym_ble bridge (protocol, client, aiohttp web UI + SSE, ESPHome proxy adapter):
COPY package_src/innodigym_ble /usr/local/lib/python3.14/site-packages/innodigym_ble

COPY rootfs /
RUN chmod a+x /usr/local/bin/innodigym_entry.py /etc/services.d/innodigym/run

LABEL \
  org.opencontainers.image.title="Home Assistant App: Innodigym Bridge" \
  org.opencontainers.image.description="BLE bridge for Innodigym P1 gyms via local Bluetooth or ESPHome Bluetooth Proxy" \
  org.opencontainers.image.source="https://github.com/Aulos/homeassistant-innodigym-app" \
  org.opencontainers.image.licenses="MIT"
