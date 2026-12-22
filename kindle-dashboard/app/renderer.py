
from datetime import datetime, timezone
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

from app.config import OUTPUT_DIR


# =========================================================
# DISPLAY CONFIGURATION
# =========================================================

WIDTH = 800
HEIGHT = 600

BACKGROUND = "#F4F2ED"
BLACK = "#171717"
DARK_GREY = "#555555"
MID_GREY = "#999999"
LIGHT_GREY = "#D8D8D8"
WHITE = "#FFFFFF"

MARGIN = 14

OUTPUT_FILE = OUTPUT_DIR / "dashboard.png"


# =========================================================
# FONTS
# =========================================================

from pathlib import Path

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

def load_font(size, bold=False):
    font_paths = [
        FONT_DIR / (
            "Oxanium-Medium.ttf" if bold else "Oxanium-Light.ttf"
        ),
        Path(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
            if bold else
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
        ),
    ]

    for path in font_paths:
        if path.exists():
            return ImageFont.truetype(str(path), size)

    return ImageFont.load_default()


FONT_BODY = load_font(14)
FONT_BODY_BOLD = load_font(14, True)
FONT_MEDIUM = load_font(18)
FONT_MEDIUM_BOLD = load_font(18, True)
FONT_TITLE = load_font(21, True)
FONT_LARGE = load_font(37, True)
FONT_TEMPERATURE = load_font(54, True)
FONT_SYMBOL = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    14,
)



# =========================================================
# DRAWING HELPERS
# =========================================================

def draw_card(draw, box, radius=12):
    draw.rounded_rectangle(
        box,
        radius=radius,
        outline=BLACK,
        fill=BACKGROUND,
        width=2,
    )


def draw_text(
    draw,
    position,
    text,
    font=FONT_BODY,
    fill=BLACK,
    anchor=None,
):
    draw.text(
        position,
        str(text),
        font=font,
        fill=fill,
        anchor=anchor,
    )


def draw_divider(draw, x1, y1, x2, y2):
    draw.line(
        (x1, y1, x2, y2),
        fill=LIGHT_GREY,
        width=2,
    )


