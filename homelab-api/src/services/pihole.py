
import os
import json
import subprocess
from pathlib import Path
from datetime import datetime, timezone

import httpx


PIHOLE_URL = os.getenv("PIHOLE_URL", "http://10.0.0.74")
PIHOLE_PASSWORD = os.getenv("PIHOLE_PASSWORD")

STATE_FILE = Path(
    os.getenv("PIHOLE_STATE_FILE", "data/pihole_last_check.json")
)


def load_last_check():
    try:
        with STATE_FILE.open("r") as file:
            return json.load(file).get("last_check")
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def save_last_check(timestamp):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    with STATE_FILE.open("w") as file:
        json.dump({"last_check": timestamp}, file)


def get_new_errors(last_check):
    """Read new Pi-hole warnings/errors from systemd journal."""

    if not last_check:
        return [], "First check — tracking starts now."

    try:
        result = subprocess.run(
            [
                "journalctl",
                "-u", "pihole-FTL",
                "--since", f"@{last_check}",
                "-p", "warning",
                "--no-pager",
                "-o", "short-iso",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

        if result.returncode != 0:
            return [], "Could not read Pi-hole system logs."

        entries = [
            line.strip()
            for line in result.stdout.splitlines()
            if line.strip()
        ]

        return entries[-5:], None

    except (subprocess.TimeoutExpired, FileNotFoundError):
        return [], "Could not access journalctl."


async def fetch_pihole_stats():
    """Authenticate and retrieve Pi-hole v6 statistics."""

    if not PIHOLE_PASSWORD:
        raise ValueError("PIHOLE_PASSWORD is missing from .env")

    async with httpx.AsyncClient(timeout=10) as client:
        auth_response = await client.post(
            f"{PIHOLE_URL}/api/auth",
            json={"password": PIHOLE_PASSWORD},
        )
        auth_response.raise_for_status()

        auth_data = auth_response.json()
        sid = auth_data["session"]["sid"]

        headers = {"X-FTL-SID": sid}

        stats_response = await client.get(
            f"{PIHOLE_URL}/api/stats/summary",
            headers=headers,
        )
        stats_response.raise_for_status()

        blocking_response = await client.get(
            f"{PIHOLE_URL}/api/dns/blocking",
            headers=headers,
        )
        blocking_response.raise_for_status()

        return (
            stats_response.json(),
            blocking_response.json(),
        )


async def get_pihole_data():
    """Return all Pi-hole information needed by API clients."""

    stats, blocking = await fetch_pihole_stats()

    # Read previous check and collect new journal entries.
    last_check = load_last_check()

    errors, log_note = get_new_errors(last_check)

    # Update timestamp after checking the journal.
    now = int(datetime.now(timezone.utc).timestamp())
    save_last_check(now)

    queries = stats.get("queries", {})

    return {
        "blocking_enabled": blocking.get("blocking", False),
        "blocked": queries.get("blocked", 0),
        "total": queries.get("total", 0),
        "percent_blocked": queries.get("percent_blocked", 0),
        "errors": errors,
        "log_note": log_note,
        "last_checked": datetime.now().astimezone().isoformat(),
    }
