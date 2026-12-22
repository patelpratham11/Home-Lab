import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    allowed_telegram_user_id: int = int(os.getenv("ALLOWED_TELEGRAM_USER_ID", "0"))
    weather_location: str = os.getenv("WEATHER_LOCATION", "Wilmington, Delaware").strip()
    homelab_api_token: str = os.getenv("HOMELAB_API_TOKEN", "").strip()
    homelab_api_url: str = os.getenv("HOMELAB_API_URL", "").strip()


settings = Settings()
