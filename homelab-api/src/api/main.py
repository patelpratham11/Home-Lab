
from datetime import datetime
import os
import secrets
import logging
import asyncio

from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, Depends

from ..config import settings
from ..services.weather import get_weather_data
from ..services.server import get_server_stats
from ..services.pihole import fetch_pihole_stats
from ..services.stocks import get_quote
from ..services.news import get_news

logger = logging.getLogger(__name__)

API_TOKEN = os.getenv("HOMELAB_API_TOKEN", "").strip()


def verify_token(x_api_token: str = Header(default="")):
    if not API_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="API token is not configured.",
        )

    if not secrets.compare_digest(x_api_token, API_TOKEN):
        raise HTTPException(
            status_code=401,
            detail="Invalid API token.",
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not API_TOKEN:
        raise RuntimeError(
            "HOMELAB_API_TOKEN is missing from .env"
        )

    logger.info("Homelab API started.")

    yield

    logger.info("Homelab API stopped.")


app = FastAPI(
    title="Homelab API",
    description="Internal API for the Ratan Home Lab.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "service": "homelab-api",
    }


@app.get("/api/weather")
async def weather(
    _: None = Depends(verify_token),
):
    return await asyncio.to_thread(
        get_weather_data,
        settings.weather_location,
    )


@app.get("/api/server")
async def server(
    _: None = Depends(verify_token),
):
    return await get_server_stats()



from datetime import datetime

@app.get("/api/pihole")
async def pihole(_: None = Depends(verify_token)):
    stats, blocking = await fetch_pihole_stats()
    queries = stats.get("queries", {})

    return {
        "blocking_enabled": blocking.get("blocking", False),
        "blocked": queries.get("blocked", 0),
        "total": queries.get("total", 0),
        "percent_blocked": queries.get("percent_blocked", 0),
        "errors": [],
        "log_note": "Pi-hole journal monitoring is not configured.",
        "last_checked": datetime.now().astimezone().isoformat(),
    }

@app.get("/api/stocks")
async def stocks(
    _: None = Depends(verify_token),
):
    indices = [
        ("S&P 500", "^GSPC"),
        ("NASDAQ", "^IXIC"),
        ("DOW JONES", "^DJI"),
    ]

    async def fetch_index(name: str, symbol: str):
        try:
            quote = await asyncio.to_thread(get_quote, symbol)

            return {
                "name": name,
                "symbol": symbol,
                "price": quote["price"],
                "change": quote["percent"],
                "price_change": quote["change"],
                "currency": quote["currency"],
                "timestamp": (
                    quote["timestamp"].isoformat()
                    if quote["timestamp"]
                    else None
                ),
                "history": quote["history"],
            }

        except Exception as exc:
            logger.warning("Stock quote failed for %s: %s", symbol, exc)

            return {
                "name": name,
                "symbol": symbol,
                "price": None,
                "change": None,
                "error": str(exc),
            }

    results = await asyncio.gather(
        *(fetch_index(name, symbol) for name, symbol in indices)
    )

    return {"stocks": results}

@app.get("/api/news")
async def news(
    _: None = Depends(verify_token),
):
    return {"headlines": get_news(limit_per_category=3)}


@app.get("/api/stocks/{symbol}")
async def stock_quote(
    symbol: str,
    _: None = Depends(verify_token),
):
    return get_quote(symbol)

@app.get("/api/overview")
async def overview(
    _: None = Depends(verify_token),
):
    weather_task = asyncio.to_thread(
        get_weather_data,
        settings.weather_location,
    )

    server_task = get_server_stats()
    pihole_task = fetch_pihole_stats()

    weather_data, server_data, pihole_result = await asyncio.gather(
        weather_task,
        server_task,
        pihole_task,
    )

    stats, blocking = pihole_result
    queries = stats.get("queries", {})

    return {
        "weather": weather_data,
        "server": server_data,
        "pihole": {
            "blocking_enabled": blocking.get("blocking", False),
            "queries": {
                "total": queries.get("total", 0),
                "blocked": queries.get("blocked", 0),
                "percent_blocked": queries.get("percent_blocked", 0),
            },
        },
    }
