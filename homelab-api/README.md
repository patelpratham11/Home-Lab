# Homelab Weather Bot

A small, private Telegram bot. The first version has no AI and supports:

- `/weather` — current conditions, wind speed, precipitation, feels-like temperature, and the next hourly forecast.
- `/help` — lists the available command.

Weather data comes from the free Open-Meteo API. No weather API key is needed.

## 1. Create the Telegram bot

1. In Telegram, open **@BotFather**.
2. Send `/newbot` and follow the prompts.
3. Copy the bot token. Treat it like a password.
4. Start a private chat with your new bot and press **Start**.

You will also need your numeric Telegram user ID. You can obtain it from a trusted Telegram user-ID bot, or temporarily add a small `getUpdates` diagnostic during setup. Do not use your username; this project checks the numeric ID.

## 2. Set up on your Mac

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set:

- `TELEGRAM_BOT_TOKEN`
- `ALLOWED_TELEGRAM_USER_ID`
- `WEATHER_LOCATION` (defaults to Wilmington, Delaware)

Never commit `.env` to Git.

Run the bot from the project root:

```bash
python -m src.bot
```

Then send `/weather` to your bot in Telegram.

## 3. How the weather report works

- Open-Meteo geocodes `WEATHER_LOCATION` to coordinates.
- It requests current conditions plus hourly forecast values.
- Units are Fahrenheit, mph, and inches.
- “In about 1 hour” means the next hourly forecast point after the current time. Hourly forecast resolution is one hour, so this is an approximation, not a minute-by-minute prediction.

## 4. Deploy to the HP later

Once it works on your Mac, push the project to a **private** Git repository. On the HP, clone it, create a separate `.env`, install the requirements in a virtual environment, and run it under systemd.

Keep the Mac and HP `.env` files separate. Do not copy API tokens into source files or Git.

## Security notes

- Only the Telegram numeric user ID in `ALLOWED_TELEGRAM_USER_ID` is allowed to use commands.
- The bot uses Telegram long polling, so you do not need to open a port on your router.
- This version has no shell-execution feature and no AI integration.
