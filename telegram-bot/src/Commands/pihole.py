
import logging
from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from ..api_handler import get_pihole_data

logger = logging.getLogger(__name__)


async def pihole_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Telegram /pihole command."""

    message = update.effective_message

    try:
        data = await get_pihole_data()

        blocked = data["blocked"]
        total = data["total"]
        percentage = data["percent_blocked"]
        blocking_enabled = data["blocking_enabled"]

        errors = data.get("errors", [])
        log_note = data.get("log_note")

        status = "🟢 Enabled" if blocking_enabled else "🔴 Disabled"

        report = [
            "🛡️ PI-HOLE STATUS",
            "",
            f"Status: {status}",
            "",
            "📊 TODAY'S STATISTICS",
            f"• Ads/domains blocked: {blocked:,}",
            f"• Queries today: {total:,}",
            f"• Blocked percentage: {percentage:.1f}%",
            "",
            "⚠️ WARNINGS & ERRORS",
        ]

        if errors:
            report.append(f"Found {len(errors)} new log entries:")

            for error in errors:
                report.append(f"• {error[:250]}")

        elif log_note:
            report.append(f"ℹ️ {log_note}")

        else:
            report.append(
                "✅ No new warnings or errors since your last check."
            )

        checked_at = datetime.fromisoformat(data["last_checked"])

        report.extend([
            "",
            f"Last checked: {checked_at:%I:%M %p}",
        ])

        await message.reply_text("\n".join(report))

    except Exception:
        logger.exception("Pi-hole request failed")

        await message.reply_text(
            "❌ Could not retrieve Pi-hole information from Home Lab API."
        )
