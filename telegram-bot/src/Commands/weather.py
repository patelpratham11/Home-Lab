
from datetime import datetime

from ..api_handler import get_weather_data


def _precipitation_text(precipitation: float) -> str:
    if precipitation >= 0.002:
        return f"Yes — {precipitation:.2f} in"
    return "No measurable precipitation"


async def get_weather_report() -> str:
    """Fetch and format weather information from the Home Lab API."""

    data = await get_weather_data()

    current = data["current"]
    next_hour = data["next_hour"]

    now = datetime.fromisoformat(data["updated"])

    wind_direction = current["wind_direction"]

    direction_text = (
        f", {wind_direction:.0f}°"
        if wind_direction is not None
        else ""
    )

    current_precip = current["precipitation"]

    current_precip_text = _precipitation_text(current_precip)

    next_precip_text = _precipitation_text(
        next_hour["precipitation"]
    )

    next_time = datetime.fromisoformat(next_hour["time"])

    return (
        f"🌤 Weather — {data['location']}\n"
        f"Updated: {now.strftime('%-I:%M %p %Z')}\n\n"

        f"CURRENT CONDITIONS\n"
        f"• {current['condition']}\n"
        f"• Temperature: {current['temperature']:.0f}°F\n"
        f"• Feels like: {current['feels_like']:.0f}°F\n"
        f"• Wind: {current['wind_speed']:.1f} mph"
        f"{direction_text}\n"
        f"• Precipitation: {current_precip_text}\n\n"

        f"IN ABOUT 1 HOUR — {next_time.strftime('%-I:%M %p')}\n"
        f"• {next_hour['condition']}\n"
        f"• Temperature: {next_hour['temperature']:.0f}°F\n"
        f"• Feels like: {next_hour['feels_like']:.0f}°F\n"
        f"• Wind: {next_hour['wind_speed']:.1f} mph\n"
        f"• Precipitation: {next_precip_text}"
        f" (chance: {next_hour['precipitation_probability']}%)"
    )
