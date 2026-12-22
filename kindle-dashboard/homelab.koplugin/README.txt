HOMELAB DASHBOARD FOR KOREADER

Install:
1. Copy the entire homelab.koplugin folder into:
   <Kindle storage>/koreader/plugins/
2. Safely eject the Kindle.
3. Restart KOReader (exit KOReader fully, then launch it again).
4. Open the KOReader menu > Tools > Homelab dashboard.

Controls:
- Tap the dashboard to fetch the latest PNG immediately.
- Long-press anywhere to close the dashboard and stop automatic refresh.
- Automatic refresh interval: 60 seconds.

Server URL is configured at the top of main.lua:
http://10.0.0.74:8000/dashboard.png

The plugin stores the last downloaded image in KOReader's data directory.
If the server or Wi-Fi is temporarily unavailable, the previous image remains available.

Orientation:
Set KOReader to landscape before starting the dashboard. The plugin fills the current screen dimensions; it does not force device rotation.
