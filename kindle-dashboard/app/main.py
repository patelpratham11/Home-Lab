import asyncio
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.responses import FileResponse

from app import config
from app.config import DASHBOARD_IMAGE

from app.renderer import render_dashboard

from app.api_handler import (
    get_weather_data,
    get_server_data,
    get_pihole_data,
    get_stocks_data,
)

# -------------------------------------------------
# Application state
# -------------------------------------------------


weather_data = {
    "location": "Loading",
    "temperature": "--",
    "feels_like": "--",
    "condition": "Loading",
    "weather_code": None,
    "wind": "--",
    "precipitation": "Unknown",
    "next_hour": "--",
}

server_data = {
    "cpu": "--",
    "ram": "--",
    "disk": "--",
    "temperature": None,
    "uptime": "--",
    "wifi": {},
}

pihole_data = {
    "status": "UNKNOWN",
    "blocked": "--",
}

alerts = []

stocks_data = []

quick_info = {
    "sunrise": "--",
    "sunset": "--",
}

last_weather_refresh = 0
last_server_refresh = 0
last_pihole_refresh = 0
last_stocks_refresh = 0

STOCKS_REFRESH = 900


# -------------------------------------------------
# Data formatting
# -------------------------------------------------

def format_precipitation(amount):
    if amount is None:
        return "Unknown"

    if amount == 0:
        return "None"

    return f"{amount:.1f} mm"


# -------------------------------------------------
# Refresh functions
# -------------------------------------------------

async def refresh_weather():
    global weather_data, quick_info

    try:
        data = await get_weather_data()
        
        quick_info = {
            "sunrise": data.get("sunrise", "--"),
            "sunset": data.get("sunset", "--"),
        }

        current = data["current"]
        next_hour = data["next_hour"]

        weather_data = {
            "location": data.get("location", "Unknown"),
            "temperature": round(current["temperature"]),
            "feels_like": round(current["feels_like"]),
            "condition": current["condition"],
            "weather_code": current.get("weather_code"),
            "wind": round(current["wind_speed"]),
            "precipitation": format_precipitation(
                current.get("precipitation")
            ),
            "next_hour": f"{round(next_hour['temperature'])}°F",
        }

        print("[Dashboard] Weather refreshed")

    except Exception as exc:
        print(f"[Dashboard] Weather refresh failed: {exc}")


async def refresh_server():
    global server_data

    try:
        data = await get_server_data()

        server_data = {
            "cpu": round(data["cpu"]),
            "ram": round(data["ram"]),
            "disk": round(data["disk"]),
            "temperature": data.get("temperature"),
            "uptime": data.get("uptime", "--"),
            "wifi": data.get("wifi", {}),
        }

        print("[Dashboard] Server stats refreshed")

    except Exception as exc:
        print(f"[Dashboard] Server refresh failed: {exc}")


async def refresh_pihole():
    global pihole_data

    try:
        data = await get_pihole_data()

        queries = data.get("queries", {})

        pihole_data = {
            "status": (
                "ENABLED"
                if data.get("blocking_enabled") == "enabled"
                else "DISABLED"
            ),
            "blocked": f"{queries.get('blocked', 0):,}",
            "total": f"{queries.get('total', 0):,}",
            "percent_blocked": round(
                queries.get("percent_blocked", 0), 1
            ),
        }

        print("[Dashboard] Pi-hole refreshed")

    except Exception as exc:
        print(f"[Dashboard] Pi-hole refresh failed: {exc}")


async def refresh_stocks():
    global stocks_data

    try:
        data = await get_stocks_data()
        stocks_data = data.get("stocks", [])

        successful = sum(
            1 for stock in stocks_data
            if stock.get("price") is not None
        )

        print(
            f"[Dashboard] Stocks refreshed: "
            f"{successful}/{len(stocks_data)} indices available"
        )

    except Exception as exc:
        print(f"[Dashboard] Stocks refresh failed: {exc}")
        
# -------------------------------------------------
# Image rendering
# -------------------------------------------------

def refresh_image():
    global alerts

    alerts = []

    try:
        render_dashboard(
            weather=weather_data,
            server=server_data,
            pihole=pihole_data,
            alerts=alerts,
            stocks=stocks_data,
            quick_info=quick_info,
        )

    except Exception as exc:
        print(f"[Dashboard] Image rendering failed: {exc}")


# -------------------------------------------------
# Background refresh loop
# -------------------------------------------------

async def background_worker():
    while True:
        await refresh_weather()
        await refresh_server()
        await refresh_pihole()
        await refresh_stocks()

        await asyncio.to_thread(refresh_image)

        await asyncio.sleep(config.IMAGE_REFRESH)
        
# -------------------------------------------------
# FastAPI lifecycle
# -------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    worker = asyncio.create_task(background_worker())

    print("[Dashboard] Started")
    print(f"[Dashboard] Image: {DASHBOARD_IMAGE}")
    print(f"[Dashboard] Home Assistant API: {config.HOMELAB_API_URL}")

    yield

    worker.cancel()

    try:
        await worker
    except asyncio.CancelledError:
        pass

    print("[Dashboard] Stopped")


app = FastAPI(
    title="Kindle Dashboard",
    version="1.0.0",
    lifespan=lifespan,
)


# -------------------------------------------------
# Authentication
# -------------------------------------------------

def require_api_token(x_api_token: str = Header(default="")):
    if not config.API_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="Dashboard API token is not configured",
        )

    if not secrets.compare_digest(x_api_token, config.API_TOKEN):
        raise HTTPException(
            status_code=401,
            detail="Invalid API token",
        )


# -------------------------------------------------
# Dashboard endpoints
# -------------------------------------------------

@app.get("/")
async def home():
    return {
        "application": "Kindle Dashboard",
        "status": "running",
        "image": "/dashboard.png",
    }


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "weather_loaded": weather_data.get("condition") != "Loading",
        "server_loaded": server_data.get("cpu") != "--",
        "pihole_loaded": pihole_data.get("status") != "UNKNOWN",
    }


@app.get("/dashboard.png")
async def dashboard_image():
    if not DASHBOARD_IMAGE.exists():
        raise HTTPException(
            status_code=404,
            detail="Dashboard image has not been generated yet",
        )

    return FileResponse(
        DASHBOARD_IMAGE,
        media_type="image/png",
        headers={"Cache-Control": "no-store"},
    )


# -------------------------------------------------
# Run directly for development
# -------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=config.HOST,
        port=config.PORT,
        reload=False,
    )