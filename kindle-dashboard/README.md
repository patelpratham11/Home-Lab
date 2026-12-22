# Kindle Dashboard

A FastAPI application that displays current homelab information as an 800 x 600 PNG for an old Kindle or another browser-based e-reader.

The dashboard fetches data from the [Homelab API](../homelab-api/README.md), renders it with Pillow, and serves the generated image without browser caching.

## Features

- Weather, feels-like temperature, wind, precipitation, sunrise, and sunset
- Server CPU, memory, disk, temperature, uptime, and Wi-Fi status
- Pi-hole blocking status and DNS query totals
- S&P 500, NASDAQ, and Dow Jones quotes
- Automatic 800 x 600 PNG generation
- FastAPI health and image endpoints

The current code does not expose a Pomodoro timer or timer-control API.

## Requirements

- Python 3.10 or newer
- A running Homelab API
- Network access from the dashboard host to the API
- Pillow-compatible fonts

## Setup

```bash
cd kindle-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Configure the service:

```dotenv
DASHBOARD_HOST=0.0.0.0
DASHBOARD_PORT=8000
DASHBOARD_API_TOKEN=<optional-dashboard-token>

HOMELAB_API_URL=http://127.0.0.1:8765
HOMELAB_API_TOKEN=<Homelab API token>

IMAGE_REFRESH=900
```

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `DASHBOARD_HOST` | No | `0.0.0.0` | FastAPI bind address |
| `DASHBOARD_PORT` | No | `8000` | FastAPI port |
| `DASHBOARD_API_TOKEN` | No | Empty | Reserved by the current code; no dashboard route currently requires it |
| `HOMELAB_API_URL` | Yes | `http://10.0.0.74:8765` | Base URL of the Homelab API |
| `HOMELAB_API_TOKEN` | Yes | Empty | Token sent to the Homelab API |
| `IMAGE_REFRESH` | No | `900` | Delay in seconds after each full refresh/render cycle |

The font variables and output variable shown in older `.env.example` files are not read by the current Python configuration. Fonts are loaded from `fonts/`, with DejaVu fallbacks, and the image is written to `output/dashboard.png`.

Never commit `.env`.

## Run

Development:

```bash
python -m app.main
```

The application exposes:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Application status |
| `GET` | `/api/health` | Service and data-load status |
| `GET` | `/dashboard.png` | Latest generated PNG |
| `GET` | `/docs` | Interactive FastAPI documentation |

Example:

```bash
curl http://127.0.0.1:8000/api/health
curl -I http://127.0.0.1:8000/dashboard.png
```

Open `http://DASHBOARD_HOST:8000/dashboard.png` on the Kindle browser.

## Refresh behavior

On startup, a background worker immediately requests weather, server, Pi-hole, and stock data, renders `output/dashboard.png`, and then waits `IMAGE_REFRESH` seconds before repeating.

Provider/API failures are logged and leave the last available in-memory values in place. The first successful or subsequent refresh does not need to restart the service.

## systemd

The supplied unit runs the application on port 8000 and waits for the Homelab API service:

```bash
sudo cp /srv/Home-Lab/systemd/kindle-dashboard.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now kindle-dashboard.service
```

The service expects `/srv/Home-Lab/kindle-dashboard/.env` and the virtual environment at `/srv/Home-Lab/kindle-dashboard/.venv`.
