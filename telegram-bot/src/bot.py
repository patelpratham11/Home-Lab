
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from datetime import time
from zoneinfo import ZoneInfo

from .config import settings
from .Commands.weather import get_weather_report
from .Commands.pihole import pihole_command
from .Commands.server import server_command, watchdog_check
from .Commands.news import news_command
from .Commands.stocks import stocks_command, stock_command
from .Briefings.daily import (
    brief_command,
    send_morning_brief,
    send_evening_brief,
)
from .Commands.briefing_settings import (
    briefing_settings_command,
    set_morning_command,
    set_evening_command,
    morning_on_command,
    morning_off_command,
    evening_on_command,
    evening_off_command,
)

from .Briefings.scheduler import schedule_briefings

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


def is_authorized(update: Update) -> bool:
    user = update.effective_user
    return user is not None and user.id == settings.allowed_telegram_user_id


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update):
        return

    await update.message.reply_text(
        "Welcome to your Homelab Assistant!\n\n"
        "Your personal server companion. I can monitor your homelab, "
        "check Pi-hole activity, retrieve weather information, "
        "and control your Kindle Pomodoro timer.\n\n"
        "Available commands:\n"
        "/weather - Current weather and next-hour forecast\n"
        "/pihole - Pi-hole DNS and ad-blocking statistics\n"
        "/server - Server CPU, RAM, disk, temperature, and uptime\n"
        "/news - Latest US, world, technology, and business headlines\n"
        "/stocks - Latest available quotes for your watchlist\n"
        "/stock TICKER - Look up one stock or ETF\n"
        "/brief - Generate a complete briefing immediately\n"
        "/briefsettings — View your briefing schedule\n"
        "/setmorning HH:MM — Change morning delivery time\n"
        "/setevening HH:MM — Change evening delivery time\n"
        "/morningon or /morningoff — Toggle morning briefing\n"
        "/eveningon or /eveningoff — Toggle evening briefing\n\n"
        "/help - Show available commands"
    )


async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update):
        logger.warning("Ignored /weather from unauthorized Telegram user")
        return

    message = await update.message.reply_text("Getting the latest weather…")

    try:
        report = await get_weather_report()
        await message.edit_text(report)

    except Exception:
        logger.exception("Weather request failed")
        await message.edit_text(
            "I couldn't retrieve the weather right now. "
            "Please try again in a moment."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_authorized(update):
        return

    await update.message.reply_text(
        "HOMELAB ASSISTANT — COMMANDS\n\n"

        "🌤 WEATHER\n"
        "/weather\n"
        "Current conditions, wind speed, precipitation, feels-like "
        "temperature, and the next-hour forecast.\n\n"

        "🛡 PI-HOLE\n"
        "/pihole\n"
        "DNS query statistics, blocked domains, blocking percentage, "
        "and blocking status.\n\n"

        "🖥 SERVER\n"
        "/server\n"
        "Current CPU usage, RAM usage, disk space, CPU temperature, wifi, "
        "and system uptime.\n\n"

        "📰 NEWS\n"
        "/news\n"
        "Latest headlines across US, world, technology, and business news. "
        "Displays headlines and their sources without article links.\n\n"

        "📈 STOCKS\n"
        "/stocks\n"
        "Latest available prices and daily changes for your watchlist: "
        "SNOW, NVDA, FTEC, and VOO.\n"
        "/stock TICKER\n"
        "Look up an individual stock or ETF.\n\n"

        "☀️ MORNING BRIEF\n"
        "Automatically delivered every morning at a time you set. "
        "Includes weather, watchlist performance, and top headlines.\n\n"

        "🌙 EVENING BRIEF\n"
        "Automatically delivered every evening at a time you set. "
        "Includes market updates and the day's top headlines.\n\n"

        "⚡ ON-DEMAND BRIEF\n"
        "/brief\n"
        "Generate a complete briefing immediately, including weather, "
        "watchlist, headlines, server health, and Pi-hole statistics.\n\n"

        "🔔 AUTOMATIC MONITORING\n"
        "The server watchdog runs every five minutes and sends alerts "
        "when resource usage exceeds configured thresholds.\n\n"

        "Use /start to see the welcome message."
    )


def main() -> None:
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing from your .env file.")

    if settings.allowed_telegram_user_id <= 0:
        raise RuntimeError(
            "ALLOWED_TELEGRAM_USER_ID must be your numeric Telegram user ID."
        )

    app = Application.builder().token(settings.telegram_bot_token).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("weather", weather))
    app.add_handler(CommandHandler("pihole", pihole_command))
    app.add_handler(CommandHandler("server", server_command))
    app.add_handler(CommandHandler("news", news_command))
    app.add_handler(CommandHandler("stocks", stocks_command))
    app.add_handler(CommandHandler("stock", stock_command))
    app.add_handler(CommandHandler("brief", brief_command))
    app.add_handler(CommandHandler("briefsettings", briefing_settings_command))
    app.add_handler(CommandHandler("setmorning", set_morning_command))
    app.add_handler(CommandHandler("setevening", set_evening_command))
    app.add_handler(CommandHandler("morningon", morning_on_command))
    app.add_handler(CommandHandler("morningoff", morning_off_command))
    app.add_handler(CommandHandler("eveningon", evening_on_command))
    app.add_handler(CommandHandler("eveningoff", evening_off_command))

    # Automatic server watchdog — checks every five minutes
    app.job_queue.run_repeating(
        watchdog_check,
        interval=300,
        first=30,
        name="server-watchdog",
    )

    schedule_briefings(app)

    logger.info("Homelab Assistant starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
