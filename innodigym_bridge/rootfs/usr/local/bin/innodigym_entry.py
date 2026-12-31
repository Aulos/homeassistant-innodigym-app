#!/usr/local/bin/python3
"""Supervisor options -> innodigym-web CLI argv. Reads /data/options.json directly (no Supervisor API needed)."""
import json
import os
import sys

OPTIONS_FILE = os.environ.get("INNODIGYM_OPTIONS_FILE", "/data/options.json")


def build_argv(opts: dict) -> list[str]:
    args = [
        "-m", "innodigym_ble.web",
        "--host", "0.0.0.0",
        "--port", "8099",
        "--data-dir", "/data",
        "--name-hint", str(opts.get("name_hint") or ""),
    ]
    address = str(opts.get("address") or "").strip()
    if address:
        args += ["--address", address]
    if opts.get("allow_load") is True:
        args.append("--allow-load")
    if opts.get("force_limits") is True:
        args.append("--force-limits")
    if opts.get("auto_connect", True) is False:
        args.append("--no-auto-connect")
    else:
        args.append("--auto-connect")
    try:
        iv_min = float(opts.get("reconnect_interval_min", 10))
    except (TypeError, ValueError):
        iv_min = 10.0
    if iv_min != iv_min:  # NaN guard
        iv_min = 10.0
    iv_min = max(0.0, min(1440.0, iv_min))
    args += ["--reconnect-interval", str(int(round(iv_min * 60.0)))]
    proxy = str(opts.get("esphome_proxy") or "").strip()
    if proxy:
        args += ["--esphome-proxy", proxy]
        psk = str(opts.get("esphome_noise_psk") or "").strip()
        if psk:
            args += ["--esphome-noise-psk", psk]
    return args


def main() -> None:
    with open(OPTIONS_FILE, encoding="utf-8") as f:
        opts = json.load(f)
    args = build_argv(opts)
    proxy = str(opts.get("esphome_proxy") or "").strip()
    mode = f"ESPHome proxy {proxy}" if proxy else "local BlueZ Bluetooth adapter"
    print(
        f"[innodigym-entry] Starting Innodigym bridge on port 8099 via {mode} "
        f"(address={opts.get('address') or 'auto'}, allow_load={opts.get('allow_load') is True})",
        file=sys.stderr,
        flush=True,
    )
    env = dict(os.environ)
    dbus_sock = "/run/dbus/system_bus_socket"
    if not proxy and os.path.exists(dbus_sock):
        env["DBUS_SYSTEM_BUS_ADDRESS"] = f"unix:path={dbus_sock}"
    os.execve(sys.executable, [sys.executable, "-u"] + args, env)


if __name__ == "__main__":
    main()
