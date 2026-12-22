import httpx

from app import config


async def fetch_endpoint(endpoint: str) -> dict:
    """Fetch data from the Home Assistant API."""

    if not config.HOMELAB_API_TOKEN:
        raise RuntimeError("HOMELAB_API_TOKEN is not configured")

    url = f"{config.HOMELAB_API_URL}/{endpoint.lstrip('/')}"

    headers = {
        "X-API-Token": config.HOMELAB_API_TOKEN,
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()


async def get_weather_data() -> dict:
    return await fetch_endpoint("/api/weather")


async def get_server_data() -> dict:
    return await fetch_endpoint("/api/server")


async def get_pihole_data() -> dict:
    return await fetch_endpoint("/api/pihole")

async def get_stocks_data() -> dict:
    return await fetch_endpoint("/api/stocks")