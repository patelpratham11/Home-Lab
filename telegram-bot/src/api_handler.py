import httpx

from .config import settings


async def fetch_endpoint(endpoint: str) -> dict:
    """Fetch data from the Home Assistant API."""

    print(f"[API CLIENT] Calling endpoint: {endpoint}")
    print(f"[API CLIENT] Base URL: {settings.homelab_api_url}")
    print(f"[API CLIENT] Token configured: {bool(settings.homelab_api_token)}")

    if not settings.homelab_api_token:
        raise RuntimeError("HOMELAB_API_TOKEN is not configured")

    if not settings.homelab_api_url:
        raise RuntimeError("HOMELAB_API_URL is not configured")

    url = f"{settings.homelab_api_url.rstrip('/')}/{endpoint.lstrip('/')}"

    headers = {
        "X-API-Token": settings.homelab_api_token,
    }

    async with httpx.AsyncClient(timeout=15) as client:
        print(f"[API CLIENT] Sending GET: {url}")

        response = await client.get(url, headers=headers)

        print(f"[API CLIENT] Response status: {response.status_code}")

        response.raise_for_status()
        return response.json()


async def get_weather_data() -> dict:
    return await fetch_endpoint("/api/weather")


async def get_server_data() -> dict:
    return await fetch_endpoint("/api/server")


async def get_pihole_data() -> dict:
    return await fetch_endpoint("/api/pihole")

async def get_quote(ticker: str) -> dict:
    return await fetch_endpoint(f"/api/stocks/{ticker}")

async def get_news_data() -> dict:
    return await fetch_endpoint("/api/news")