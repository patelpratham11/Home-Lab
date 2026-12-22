# Homelab API

A private FastAPI service that exposes weather, server, Pi-hole, stock, and news information to the Kindle dashboard and Telegram bot.

The API is not intended to be public. Protected endpoints require the `X-API-Token` header and the same token configured in every API client.

## Features

- Open-Meteo weather lookup for a configured location
- CPU, memory, disk, temperature, uptime, and Wi-Fi server statistics
- Pi-hole v6 authentication and DNS statistics
- Yahoo Finance quotes and short price histories
- Google News RSS headlines grouped by US, world, technology, and business
- A combined overview endpoint for the dashboard

## Requirements

- Python 3.10 or newer
- Network access to Open-Meteo, Yahoo Finance, Google News RSS, and Pi-hole
- A Pi-hole v6 instance
- Linux server statistics can be collected with `psutil`; Wi-Fi details additionally use `iw`, `iwgetid`, and `/sys/class/net`

Install dependencies from this directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuration

Required configuration:

```dotenv
HOMELAB_API_TOKEN=<long-random-api-token>
WEATHER_LOCATION=Downingtown, Pennsylvania
PIHOLE_URL=http://10.0.0.74
PIHOLE_PASSWORD=<Pi-hole application password>
```

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `HOMELAB_API_TOKEN` | Yes | None | Bearer value sent in `X-API-Token` |
| `WEATHER_LOCATION` | No | `Wilmington, Delaware` | Location passed to Open-Meteo geocoding |
| `PIHOLE_URL` | No | `http://10.0.0.74` | Base URL of the Pi-hole v6 API |
| `PIHOLE_PASSWORD` | Yes for Pi-hole | None | Password used for Pi-hole v6 authentication |
| `PIHOLE_STATE_FILE` | No | `data/pihole_last_check.json` | Stores the journal-check timestamp |

The state file is created automatically. `SERVER_CPU_THRESHOLD`, `SERVER_RAM_THRESHOLD`, `SERVER_DISK_THRESHOLD`, and `SERVER_TEMP_THRESHOLD` are not used by this API service.

Generate a token with:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

Never commit `.env`.

## Running

Development:

```bash
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8765
```

FastAPI documentation is available at `http://localhost:8765/docs`.

The systemd unit uses this entry point and port:

```bash
sudo cp /srv/Home-Lab/systemd/homelab-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now homelab-api.service
```

The service expects the virtual environment and `.env` file under `/srv/Home-Lab/homelab-api`.

## API

`/api/health` is public. All other endpoints require `X-API-Token`.

| Method | Endpoint | Response |
|---|---|---|
| `GET` | `/api/health` | Service status |
| `GET` | `/api/weather` | Current weather, sunrise/sunset, and next-hour forecast |
| `GET` | `/api/server` | CPU, memory, disk, temperature, uptime, and Wi-Fi |
| `GET` | `/api/pihole` | Blocking status and DNS query totals |
| `GET` | `/api/stocks` | S&P 500, NASDAQ, and Dow Jones quotes |
| `GET` | `/api/stocks/{symbol}` | Quote and recent daily history for one symbol |
| `GET` | `/api/news` | Latest headlines in four categories |
| `GET` | `/api/overview` | Combined weather, server, and Pi-hole data |

Example:

```bash
curl http://127.0.0.1:8765/api/health

curl -H "X-API-Token: YOUR_TOKEN" \
  http://127.0.0.1:8765/api/overview
```

Missing or invalid tokens return `500` or `401` respectively when the API token is unconfigured or does not match.