def safe_number(value, default=0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def display_value(value, suffix=""):
    if value is None or value == "--":
        return "--"

    return f"{value}{suffix}"


def fit_text(draw, text, font, max_width):
    """Shorten text so it fits inside a card."""

    original = str(text)
    shortened = original

    while (
        shortened
        and draw.textbbox((0, 0), shortened, font=font)[2] > max_width
    ):
        shortened = shortened[:-1]

    if shortened != original:
        shortened = shortened.rstrip() + "…"

    return shortened


# =========================================================
# PI-HOLE HEADER STATUS
# =========================================================

def draw_pihole_status(draw, pihole):
    status = str(
        pihole.get("status", "UNKNOWN")
    ).upper()

    if status in ("ENABLED", "ACTIVE", "ON", "TRUE"):
        label = "ACTIVE"
        symbol = "#"
    elif status in ("DISABLED", "INACTIVE", "OFF", "FALSE"):
        label = "INACTIVE"
        symbol = "!"
    else:
        label = "UNKNOWN"
        symbol = "?"

    x = 645
    y = 20

    points = [
        (x + 15, y),
        (x + 30, y + 5),
        (x + 28, y + 22),
        (x + 15, y + 32),
        (x + 2, y + 22),
        (x, y + 5),
    ]

    draw.polygon(points, fill=BLACK)

    draw_text(
        draw,
        (x + 15, y + 15),
        symbol,
        FONT_BODY_BOLD,
        fill=WHITE,
        anchor="mm",
    )

    draw_text(
        draw,
        (x + 39, y + 7),
        "PI-HOLE",
        FONT_BODY,
        fill=DARK_GREY,
    )

    draw_text(
        draw,
        (x + 39, y + 19),
        label,
        FONT_BODY_BOLD,
    )


# =========================================================
# WEATHER
# =========================================================

def draw_weather(draw, weather, box):
    x1, y1, x2, y2 = box

    draw_card(draw, box)

    location = weather.get("location", "Unknown location")
    temperature = weather.get("temperature", "--")
    feels_like = weather.get("feels_like", "--")
    condition = weather.get("condition", "Loading")
    wind = weather.get("wind", "--")
    precipitation = weather.get("precipitation", "--")
    next_hour = weather.get("next_hour", "--")

    # Main temperature
    draw_text(
        draw,
        (x1 + 24, y1 + 25),
        display_value(temperature, "°F"),
        FONT_TEMPERATURE,
    )

    draw_text(
        draw,
        (x1 + 28, y1 + 91),
        fit_text(draw, condition, FONT_MEDIUM_BOLD, 260),
        FONT_MEDIUM_BOLD,
    )

    draw_text(
        draw,
        (x1 + 28, y1 + 119),
        fit_text(draw, location, FONT_BODY, 270),
        FONT_BODY,
        fill=DARK_GREY,
    )

        # Divider moved left to give weather details more room
    draw_divider(
        draw,
        x1 + 250,
        y1 + 20,
        x1 + 250,
        y2 - 20,
    )

    # Weather details: labels and values on the same line
    details = [
        ("FEELS LIKE", display_value(feels_like, "°F")),
        ("WIND", display_value(wind, " mph")),
        ("NEXT HOUR", display_value(next_hour)),
        ("PRECIPITATION", display_value(precipitation)),
    ]

    for index, (label, value) in enumerate(details):
        dy = y1 + 27 + index * 45

        draw_text(
            draw,
            (x1 + 265, dy),
            label,
            FONT_BODY_BOLD,
            fill=BLACK,
            anchor="lm",
        )

        draw_text(
            draw,
            (x2 - 14, dy),
            fit_text(draw, value, FONT_MEDIUM, 115),
            FONT_MEDIUM_BOLD,
            anchor="rm",
        )


# =========================================================
# STOCKS
# =========================================================

def draw_stocks(draw, stocks, box):
    x1, y1, x2, y2 = box

    draw_card(draw, box)

    draw_text(
        draw,
        (x1 + 18, y1 + 14),
        "STOCKS",
        FONT_TITLE,
    )

    draw_divider(
        draw,
        x1 + 18,
        y1 + 47,
        x2 - 18,
        y1 + 47,
    )

    defaults = [
        {"name": "S&P 500", "price": "--", "change": None, "history": []},
        {"name": "NASDAQ", "price": "--", "change": None, "history": []},
        {"name": "DOW JONES", "price": "--", "change": None, "history": []},
    ]

    if not stocks:
        stocks = defaults

    col_width = (x2 - x1 - 30) / 3

    for index, stock in enumerate(stocks[:3]):
        cx = x1 + 15 + col_width * index + col_width / 2

        if index > 0:
            divider_x = x1 + 15 + col_width * index

            draw_divider(
                draw,
                divider_x,
                y1 + 61,
                divider_x,
                y2 - 35,
            )

        name = stock.get("name", stock.get("symbol", "Market"))
        price = stock.get("price", "--")
        change = stock.get("change")

        draw_text(
            draw,
            (cx, y1 + 78),
            fit_text(draw, name, FONT_BODY, col_width - 8),
            FONT_BODY,
            anchor="mm",
        )

        if price is not None:
            price_text = f"{safe_number(price):,.2f}"
        else:
            price_text = "--"

        draw_text(
            draw,
            (cx, y1 + 117),
            price_text,
            FONT_MEDIUM_BOLD,
            anchor="mm",
        )

        if change is None:
            draw_text(
                draw, (cx, y1 + 153),
                "--", FONT_BODY_BOLD, anchor="mm",
            )
        else:
            change_value = safe_number(change)
            arrow = "▲" if change_value >= 0 else "▼"
            percentage = f"{change_value:+.2f}%"

            arrow_width = draw.textlength(arrow, font=FONT_SYMBOL)
            text_width = draw.textlength(percentage, font=FONT_BODY_BOLD)
            gap = 5

            total_width = arrow_width + gap + text_width
            start_x = cx - total_width / 2

            draw_text(
                draw,
                (start_x, y1 + 153),
                arrow,
                FONT_SYMBOL,
            )

            draw_text(
                draw,
                (start_x + arrow_width + gap, y1 + 153),
                percentage,
                FONT_BODY_BOLD,
            )

        # -----------------------------------------
        # Three-trading-day sparkline
        # -----------------------------------------

        history = stock.get("history", [])

        if len(history) >= 2:
            values = [
                safe_number(value)
                for value in history[-5:]
            ]

            chart_width = col_width - 28
            chart_height = 34

            chart_left = cx - chart_width / 2
            chart_top = y1 + 185
            chart_bottom = chart_top + chart_height

            minimum = min(values)
            maximum = max(values)
            spread = maximum - minimum

            if spread == 0:
                spread = 1

            points = []

            for i, value in enumerate(values):
                px = chart_left + (
                    i * chart_width / (len(values) - 1)
                )

                py = chart_bottom - (
                    (value - minimum) / spread
                ) * chart_height

                points.append((int(px), int(py)))

            # Draw the sparkline
            draw.line(
                points,
                fill=BLACK,
                width=2,
            )

            # Small endpoint markers
            for px, py in points:
                draw.ellipse(
                    (px - 2, py - 2, px + 2, py + 2),
                    fill=BLACK,
                )

    draw_text(
        draw,
        (x1 + 18, y2 - 12),
        "Last Updated: " + datetime.now().strftime("%b %d, %Y %I:%M %p").lstrip("0"),
        FONT_BODY,
        anchor="ls",
    )
# =========================================================
# HOMELAB GAUGES
# =========================================================

def draw_gauge(
    draw,
    center_x,
    center_y,
    radius,
    percentage,
    label,
    detail=None,
):
    percentage = max(
        0,
        min(100, safe_number(percentage)),
    )

    bbox = (
        center_x - radius,
        center_y - radius,
        center_x + radius,
        center_y + radius,
    )

    draw.arc(
        bbox,
        start=180,
        end=360,
        fill=LIGHT_GREY,
        width=8,
    )

    if percentage > 0:
        draw.arc(
            bbox,
            start=180,
            end=180 + (180 * percentage / 100),
            fill=BLACK,
            width=8,
        )

    draw_text(
        draw,
        (center_x, center_y - 8),
        f"{percentage:.0f}%",
        FONT_MEDIUM_BOLD,
        anchor="mm",
    )

    draw_text(
        draw,
        (center_x, center_y + 27),
        label,
        FONT_BODY_BOLD,
        anchor="mm",
    )

    if detail:
        draw_text(
            draw,
            (center_x, center_y + 49),
            detail,
            FONT_BODY,
            fill=DARK_GREY,
            anchor="mm",
        )


def draw_homelab(draw, server, box):
    x1, y1, x2, y2 = box

    draw_card(draw, box)

    draw_text(
        draw,
        (x1 + 20, y1 + 14),
        "HOMELAB HEALTH",
        FONT_TITLE,
    )

    draw_divider(
        draw,
        x1 + 18,
        y1 + 47,
        x2 - 18,
        y1 + 47,
    )

    cpu = server.get("cpu", 0)
    ram = server.get("ram", 0)
    disk = server.get("disk", 0)

    ram_used = server.get("ram_used")
    ram_total = server.get("ram_total")

    disk_used = server.get("disk_used")
    disk_total = server.get("disk_total")

    temperature = server.get("temperature")

    ram_detail = None
    if ram_used is not None and ram_total is not None:
        ram_detail = f"{ram_used:.1f}/{ram_total:.1f} GB"

    disk_detail = None
    if disk_used is not None and disk_total is not None:
        disk_detail = f"{disk_used:.0f}/{disk_total:.0f} GB"

    gauge_y = y1 + 112
    radius = 36

    draw_gauge(
        draw, x1 + 72, gauge_y, radius, cpu, "CPU"
    )

    draw_gauge(
        draw, x1 + 218, gauge_y, radius, ram, "RAM", ram_detail
    )

    draw_gauge(
        draw, x1 + 364, gauge_y, radius, disk, "DISK", disk_detail
    )

    temp_text = (
        f"{temperature:.1f}°C"
        if temperature is not None
        else "Unavailable"
    )

    draw_text(
        draw,
        (x1 + 20, y2 - 23),
        f"CPU TEMPERATURE: {temp_text}",
        FONT_MEDIUM,
    )


# =========================================================
# EARTH / SUN CALCULATIONS
# =========================================================

def get_solar_position(now=None):
    """
    Approximate the subsolar point using UTC time.

    Returns:
        latitude: subsolar latitude in radians
        longitude: subsolar longitude in radians

    This is sufficient for a visual day/night globe.
    """

    now = now or datetime.now(timezone.utc)

    day_of_year = now.timetuple().tm_yday

    # Approximate solar declination
    declination = math.radians(23.44) * math.sin(
        2 * math.pi * (day_of_year - 80) / 365.2422
    )

    utc_hour = (
        now.hour
        + now.minute / 60
        + now.second / 3600
    )

    # Subsolar longitude: noon is approximately 0 degrees
    longitude_degrees = (12 - utc_hour) * 15

    longitude_degrees = (
        (longitude_degrees + 180) % 360
    ) - 180

    return (
        declination,
        math.radians(longitude_degrees),
    )


def get_season(now=None):
    """Return the approximate Northern Hemisphere season."""

    now = now or datetime.now(timezone.utc)

    month_day = (now.month, now.day)

    if (3, 20) <= month_day < (6, 21):
        return "SPRING"

    if (6, 21) <= month_day < (9, 22):
        return "SUMMER"

    if (9, 22) <= month_day < (12, 21):
        return "AUTUMN"

    return "WINTER"


# =========================================================
# EARTH GLOBE
# =========================================================

def draw_earth_globe(draw, center_x, center_y, radius, now=None):
    """
    Draw an orthographic Earth globe.

    Light pixels = daytime
    Dark pixels = nighttime

    The terminator is calculated from the Sun's approximate
    current position. No external images or API calls needed.
    """

    now = now or datetime.now(timezone.utc)

    subsolar_lat, subsolar_lon = get_solar_position(now)

    # Center the globe over North America.
    center_lat = math.radians(35)
    center_lon = math.radians(-100)

    sin_center_lat = math.sin(center_lat)
    cos_center_lat = math.cos(center_lat)

    sin_sun_lat = math.sin(subsolar_lat)
    cos_sun_lat = math.cos(subsolar_lat)

    sin_sun_lon = math.sin(subsolar_lon)
    cos_sun_lon = math.cos(subsolar_lon)

    sun_x = cos_sun_lat * cos_sun_lon
    sun_y = cos_sun_lat * sin_sun_lon
    sun_z = sin_sun_lat

    # Orthographic projection basis vectors
    center_vector = (
        cos_center_lat * math.cos(center_lon),
        cos_center_lat * math.sin(center_lon),
        sin_center_lat,
    )

    east_vector = (
        -math.sin(center_lon),
        math.cos(center_lon),
        0,
    )

    north_vector = (
        -sin_center_lat * math.cos(center_lon),
        -sin_center_lat * math.sin(center_lon),
        cos_center_lat,
    )

    # Draw dark sphere first
    draw.ellipse(
        (
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
        ),
        fill="#555555",
        outline=BLACK,
        width=2,
    )

    # Calculate which visible globe pixels are illuminated
    pixels = draw._image.load()

    for py in range(-radius, radius + 1):
        for px in range(-radius, radius + 1):

            nx = px / radius
            ny = -py / radius

            rho_squared = nx * nx + ny * ny

            if rho_squared > 1:
                continue

            nz = math.sqrt(1 - rho_squared)

            # Convert projected coordinates to a 3D point
            point_x = (
                nz * center_vector[0]
                + nx * east_vector[0]
                + ny * north_vector[0]
            )

            point_y = (
                nz * center_vector[1]
                + nx * east_vector[1]
                + ny * north_vector[1]
            )

            point_z = (
                nz * center_vector[2]
                + nx * east_vector[2]
                + ny * north_vector[2]
            )

            # Dot product with the Sun direction
            illumination = (
                point_x * sun_x
                + point_y * sun_y
                + point_z * sun_z
            )

            pixel_x = center_x + px
            pixel_y = center_y + py

            if illumination >= 0:
                pixels[pixel_x, pixel_y] = (225, 223, 215)
            else:
                pixels[pixel_x, pixel_y] = (75, 75, 75)

    # Projection helper for latitude / longitude grid
    def project(latitude, longitude):
        lat = math.radians(latitude)
        lon = math.radians(longitude)

        delta_lon = lon - center_lon

        x = math.cos(lat) * math.sin(delta_lon)

        y = (
            cos_center_lat * math.sin(lat)
            - sin_center_lat * math.cos(lat) * math.cos(delta_lon)
        )

        visible = (
            sin_center_lat * math.sin(lat)
            + cos_center_lat * math.cos(lat) * math.cos(delta_lon)
        )

        if visible < 0:
            return None

        return (
            center_x + int(x * radius),
            center_y - int(y * radius),
        )

    # Latitude lines
    for latitude in (-60, -30, 0, 30, 60):
        previous = None

        for longitude in range(-180, 181, 3):
            point = project(latitude, longitude)

            if point is None:
                previous = None
                continue

            if previous is not None:
                draw.line(
                    (previous, point),
                    fill="#999999",
                    width=1,
                )

            previous = point

    # Longitude lines
    for longitude in range(-150, 181, 30):
        previous = None

        for latitude in range(-90, 91, 3):
            point = project(latitude, longitude)

            if point is None:
                previous = None
                continue

            if previous is not None:
                draw.line(
                    (previous, point),
                    fill="#999999",
                    width=1,
                )

            previous = point

    # Downingtown, PA marker
    downingtown = project(40.0065, -75.7033)

    if downingtown:
        lat = math.radians(40.0065)
        lon = math.radians(-75.7033)

        illumination = (
            math.sin(lat) * sun_z
            + math.cos(lat) * math.cos(lon) * sun_x
            + math.cos(lat) * math.sin(lon) * sun_y
        )

        marker_color = "#111111" if illumination >= 0 else "#eeeeee"

        marker_x, marker_y = downingtown

        # Draw a larger filled Downingtown marker
        marker_radius = 4

        draw.ellipse(
            (
                marker_x - marker_radius,
                marker_y - marker_radius,
                marker_x + marker_radius,
                marker_y + marker_radius,
            ),
            fill=marker_color,
        )
    # Globe outline
    draw.ellipse(
        (
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
        ),
        outline=BLACK,
        width=2,
    )


# =========================================================
# EARTH & SPACE CARD
# =========================================================

# =========================================================
# MOON PHASE
# =========================================================

MOON_CYCLE_DAYS = 29.530588853

# Known approximate new moon: January 6, 2000, 18:14 UTC
KNOWN_NEW_MOON = datetime(
    2000, 1, 6, 18, 14,
    tzinfo=timezone.utc,
)


def get_moon_phase(now=None):
    """Calculate the current approximate lunar phase."""

    now = now or datetime.now(timezone.utc)

    elapsed_days = (
        now - KNOWN_NEW_MOON
    ).total_seconds() / 86400

    age = elapsed_days % MOON_CYCLE_DAYS
    fraction = age / MOON_CYCLE_DAYS

    illumination = (
        1 - math.cos(2 * math.pi * fraction)
    ) / 2

    if fraction < 0.035 or fraction >= 0.965:
        name = "NEW MOON"
    elif fraction < 0.215:
        name = "WAXING CRESCENT"
    elif fraction < 0.285:
        name = "FIRST QUARTER"
    elif fraction < 0.465:
        name = "WAXING GIBBOUS"
    elif fraction < 0.535:
        name = "FULL MOON"
    elif fraction < 0.715:
        name = "WANING GIBBOUS"
    elif fraction < 0.785:
        name = "LAST QUARTER"
    else:
        name = "WANING CRESCENT"

    return {
        "name": name,
        "illumination": round(illumination * 100),
        "age": age,
        "fraction": fraction,
    }


def draw_moon(draw, center_x, center_y, radius, phase):
    """
    Draw a small illuminated moon.

    The bright side changes between waxing and waning phases.
    """

    fraction = phase["fraction"]

    # New moon: sun is behind the visible lunar surface.
    # Full moon: sun faces the visible lunar surface.
    sun_angle = math.pi - (2 * math.pi * fraction)

    sun_x = math.sin(sun_angle)
    sun_z = math.cos(sun_angle)

    # Draw the dark lunar disc.
    draw.ellipse(
        (
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
        ),
        fill="#555555",
        outline=BLACK,
        width=1,
    )

    pixels = draw._image.load()

    for py in range(-radius, radius + 1):
        for px in range(-radius, radius + 1):

            x = px / radius
            y = py / radius

            distance_squared = x * x + y * y

            if distance_squared > 1:
                continue

            z = math.sqrt(1 - distance_squared)

            illumination = x * sun_x + z * sun_z

            if illumination >= 0:
                pixels[center_x + px, center_y + py] = (
                    225, 223, 215
                )

    draw.ellipse(
        (
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
        ),
        outline=BLACK,
        width=1,
    )



def draw_quick_info(draw, server, quick_info, box):
    x1, y1, x2, y2 = box

    draw_card(draw, box)

    draw_text(
        draw,
        (x1 + 18, y1 + 14),
        "EARTH & SPACE",
        FONT_TITLE,
    )

    draw_divider(
        draw,
        x1 + 18,
        y1 + 47,
        x2 - 18,
        y1 + 47,
    )

    now = datetime.now(timezone.utc)

    # -----------------------------------------------------
    # EARTH GLOBE
    # -----------------------------------------------------

    globe_center_x = x1 + 76
    globe_center_y = y1 + 137
    globe_radius = 61

    draw_earth_globe(
        draw,
        globe_center_x,
        globe_center_y,
        globe_radius,
        now,
    )

    # -----------------------------------------------------
    # MOON PHASE
    # -----------------------------------------------------

    phase = get_moon_phase(now)

    moon_center_x = x1 + 202
    moon_center_y = y1 + 105

    draw_text(
        draw,
        (moon_center_x, y1 + 65),
        "MOON PHASE",
        FONT_BODY,
        fill=DARK_GREY,
        anchor="mm",
    )

    draw_moon(
        draw,
        moon_center_x,
        moon_center_y,
        23,
        phase,
    )

    draw_text(
        draw,
        (moon_center_x, y1 + 143),
        phase["name"],
        FONT_BODY,
        anchor="mm",
    )

    draw_text(
        draw,
        (moon_center_x, y1 + 161),
        f'{phase["illumination"]}% LIT',
        FONT_BODY_BOLD,
        anchor="mm",
    )

    # # -----------------------------------------------------
    # # DAY / NIGHT LEGEND
    # # -----------------------------------------------------

    # draw.ellipse(
    #     (x1 + 155, y1 + 188, x1 + 166, y1 + 199),
    #     fill="#555555",
    # )

    # draw_text(
    #     draw,
    #     (x1 + 173, y1 + 187),
    #     "NIGHT",
    #     FONT_BODY,
    #     fill=DARK_GREY,
    # )

    # draw.ellipse(
    #     (x1 + 220, y1 + 188, x1 + 231, y1 + 199),
    #     fill="#E1DFD7",
    #     outline=BLACK,
    #     width=1,
    # )

    # draw_text(
    #     draw,
    #     (x1 + 238, y1 + 187),
    #     "DAY",
    #     FONT_BODY,
    #     fill=DARK_GREY,
    # )

    # -----------------------------------------------------
    # SUNRISE / SUNSET / SEASON
    # -----------------------------------------------------

    draw_divider(
        draw,
        x1 + 18,
        y1 + 220,
        x2 - 18,
        y1 + 220,
    )

    sunrise = quick_info.get("sunrise", "--")
    sunset = quick_info.get("sunset", "--")
    season = quick_info.get("season", get_season(now))

    columns = [
        ("SUNRISE", sunrise),
        ("SUNSET", sunset),
        ("SEASON", season),
    ]

    col_width = (x2 - x1 - 36) / 3

    for index, (label, value) in enumerate(columns):
        cx = x1 + 18 + col_width * index + col_width / 2

        draw_text(
            draw,
            (cx, y1 + 239),
            label,
            FONT_BODY_BOLD,
            fill=BLACK,
            anchor="mm",
        )

        draw_text(
            draw,
            (cx, y1 + 263),
            value,
            FONT_BODY,
            anchor="mm",
        )


# =========================================================
# MAIN RENDER FUNCTION
# =========================================================

def render_dashboard(
    weather,
    server=None,
    pihole=None,
    stocks=None,
    quick_info=None,
    pomodoro=None,
    alerts=None, 
):
    """
    Render the 800x600 Kindle dashboard.

    Existing main.py arguments remain compatible.

    stocks:
        [
            {"name": "S&P 500", "price": "6,066",
             "change": 0.42},
            ...
        ]

    quick_info:
        {
            "sunrise": "7:15 AM",
            "sunset": "4:35 PM",
            "season": "WINTER"
        }
    """

    server = server or {}
    pihole = pihole or {}
    stocks = stocks or []
    quick_info = quick_info or {}

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        BACKGROUND,
    )

    draw = ImageDraw.Draw(image)

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    header_box = (MARGIN, 12, WIDTH - MARGIN, 65)

    draw_card(draw, header_box)

    today = datetime.now().astimezone().strftime("%A, %B %d, %Y").upper()

    draw_text(
        draw,
        (MARGIN + 20, 31),
        today,
        FONT_TITLE,
        fill=DARK_GREY,
    )

    draw_pihole_status(draw, pihole)

    # -----------------------------------------------------
    # TOP ROW
    # -----------------------------------------------------

    weather_box = (MARGIN, 77, 490, 280)
    homelab_box = (502, 77, WIDTH - MARGIN, 280)

    draw_weather(draw, weather, weather_box)
    draw_homelab(draw, server, homelab_box)

    # -----------------------------------------------------
    # BOTTOM ROW
    # -----------------------------------------------------

    stocks_box = (MARGIN, 292, 500, 586)
    earth_box = (512, 292, WIDTH - MARGIN, 586)

    draw_stocks(draw, stocks, stocks_box)
    draw_quick_info(draw, server, quick_info, earth_box)

    # -----------------------------------------------------
    # SAVE
    # -----------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    image.save(
        OUTPUT_FILE,
        format="PNG",
        optimize=True,
    )

    return OUTPUT_FILE
