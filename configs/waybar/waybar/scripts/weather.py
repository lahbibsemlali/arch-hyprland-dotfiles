#!/usr/bin/env python3
"""Waybar JSON weather, with bounded requests and a daily location cache."""
import html
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

# Open-Meteo geocoding / GeoNames city centres; no location API call is needed.
CITIES = {
    "Benguerir": (32.24088, -7.95397),
    "Casablanca": (33.58831, -7.61138),
    "Agadir": (30.42018, -9.59815),
}


def city_state():
    return Path(os.getenv("XDG_STATE_HOME", Path.home() / ".local/state")) / "waybar/weather-city"


def select_city():
    result = subprocess.run(["wofi", "--dmenu", "--prompt", "Weather city", "--width", "420", "--height", "240"],
                            input="\n".join([*CITIES, "Automatic (IP)"]), text=True, capture_output=True)
    city = result.stdout.strip()
    if result.returncode or city not in [*CITIES, "Automatic (IP)"]:
        return
    state = city_state()
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(city + "\n")
    subprocess.run(["pkill", "-RTMIN+8", "-u", str(os.getuid()), "-x", "waybar"], check=False)

# Weather condition codes mapped to icons and descriptions
WEATHER_CODES = {
    0: ("Clear", "󰖙"),
    1: ("Mostly Clear", "󰖙"),
    2: ("Partly Cloudy", ""),
    3: ("Overcast", ""),
    45: ("Fog", "󰖔"),
    48: ("Rime Fog", "󰖔"),
    51: ("Light Drizzle", ""),
    53: ("Drizzle", ""),
    55: ("Dense Drizzle", ""),
    56: ("Freezing Drizzle", ""),
    57: ("Freezing Drizzle", ""),
    61: ("Light Rain", ""),
    63: ("Rain", ""),
    65: ("Dense Rain", ""),
    66: ("Freezing Rain", ""),
    67: ("Freezing Rain", ""),
    71: ("Light Snow", ""),
    73: ("Snow", ""),
    75: ("Dense Snow", ""),
    77: ("Snow Grains", ""),
    80: ("Light Showers", ""),
    81: ("Showers", ""),
    82: ("Violent Showers", ""),
    85: ("Snow Showers", ""),
    86: ("Dense Snow Showers", ""),
    95: ("Thunderstorm", ""),
    96: ("Thunderstorm w/ Hail", ""),
    99: ("Severe Thunderstorm", ""),
}

def fetch(url):
    with urlopen(url, timeout=8) as response:
        return json.load(response)


def get_location():
    lat, lon = os.getenv("WEATHER_LATITUDE"), os.getenv("WEATHER_LONGITUDE")
    if lat and lon:
        return float(lat), float(lon), os.getenv("WEATHER_CITY", "Local weather")
    try:
        city = city_state().read_text().strip()
    except OSError:
        city = "Benguerir"
    city = os.getenv("WEATHER_CITY", city)
    if city in CITIES:
        return *CITIES[city], city
    if city != "Automatic (IP)":
        raise ValueError("Unknown city; click weather to choose a city")
    cache = Path(os.getenv("XDG_CACHE_HOME", Path.home() / ".cache")) / "waybar/location.json"
    try:
        data = json.loads(cache.read_text())
        if time.time() - data["timestamp"] < 3600:
            return data["latitude"], data["longitude"], data["city"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    data = fetch("https://ipapi.co/json/")
    location = float(data["latitude"]), float(data["longitude"]), data.get("city", "Local weather")
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(dict(zip(("latitude", "longitude", "city"), location), timestamp=time.time())))
    except OSError:
        pass  # A read-only cache must not prevent displaying the weather.
    return location


def get_weather(lat, lon):
    params = {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
        "hourly": "precipitation_probability", "timezone": "auto", "forecast_days": 2,
    }
    return fetch("https://api.open-meteo.com/v1/forecast?" + urlencode(params))


def format_weather(data, city):
    current = data["current"]
    temp = round(float(current["temperature_2m"]))
    desc, icon = WEATHER_CODES.get(current["weather_code"], ("Unknown", "󰖂"))
    # Compare API-local timestamps, not the machine's zone or midnight's index 0.
    now = current["time"]
    hourly = data.get("hourly", {})
    forecast = next((p for t, p in zip(hourly.get("time", []), hourly.get("precipitation_probability", [])) if t > now), None)
    tooltip = (f"<b>{html.escape(str(city))}</b>\n{desc} · {temp}°C\n"
               f"Feels like {current.get('apparent_temperature', '?')}°C\n"
               f"Humidity {current.get('relative_humidity_2m', '?')}% · Wind {current.get('wind_speed_10m', '?')} km/h")
    if forecast is not None:
        tooltip += f"\nNext hour rain probability: {forecast}%"
    return {"text": f"{city}  {icon} {temp}°", "alt": desc, "tooltip": tooltip + "\nClick to change city", "class": "weather"}


def main():
    try:
        lat, lon, city = get_location()
        output = format_weather(get_weather(lat, lon), city)
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        output = {"text": "󰖐 —", "tooltip": "Weather unavailable; retrying in 10 minutes", "class": "unavailable"}
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    if "--select" in sys.argv:
        select_city()
    else:
        main()
