# systemd Units

This directory contains systemd unit files for running the Home Lab services on a Linux host:

- `homelab-api.service` — the API, listening on port `8765`
- `kindle-dashboard.service` — the dashboard, listening on port `8000`
- `telegram-bot.service` — the Telegram bot, using long polling

## Expected deployment layout

The supplied units assume:

- Repository path: `/srv/Home-Lab`
- Linux service account: `serveradmin`
- Each application has its own `.venv` and `.env` file
- Project setup has been completed using that project's README

The dashboard and Telegram bot are configured to start after the Homelab API. Update the `User`, `WorkingDirectory`, `EnvironmentFile`, and `ExecStart` values in a unit if your deployment differs.

## Install and start

Copy the unit files to systemd's service directory, reload systemd, then enable and start the API before its clients:

```bash
sudo cp /srv/Home-Lab/systemd/homelab-api.service /etc/systemd/system/
sudo cp /srv/Home-Lab/systemd/kindle-dashboard.service /etc/systemd/system/
sudo cp /srv/Home-Lab/systemd/telegram-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now homelab-api.service
sudo systemctl enable --now kindle-dashboard.service
sudo systemctl enable --now telegram-bot.service
```

## Manage and inspect services

```bash
sudo systemctl status homelab-api.service
sudo systemctl restart kindle-dashboard.service
sudo systemctl stop telegram-bot.service
sudo journalctl -u homelab-api.service -f
```

After editing a unit file, run `sudo systemctl daemon-reload` and restart the affected service.
