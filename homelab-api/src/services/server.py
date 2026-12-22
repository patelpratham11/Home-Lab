
import os
import time
import asyncio
from datetime import timedelta

import psutil

import re
import shutil
import subprocess


# -----------------------------
# Configurable watchdog settings
# -----------------------------

CPU_THRESHOLD = float(os.getenv("SERVER_CPU_THRESHOLD", "90"))
RAM_THRESHOLD = float(os.getenv("SERVER_RAM_THRESHOLD", "90"))
DISK_THRESHOLD = float(os.getenv("SERVER_DISK_THRESHOLD", "90"))
TEMP_THRESHOLD = float(os.getenv("SERVER_TEMP_THRESHOLD", "85"))

# -----------------------------
# System statistics
# -----------------------------

def get_cpu_temperature():
    try:
        sensors = psutil.sensors_temperatures()

        preferred = [
            entry.current
            for name, entries in sensors.items()
            if any(term in name.lower() for term in ("coretemp", "cpu", "k10temp"))
            for entry in entries
            if entry.current is not None and entry.current > 0
        ]

        if preferred:
            return max(preferred)

        fallback = [
            entry.current
            for entries in sensors.values()
            for entry in entries
            if entry.current is not None and entry.current > 0
        ]

        return max(fallback) if fallback else None

    except (AttributeError, OSError):
        return None

def get_wifi_info():
    """Collect Wi-Fi connection information."""

    result = {
        "connected": False,
        "interface": None,
        "ssid": None,
        "ip": None,
        "signal": None,
        "bitrate": None,
    }

    try:
        wireless_interfaces = [
            name
            for name in psutil.net_if_stats()
            if os.path.isdir(f"/sys/class/net/{name}/wireless")
        ]

        if not wireless_interfaces:
            return result

        for interface in wireless_interfaces:
            stats = psutil.net_if_stats()[interface]

            if not stats.isup:
                continue

            result["interface"] = interface

            addresses = psutil.net_if_addrs().get(interface, [])

            for address in addresses:
                if address.family == 2:
                    result["ip"] = address.address
                    break

            if shutil.which("iwgetid"):
                ssid = subprocess.run(
                    ["iwgetid", interface, "-r"],
                    capture_output=True,
                    text=True,
                    timeout=3,
                )
                if ssid.returncode == 0 and ssid.stdout.strip():
                    result["ssid"] = ssid.stdout.strip()

            if shutil.which("iw"):
                link = subprocess.run(
                    ["iw", "dev", interface, "link"],
                    capture_output=True,
                    text=True,
                    timeout=3,
                )

                output = link.stdout

                signal = re.search(r"signal:\s*(-?\d+)\s*dBm", output)
                bitrate = re.search(r"tx bitrate:\s*([\d.]+\s*\S+)", output)

                if signal:
                    result["signal"] = int(signal.group(1))

                if bitrate:
                    result["bitrate"] = bitrate.group(1)

                if "Connected to" in output:
                    result["connected"] = True

            if result["ssid"]:
                result["connected"] = True

            if result["connected"]:
                break

    except (OSError, subprocess.TimeoutExpired):
        pass

    return result

async def get_server_stats():
    """Collect current server statistics."""

    cpu = await asyncio.to_thread(psutil.cpu_percent, 1)
    wifi = await asyncio.to_thread(get_wifi_info)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime_seconds = time.time() - psutil.boot_time()

    temperature = get_cpu_temperature()

    return {
        "cpu": cpu,
        "ram": memory.percent,
        "ram_used": memory.used / (1024 ** 3),
        "ram_total": memory.total / (1024 ** 3),
        "disk": disk.percent,
        "disk_used": disk.used / (1024 ** 3),
        "disk_total": disk.total / (1024 ** 3),
        "disk_free": disk.free / (1024 ** 3),
        "temperature": temperature,
        "wifi": wifi,
        "uptime": str(timedelta(seconds=int(uptime_seconds))),
    }