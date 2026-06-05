from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import requests


@dataclass
class WeatherInfo:
    weather: Optional[str] = None
    temperature_c: Optional[float] = None
    precipitation_mm: Optional[float] = None


WEATHER_CODE_MAP = {
    0: "Clear",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Cloudy",
    45: "Fog",
    48: "Fog",
    51: "Drizzle",
    53: "Drizzle",
    55: "Drizzle",
    61: "Rain",
    63: "Rain",
    65: "Heavy Rain",
    71: "Snow",
    73: "Snow",
    75: "Heavy Snow",
    80: "Rain Showers",
    81: "Rain Showers",
    82: "Heavy Rain Showers",
    95: "Thunderstorm",
}


def fetch_weather_by_datetime(target_datetime: datetime, latitude: float, longitude: float) -> WeatherInfo:
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": target_datetime.date().isoformat(),
        "end_date": target_datetime.date().isoformat(),
        "hourly": "weathercode,temperature_2m,precipitation",
        "timezone": "auto",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json().get("hourly", {})
    except requests.RequestException:
        return WeatherInfo()

    times = payload.get("time", [])
    codes = payload.get("weathercode", [])
    temps = payload.get("temperature_2m", [])
    rains = payload.get("precipitation", [])

    if not times:
        return WeatherInfo()

    target_hour = target_datetime.replace(minute=0, second=0, microsecond=0)
    target_hour_iso = target_hour.isoformat(timespec="minutes")

    try:
        index = times.index(target_hour_iso)
    except ValueError:
        return WeatherInfo()

    code = codes[index] if index < len(codes) else None
    temperature = temps[index] if index < len(temps) else None
    precipitation = rains[index] if index < len(rains) else None

    return WeatherInfo(
        weather=WEATHER_CODE_MAP.get(code, "Unknown") if code is not None else None,
        temperature_c=temperature,
        precipitation_mm=precipitation,
    )
