
from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime

from ..api_handler import get_quote


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WATCHLIST_PATH = PROJECT_ROOT / "data" / "watchlist.json"


def load_watchlist() -> list[str]:
    try:
        data = json.loads(WATCHLIST_PATH.read_text(encoding="utf-8"))
        return [
            str(symbol).upper().strip()
            for symbol in data
            if str(symbol).strip()
        ]
    except (OSError, json.JSONDecodeError):
        return ["SNOW", "NVDA", "FTEC", "VOO"]


def format_quote(quote: dict) -> str:
    change = quote["change"]
    percent = quote["percent"]

    sign = "+" if change >= 0 else ""

    timestamp = quote.get("timestamp")

    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp)

    time_text = (
        timestamp.strftime("%b %d, %I:%M %p %Z")
        if timestamp
        else "time unavailable"
    )

    return (
        f"{quote['symbol']}: {quote['currency']} "
        f"{quote['price']:,.2f}\n"
        f"  Change: {sign}{change:,.2f} "
        f"({sign}{percent:.2f}%)\n"
        f"  Quote timestamp: {time_text}"
    )


async def get_watchlist_report() -> str:
    symbols = load_watchlist()

    lines = [
        "📈 WATCHLIST",
        "Prices are the latest values returned by Yahoo Finance; "
        "quotes may be delayed.",
    ]

    for symbol in symbols:
        try:
            quote = await get_quote(symbol)
            lines.append("\n" + format_quote(quote))

        except Exception:
            lines.append(f"\n{symbol}: quote unavailable.")

    return "\n".join(lines)


async def get_single_stock_report(symbol: str) -> str:
    symbol = symbol.upper()

    try:
        quote = await get_quote(symbol)
        return "📊 STOCK QUOTE\n" + format_quote(quote)

    except Exception:
        return f"I couldn't retrieve {symbol} right now."
