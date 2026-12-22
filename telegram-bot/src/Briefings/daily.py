
import asyncio
import logging
from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from ..Commands.weather import get_weather_report
from ..Commands.server import get_server_data, format_server_report
from ..Commands.pihole import get_pihole_data
from ..config import settings
from ..Integrations.news import format_news
from ..Integrations.stocks import get_watchlist_report
from ..api_handler import get_news_data

logger = logging.getLogger(__name__)

DIVIDER = "━━━━━━━━━━━━━━━━━━"


def _safe_sync(label, function, *args):
    try:
        return function(*args)
    except Exception:
        logger.exception("Briefing section failed: %s", label)
        return f"{label}\nTemporarily unavailable."


async def _safe_server_section():
    try:
        stats = await get_server_data()
        return format_server_report(stats)
    except Exception:
        logger.exception("Server briefing section failed")
        return "🖥️ SERVER HEALTH\nTemporarily unavailable."


async def _safe_pihole_section():
    try:
        data = await get_pihole_data()

        blocked = data.get("blocked", 0)
        total = data.get("total", 0)
        percentage = data.get("percent_blocked", 0)
        enabled = data.get("blocking_enabled", False)

        status = "🟢 Enabled" if enabled else "🔴 Disabled"

        return "\n".join([
            "🛡️ PI-HOLE STATUS",
            f"Status: {status}",
            "",
            "📊 TODAY'S STATISTICS",
            f"• Queries: {total:,}",
            f"• Blocked: {blocked:,}",
            f"• Blocked percentage: {percentage:.1f}%",
        ])

    except Exception:
        logger.exception("Pi-hole briefing section failed")
        return "🛡️ PI-HOLE\nTemporarily unavailable."
    
async def _safe_weather_section():
    try:
        return await get_weather_report()
    except Exception:
        logger.exception("Weather briefing section failed")
        return "🌤 WEATHER\nTemporarily unavailable."

async def _build_brief(include_weather: bool, headline_count: int):
    async def safe_watchlist_section():
        try:
            return await get_watchlist_report()
        except Exception:
            logger.exception("Watchlist briefing section failed")
            return "📈 WATCHLIST\nTemporarily unavailable."

    async def safe_news_section():
        try:
            data = await get_news_data()
            return format_news(data.get("headlines", [])[:headline_count])
        except Exception:
            logger.exception("News briefing section failed")
            return "📰 TOP HEADLINES\nTemporarily unavailable."

    tasks = [
        safe_watchlist_section(),
        safe_news_section(),
        _safe_server_section(),
        _safe_pihole_section(),
    ]

    if include_weather:
        tasks.append(_safe_weather_section())

    results = await asyncio.gather(*tasks)

    markets, news, server, pihole = results[:4]

    sections = []

    if include_weather:
        sections.append(results[4])

    sections.extend([markets, news, server, pihole])

    heading = (
        "☀️ HOMELAB MORNING BRIEF"
        if include_weather
        else "🌙 HOMELAB EVENING BRIEF"
    )

    timestamp = datetime.now().astimezone().strftime(
        "%A, %B %d · %I:%M %p %Z"
    )

    return (
        f"{heading}\n"
        f"{timestamp}\n\n"
        + f"\n\n{DIVIDER}\n\n".join(sections)
        + f"\n\n{DIVIDER}\n"
        "HOMELAB ASSISTANT"
    )


async def build_morning_brief():
    return await _build_brief(
        include_weather=True,
        headline_count=1,
    )


async def build_evening_brief():
    return await _build_brief(
        include_weather=False,
        headline_count=2,
    )


async def brief_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    user = update.effective_user

    if user is None or user.id != settings.allowed_telegram_user_id:
        return

    message = await update.effective_message.reply_text(
        "Building your homelab brief…"
    )

    try:
        report = await build_morning_brief()
        await message.edit_text(
            report,
            disable_web_page_preview=True,
        )
    except Exception:
        logger.exception("Manual briefing failed")
        await message.edit_text(
            "❌ Could not generate your briefing. Please try again."
        )


async def send_morning_brief(
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    report = await build_morning_brief()

    await context.bot.send_message(
        chat_id=context.job.chat_id,
        text=report,
        disable_web_page_preview=True,
    )


async def send_evening_brief(
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    report = await build_evening_brief()

    await context.bot.send_message(
        chat_id=context.job.chat_id,
        text=report,
        disable_web_page_preview=True,
    )
