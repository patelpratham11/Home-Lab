# Kindle Dashboard

A lightweight dashboard for an old Kindle running KOReader.

## Features

- Open-Meteo weather
- CPU, RAM, disk, temperature, and uptime monitoring
- Pi-hole v6 statistics
- Persistent Pomodoro timer
- 800x600 landscape PNG rendering
- FastAPI endpoints for remote timer control

## Setup

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Create configuration:

    cp .env.example .env

Edit `.env` and configure:
- DASHBOARD_API_TOKEN
- WEATHER_LOCATION
- PIHOLE_URL
- PIHOLE_PASSWORD

## Run

    python -m app.main

The API will be available at:

    http://localhost:8000

The dashboard image will be available at:

    http://localhost:8000/dashboard.png

API documentation:

    http://localhost:8000/docs

## Pomodoro API

All timer-changing requests require the X-API-Token header.

Check status:

    GET /api/pomodoro/status

Start:

    POST /api/pomodoro/start

Pause:

    POST /api/pomodoro/pause

Reset:

    POST /api/pomodoro/reset

Switch between focus and break:

    POST /api/pomodoro/switch

Example:

    curl -X POST http://localhost:8000/api/pomodoro/start \
      -H "X-API-Token: YOUR_TOKEN"

## Data storage

Pomodoro state is stored in:

    data/pomodoro.json

Generated dashboard image:

    output/dashboard.png

## Refresh intervals

Weather: 15 minutes
Server stats: 5 minutes
Pi-hole: 5 minutes
Dashboard image: 60 seconds