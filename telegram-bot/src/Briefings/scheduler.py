
import json
from datetime import time
from pathlib import Path
from zoneinfo import ZoneInfo

from ..config import settings
from .daily import send_morning_brief, send_evening_brief


TIMEZONE = ZoneInfo("America/New_York")

SETTINGS_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "briefing_settings.json"
)

DEFAULT_SETTINGS = {
    "morning": {
        "enabled": True,
        "time": "07:00",
    },
    "evening": {
        "enabled": True,
        "time": "20:30",
    },
}


def load_briefing_settings():
    try:
        with SETTINGS_FILE.open("r") as file:
            saved = json.load(file)

        result = json.loads(json.dumps(DEFAULT_SETTINGS))

        for period in ("morning", "evening"):
            if period in saved:
                result[period].update(saved[period])

        return result

    except (FileNotFoundError, json.JSONDecodeError):
        return json.loads(json.dumps(DEFAULT_SETTINGS))


def save_briefing_settings(config):
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = SETTINGS_FILE.with_suffix(".tmp")

    with temporary_file.open("w") as file:
        json.dump(config, file, indent=4)

    temporary_file.replace(SETTINGS_FILE)


def schedule_briefings(application):
    """Refresh scheduled jobs using saved preferences."""

    job_queue = application.job_queue
    config = load_briefing_settings()

    schedules = {
        "morning": (send_morning_brief, "morning-brief"),
        "evening": (send_evening_brief, "evening-brief"),
    }

    for period, (callback, job_name) in schedules.items():

        # Remove any existing job with this name.
        for job in job_queue.get_jobs_by_name(job_name):
            job.schedule_removal()

        if not config[period]["enabled"]:
            continue

        hour, minute = map(
            int,
            config[period]["time"].split(":"),
        )

        job_queue.run_daily(
            callback,
            time=time(
                hour=hour,
                minute=minute,
                tzinfo=TIMEZONE,
            ),
            chat_id=settings.allowed_telegram_user_id,
            name=job_name,
        )


def update_briefing_settings(
    application,
    period,
    enabled=None,
    new_time=None,
):
    config = load_briefing_settings()

    if enabled is not None:
        config[period]["enabled"] = enabled

    if new_time is not None:
        config[period]["time"] = new_time

    save_briefing_settings(config)
    schedule_briefings(application)

    return config
