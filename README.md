# Home Lab

A small home-lab codebase with a private API, an e-reader dashboard, and a Telegram assistant.

## Projects

| Directory | Description |
|---|---|
| [`homelab-api/`](homelab-api/README.md) | FastAPI service for weather, server, Pi-hole, stock, and news data |
| [`kindle-dashboard/`](kindle-dashboard/README.md) | Generates and serves an 800 x 600 PNG dashboard using the Homelab API |
| [`telegram-bot/`](telegram-bot/README.md) | Private Telegram bot for homelab reports, stock lookups, briefings, and alerts |
| [`systemd/`](systemd/README.md) | systemd unit files for running the three services on Linux |

## How the services fit together

The Homelab API fetches data from external services and the local server/Pi-hole. The Kindle Dashboard and Telegram Bot request data from that API using the shared `HOMELAB_API_TOKEN`.

```text
Open-Meteo / Yahoo Finance / Google News / Pi-hole / server
                           |
                           v
                     Homelab API
                      /         \
                     v           v
          Kindle Dashboard    Telegram Bot
            dashboard.png    polling + messages
```

Run the API first. The dashboard and bot both need its URL and token configured in their own `.env` files.

## Local development

Each project has its own dependencies, configuration, and setup instructions. From a project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in the required values in `.env`, then follow that project's README to run it. Do not commit `.env` files or credentials.

## Deployment

The included systemd units expect the repository at `/srv/Home-Lab`, the service account `serveradmin`, and a separate `.venv` and `.env` in each project directory. Review [`systemd/README.md`](systemd/README.md) before installing the units, especially if your paths or Linux user differ.

## Security

- Keep the API private to your trusted network and use a strong `HOMELAB_API_TOKEN`.
- The Telegram bot restricts commands to the configured numeric Telegram user ID.
- Treat bot tokens, Pi-hole passwords, and API tokens as secrets. Store them only in local `.env` files.
