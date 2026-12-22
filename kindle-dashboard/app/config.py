import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Dashboard server
HOST = os.getenv("DASHBOARD_HOST", "0.0.0.0")
PORT = int(os.getenv("DASHBOARD_PORT", "8000"))
API_TOKEN = os.getenv("DASHBOARD_API_TOKEN", "")

# Home Assistant API
HOMELAB_API_URL = os.getenv(
    "HOMELAB_API_URL",
    "http://10.0.0.74:8765",
).rstrip("/")

HOMELAB_API_TOKEN = os.getenv("HOMELAB_API_TOKEN", "")

# Refresh intervals, in seconds
IMAGE_REFRESH = int(os.getenv("IMAGE_REFRESH", "900"))

# Files
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

DASHBOARD_IMAGE = OUTPUT_DIR / "dashboard.png"