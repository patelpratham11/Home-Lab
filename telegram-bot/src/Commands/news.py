
import logging

from telegram import Update
from telegram.ext import ContextTypes

from ..api_handler import get_news_data
from ..Integrations.news import format_news

logger = logging.getLogger(__name__)


async def news_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    message = await update.effective_message.reply_text(
        "Fetching the latest headlines…"
    )

    try:
        data = await get_news_data()
        report = format_news(data["headlines"])

        await message.edit_text(
            report,
            disable_web_page_preview=True,
        )

    except Exception:
        logger.exception("News request failed")
        await message.edit_text(
            "I couldn't retrieve the news right now."
        )
