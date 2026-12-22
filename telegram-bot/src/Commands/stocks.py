import logging

from telegram import Update
from telegram.ext import ContextTypes

from ..Integrations.stocks import (
    get_watchlist_report,
    get_single_stock_report,
)

logger = logging.getLogger(__name__)


async def stocks_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    message = await update.effective_message.reply_text(
        "Checking your watchlist…"
    )

    try:
        report = await get_watchlist_report()

        await message.edit_text(
            report,
            disable_web_page_preview=True,
        )

    except Exception:
        logger.exception("Watchlist request failed")
        await message.edit_text(
            "I couldn't retrieve stock quotes right now."
        )


async def stock_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    if not context.args:
        await update.effective_message.reply_text(
            "Usage: /stock TICKER\nExample: /stock NVDA"
        )
        return

    symbol = context.args[0].upper()

    message = await update.effective_message.reply_text(
        f"Looking up {symbol}…"
    )

    try:
        report = await get_single_stock_report(symbol)

        await message.edit_text(
            report,
            disable_web_page_preview=True,
        )

    except Exception:
        logger.exception("Single-stock request failed")
        await message.edit_text(
            "I couldn't retrieve that quote right now."
        )