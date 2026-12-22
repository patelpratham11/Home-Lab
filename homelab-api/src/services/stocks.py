from pathlib import Path
from datetime import datetime, timezone

import httpx

YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"


def get_quote(symbol: str) -> dict:
    symbol = symbol.upper().strip()
    validated_symbol = symbol[1:] if symbol.startswith("^") else symbol

    if not validated_symbol or not validated_symbol.replace(".", "").replace("-", "").isalnum():
        raise ValueError("Invalid ticker symbol.")

    response = httpx.get(
        YAHOO_CHART_URL.format(symbol=symbol),
        params={"range": "1mo", "interval": "1d"},
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0 HomelabAssistant/1.0"},
    )
    response.raise_for_status()

    payload = response.json()
    chart = payload.get("chart", {})
    if chart.get("error"):
        raise ValueError(chart["error"].get("description", "Quote unavailable."))

    results = chart.get("result") or []
    if not results:
        raise ValueError("No quote data returned.")

    meta = results[0].get("meta", {})
    # Get the latest three daily closing prices
    indicators = results[0].get("indicators", {})
    quote_data = indicators.get("quote", [{}])[0]
    closes = quote_data.get("close", [])

    history = [
        float(value)
        for value in closes
        if value is not None
    ][-5:]

    price = meta.get("regularMarketPrice")
    previous = meta.get("chartPreviousClose") or meta.get("previousClose")
    currency = meta.get("currency", "USD")
    market_time = meta.get("regularMarketTime")

    if price is None or previous is None:
        raise ValueError("The provider did not return a usable price.")

    change = float(price) - float(previous)
    percent = (change / float(previous) * 100) if previous else 0.0

    timestamp = (
        datetime.fromtimestamp(market_time, tz=timezone.utc).astimezone()
        if market_time else None
    )

    return {
        "symbol": symbol,
        "price": float(price),
        "previous_close": float(previous),
        "change": change,
        "percent": percent,
        "currency": currency,
        "timestamp": timestamp,
        "history": history,
    }
