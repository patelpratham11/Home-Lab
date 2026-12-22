# Homelab Telegram Bot

A private Telegram assistant that proxies weather, server, Pi-hole, news, and stock requests through the Homelab API.

Only the numeric Telegram user ID in `ALLOWED_TELEGRAM_USER_ID` can use bot commands. The bot uses Telegram long polling, so no inbound webhook port is required.

## Features

- Current weather and next-hour forecast
- Server CPU, memory, disk, temperature, uptime, and Wi-Fi report
- Pi-hole status and query statistics
- Google News headlines through the Homelab API
- Individual and watchlist stock quotes
- Morning and evening scheduled briefs
- Scheduled server watchdog alerts

## Requirements

- Python 3.10 or newer
- A Telegram bot token from BotFather
- The numeric Telegram user ID of the bot owner
- A running Homelab API

## Setup

```bash
cd telegram-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Create the bot with BotFather, start a private chat with it, and configure:

```dotenv
TELEGRAM_BOT_TOKEN=<bot-token>
ALLOWED_TELEGRAM_USER_ID=<numeric-user-id>

HOMELAB_API_URL=http://127.0.0.1:8765
HOMELAB_API_TOKEN=<Homelab API token>

WATCHDOG_CHAT_ID=<numeric-user-id>
SERVER_CPU_THRESHOLD=90
SERVER_RAM_THRESHOLD=90
SERVER_DISK_THRESHOLD=90
SERVER_TEMP_THRESHOLD=85
```

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `TELEGRAM_BOT_TOKEN` | Yes | Empty | Telegram bot authentication |
| `ALLOWED_TELEGRAM_USER_ID` | Yes | `0` | Numeric owner ID authorized to issue commands |
| `HOMELAB_API_URL` | Yes | Empty | Base URL of the Homelab API |
| `HOMELAB_API_TOKEN` | Yes | Empty | Token sent to the Homelab API |
| `WATCHDOG_CHAT_ID` | No | Empty | Chat ID that receives watchdog alerts |
| `SERVER_CPU_THRESHOLD` | No | `90` | CPU watchdog threshold (%) |
| `SERVER_RAM_THRESHOLD` | No | `90` | RAM watchdog threshold (%) |
| `SERVER_DISK_THRESHOLD` | No | `90` | Disk watchdog threshold (%) |
| `SERVER_TEMP_THRESHOLD` | No | `85` | Temperature watchdog threshold (°C) |

`WEATHER_LOCATION` is used by the Homelab API, not by this bot. The bot fetches all weather data through `/api/weather`.

Never commit `.env` or a Telegram bot token.

## Run

```bash
python -m src.bot
```

The process logs into Telegram and waits for `/start`, commands, scheduled jobs, and watchdog checks.

## Commands

| Command | Action |
|---|---|
| `/start` | Welcome message and command summary |
| `/help` | Detailed command help |
| `/weather` | Current weather and next-hour forecast |
| `/pihole` | Pi-hole blocking status and DNS statistics |
| `/server` | CPU, memory, disk, temperature, uptime, and Wi-Fi |
| `/news` | US, world, technology, and business headlines |
| `/stocks` | Quotes for the symbols in `data/watchlist.json` |
| `/stock TICKER` | Quote for one stock or ETF |
| `/brief` | Build a complete on-demand morning-style briefing |
| `/briefsettings` | Display morning/evening schedule and status |
| `/setmorning HH:MM` | Set and enable the morning briefing |
| `/setevening HH:MM` | Set and enable the evening briefing |
| `/morningon` | Enable the morning briefing |
| `/morningoff` | Disable the morning briefing |
| `/eveningon` | Enable the evening briefing |
| `/eveningoff` | Disable the evening briefing |

## Scheduled briefs

Briefing preferences are stored in `data/briefing_settings.json`. If the file is missing or invalid, the defaults are:

- Morning: enabled at `07:00`
- Evening: enabled at `20:30`

Times use `America/New_York`. A morning brief includes weather, the watchlist, headlines, server health, and Pi-hole status. An evening brief omits weather and includes more news headlines.

## Watchlist and watchdog

The watchlist is loaded from `telegram-bot/data/watchlist.json`. The checked-in defaults are `SNOW`, `NVDA`, `FTEC`, and `VOO`. Yahoo Finance values may be delayed.

The watchdog begins after 30 seconds and checks server thresholds every 300 seconds. A metric must exceed its threshold for two consecutive checks before an alert is sent. Alerts enter a 30-minute cooldown, and recovery is reported when a metric falls below the threshold.

## systemd

The supplied unit uses Telegram polling and waits for the Homelab API service:

```bash
sudo cp /srv/Home-Lab/systemd/telegram-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now telegram-bot.service
```

The service expects `/srv/Home-Lab/telegram-bot/.env` and `/srv/Home-Lab/telegram-bot/.venv`.
