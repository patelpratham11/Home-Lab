
from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from ..config import settings
from ..Briefings.scheduler import (
    load_briefing_settings,
    update_briefing_settings,
)


def authorized(update: Update) -> bool:
    user = update.effective_user
    return (
        user is not None
        and user.id == settings.allowed_telegram_user_id
    )


def format_settings(config):
    def status(period):
        item = config[period]
        enabled = item["enabled"]
        state = "🟢 Enabled" if enabled else "🔴 Disabled"

        return (
            f"{item['time']} — {state}"
        )

    return (
        "⚙️ BRIEFING SETTINGS\n\n"
        "Timezone: America/New_York\n\n"
        f"☀️ Morning: {status('morning')}\n"
        f"🌙 Evening: {status('evening')}\n\n"
        "COMMANDS\n"
        "/setmorning HH:MM\n"
        "/setevening HH:MM\n"
        "/morningon\n"
        "/morningoff\n"
        "/eveningon\n"
        "/eveningoff"
    )


async def briefing_settings_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    if not authorized(update):
        return

    config = load_briefing_settings()

    await update.effective_message.reply_text(
        format_settings(config)
    )


async def change_time(update, context, period):
    if not authorized(update):
        return

    if len(context.args) != 1:
        await update.effective_message.reply_text(
            f"Usage: /set{period} HH:MM\n"
            "Example: /setmorning 07:30"
        )
        return

    try:
        parsed = datetime.strptime(
            context.args[0],
            "%H:%M",
        )
        new_time = parsed.strftime("%H:%M")

    except ValueError:
        await update.effective_message.reply_text(
            "Invalid time. Use 24-hour HH:MM format.\n"
            "Example: /setmorning 07:30"
        )
        return

    config = update_briefing_settings(
        context.application,
        period,
        enabled=True,
        new_time=new_time,
    )

    await update.effective_message.reply_text(
        f"✅ {period.capitalize()} briefing updated.\n\n"
        f"New time: {config[period]['time']}\n"
        "Timezone: America/New_York\n"
        "Status: Enabled"
    )


async def set_morning_command(update, context):
    await change_time(update, context, "morning")


async def set_evening_command(update, context):
    await change_time(update, context, "evening")


async def change_enabled(update, context, period, enabled):
    if not authorized(update):
        return

    config = update_briefing_settings(
        context.application,
        period,
        enabled=enabled,
    )

    state = "enabled" if enabled else "disabled"

    await update.effective_message.reply_text(
        f"✅ {period.capitalize()} briefing {state}.\n\n"
        f"Time: {config[period]['time']}\n"
        "Timezone: America/New_York"
    )


async def morning_on_command(update, context):
    await change_enabled(update, context, "morning", True)


async def morning_off_command(update, context):
    await change_enabled(update, context, "morning", False)


async def evening_on_command(update, context):
    await change_enabled(update, context, "evening", True)


async def evening_off_command(update, context):
    await change_enabled(update, context, "evening", False)
