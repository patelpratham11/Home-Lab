
import os
import time

from telegram import Update
from telegram.ext import ContextTypes

from ..api_handler import get_server_data


# -----------------------------
# Configurable watchdog settings
# -----------------------------

CPU_THRESHOLD = float(os.getenv("SERVER_CPU_THRESHOLD", "90"))
RAM_THRESHOLD = float(os.getenv("SERVER_RAM_THRESHOLD", "90"))
DISK_THRESHOLD = float(os.getenv("SERVER_DISK_THRESHOLD", "90"))
TEMP_THRESHOLD = float(os.getenv("SERVER_TEMP_THRESHOLD", "85"))

WATCHDOG_CHAT_ID = os.getenv("WATCHDOG_CHAT_ID")
ALERT_COOLDOWN = 1800
CONSECUTIVE_CHECKS = 2

watchdog_state = {}


# -----------------------------
# Formatting
# -----------------------------

def get_status(value, threshold):
    if value >= threshold:
        return "🔴 CRITICAL"
    if value >= threshold * 0.85:
        return "🟡 Warning"
    return "🟢 Normal"


def make_progress_bar(value):
    filled = min(10, max(0, int(value / 10)))
    return "█" * filled + "░" * (10 - filled)


def format_server_report(stats):
    cpu_status = get_status(stats["cpu"], CPU_THRESHOLD)
    ram_status = get_status(stats["ram"], RAM_THRESHOLD)
    disk_status = get_status(stats["disk"], DISK_THRESHOLD)

    report = [
        "🖥️ HP HOMELAB SERVER",
        "",
        f"CPU: {stats['cpu']:.1f}% {cpu_status}",
        make_progress_bar(stats["cpu"]),
        "",
        f"RAM: {stats['ram']:.1f}% {ram_status}",
        make_progress_bar(stats["ram"]),
        f"Used: {stats['ram_used']:.2f} / {stats['ram_total']:.2f} GB",
        "",
        f"Disk: {stats['disk']:.1f}% {disk_status}",
        make_progress_bar(stats["disk"]),
        f"Used: {stats['disk_used']:.2f} / {stats['disk_total']:.2f} GB",
        f"Free: {stats['disk_free']:.2f} GB",
        "",
    ]

    if stats["temperature"] is not None:
        temp_status = get_status(stats["temperature"], TEMP_THRESHOLD)
        report.extend([
            f"CPU Temperature: {stats['temperature']:.1f}°C {temp_status}",
            "",
        ])
    else:
        report.extend(["CPU Temperature: Unavailable", ""])

    report.extend([f"Uptime: {stats['uptime']}"])

    wifi = stats["wifi"]

    report.extend(["", "📶 WI-FI CONNECTION"])

    if wifi["connected"]:
        report.extend([
            "Status: 🟢 Connected",
            f"Network: {wifi['ssid'] or 'Unavailable'}",
            f"Interface: {wifi['interface']}",
            f"Local IP: {wifi['ip'] or 'Unavailable'}",
        ])

        if wifi["signal"] is not None:
            report.append(f"Signal: {wifi['signal']} dBm")

        if wifi["bitrate"]:
            report.append(f"Connection speed: {wifi['bitrate']}")
    else:
        report.append("Status: 🔴 Not connected")

    return "\n".join(report)


# -----------------------------
# Telegram /server command
# -----------------------------

async def server_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    try:
        stats = await get_server_data()

        await update.effective_message.reply_text(
            format_server_report(stats)
        )

    except Exception:
        import logging
        logging.getLogger(__name__).exception(
            "Server statistics request failed"
        )

        await update.effective_message.reply_text(
            "❌ Could not retrieve server statistics."
        )


# -----------------------------
# Background watchdog
# -----------------------------

def get_threshold_issues(stats):
    issues = {}

    if stats["cpu"] >= CPU_THRESHOLD:
        issues["CPU"] = (
            f"CPU usage is {stats['cpu']:.1f}% "
            f"(threshold: {CPU_THRESHOLD:.1f}%)"
        )

    if stats["ram"] >= RAM_THRESHOLD:
        issues["RAM"] = (
            f"RAM usage is {stats['ram']:.1f}% "
            f"(threshold: {RAM_THRESHOLD:.1f}%)"
        )

    if stats["disk"] >= DISK_THRESHOLD:
        issues["Disk"] = (
            f"Disk usage is {stats['disk']:.1f}% "
            f"(threshold: {DISK_THRESHOLD:.1f}%)"
        )

    if (
        stats["temperature"] is not None
        and stats["temperature"] >= TEMP_THRESHOLD
    ):
        issues["Temperature"] = (
            f"CPU temperature is {stats['temperature']:.1f}°C "
            f"(threshold: {TEMP_THRESHOLD:.1f}°C)"
        )

    return issues


async def watchdog_check(context: ContextTypes.DEFAULT_TYPE):
    """Runs periodically through Telegram JobQueue."""

    if not WATCHDOG_CHAT_ID:
        return

    try:
        stats = await get_server_data()
        issues = get_threshold_issues(stats)
        now = time.time()

        for name in list(watchdog_state):
            if name not in issues:
                if watchdog_state[name]["active"]:
                    await context.bot.send_message(
                        chat_id=int(WATCHDOG_CHAT_ID),
                        text=f"✅ RECOVERED: {name} is back below its threshold.",
                    )

                del watchdog_state[name]

        for name, description in issues.items():
            state = watchdog_state.setdefault(
                name,
                {
                    "count": 0,
                    "active": False,
                    "last_alert": 0,
                },
            )

            state["count"] += 1

            if state["count"] < CONSECUTIVE_CHECKS:
                continue

            should_alert = (
                not state["active"]
                or now - state["last_alert"] >= ALERT_COOLDOWN
            )

            if should_alert:
                await context.bot.send_message(
                    chat_id=int(WATCHDOG_CHAT_ID),
                    text=(
                        f"🚨 SERVER ALERT: {name}\n\n"
                        f"{description}\n\n"
                        "Run /server for current statistics."
                    ),
                )

                state["active"] = True
                state["last_alert"] = now

    except Exception:
        import logging
        logging.getLogger(__name__).exception("Watchdog check failed")
