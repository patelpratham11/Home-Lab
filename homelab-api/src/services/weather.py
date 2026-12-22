
from datetime import datetime
from zoneinfo import ZoneInfo

import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _get_json(url: str, params: dict) -> dict:
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def _geocode(location: str) -> dict:
    data = _get_json(
        GEOCODING_URL,
        {
            "name": location,
            "count": 1,
            "language": "en",
            "format": "json",
        },
    )

    results = data.get("results") or []

    if not results:
        raise ValueError(f"Could not find the location: {location}")

    return results[0]


def _weather_description(code: int | None) -> str:
    if code is None:
        return "Unknown conditions"

    return WEATHER_CODES.get(code, "Unspecified conditions")


def _precipitation_text(amount_inches: float | None) -> str:
    amount = amount_inches or 0.0

    if amount < 0.002:
        return "No measurable precipitation"

    millimeters = amount * 25.4

    return f"Yes — {amount:.2f} in ({millimeters:.1f} mm)"


def get_weather_data(location: str) -> dict:
    """Retrieve structured weather information."""

    place = _geocode(location)

    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": (
            "temperature_2m,apparent_temperature,precipitation,rain,"
            "showers,snowfall,weather_code,wind_speed_10m,"
            "wind_direction_10m"
        ),
        "hourly": (
            "temperature_2m,apparent_temperature,precipitation,"
            "precipitation_probability,weather_code,wind_speed_10m"
        ),
        "daily": "sunrise,sunset",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "auto",
        "forecast_days": 2,
    }

    data = _get_json(FORECAST_URL, params)

    current = data["current"]
    hourly = data["hourly"]

    timezone = ZoneInfo(data["timezone"])
    now = datetime.now(timezone)

    daily = data.get("daily", {})

    def format_sun_time(values):
        if not values:
            return "--"

        value = datetime.fromisoformat(values[0])

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone)

        return value.strftime("%I:%M %p").lstrip("0")


    sunrise = format_sun_time(daily.get("sunrise"))
    sunset = format_sun_time(daily.get("sunset"))

    next_index = next(
        (
            i
            for i, timestamp in enumerate(hourly["time"])
            if datetime.fromisoformat(timestamp).replace(tzinfo=timezone) > now
        ),
        None,
    )

    if next_index is None:
        raise ValueError("The next-hour forecast was not available.")

    next_time = datetime.fromisoformat(hourly["time"][next_index])

    location_name = place.get("name", location)

    admin = place.get("admin1")

    if admin:
        location_name = f"{location_name}, {admin}"

    return {
        "location": location_name,
        "timezone": data["timezone"],
        "updated": now.isoformat(),
        "sunrise": sunrise,
        "sunset": sunset,

        "current": {
            "temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "weather_code": current["weather_code"],
            "condition": _weather_description(
                current.get("weather_code")
            ),
            "wind_speed": current["wind_speed_10m"],
            "wind_direction": current.get("wind_direction_10m"),
            "precipitation": current.get("precipitation") or 0.0,
        },

        "next_hour": {
            "time": next_time.isoformat(),
            "temperature": hourly["temperature_2m"][next_index],
            "feels_like": hourly["apparent_temperature"][next_index],
            "weather_code": hourly["weather_code"][next_index],
            "condition": _weather_description(
                hourly["weather_code"][next_index]
            ),
            "wind_speed": hourly["wind_speed_10m"][next_index],
            "precipitation": (
                hourly["precipitation"][next_index] or 0.0
            ),
            "precipitation_probability": (
                hourly["precipitation_probability"][next_index]
            ),
        },
    }