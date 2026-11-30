"""Live weather tool backed by Open-Meteo, with an injectable HTTP client."""

from __future__ import annotations

import requests
from langchain_core.tools import tool

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
HTTP_TIMEOUT_SECONDS = 10

ERROR_INVALID_INPUT = "error: invalid input"
ERROR_CITY_NOT_FOUND = "error: city not found"
ERROR_TIMEOUT = "error: timeout"
ERROR_BAD_RESPONSE = "error: bad response"


def _fetch_json(client, url, params):
    """Return (payload, None) or (None, error string) for one HTTP JSON request."""
    try:
        response = client.get(url, params=params, timeout=HTTP_TIMEOUT_SECONDS)
    except requests.exceptions.Timeout:
        return None, ERROR_TIMEOUT
    except requests.exceptions.RequestException:
        return None, ERROR_BAD_RESPONSE
    if getattr(response, "status_code", None) != 200:
        return None, f"error: http error {getattr(response, 'status_code', 0)}"
    try:
        payload = response.json()
    except ValueError:
        return None, ERROR_BAD_RESPONSE
    if not isinstance(payload, dict):
        return None, ERROR_BAD_RESPONSE
    return payload, None


def get_weather(city, client=None):
    """Return current weather for a city string using at most two Open-Meteo requests."""
    cleaned_city = str(city).strip()
    if len(cleaned_city) < 2:
        return ERROR_INVALID_INPUT
    http_client = requests if client is None else client

    geo, error = _fetch_json(
        http_client,
        GEOCODE_URL,
        {"name": cleaned_city, "count": 1, "format": "json"},
    )
    if error:
        return error
    results = geo.get("results")
    if not isinstance(results, list) or not results:
        return ERROR_CITY_NOT_FOUND
    place = results[0]
    if not isinstance(place, dict):
        return ERROR_BAD_RESPONSE
    latitude = place.get("latitude")
    longitude = place.get("longitude")
    country = place.get("country")
    if latitude is None or longitude is None or not isinstance(country, str):
        return ERROR_BAD_RESPONSE

    weather, error = _fetch_json(
        http_client,
        WEATHER_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m",
            "timezone": "UTC",
        },
    )
    if error:
        return error
    current = weather.get("current")
    if not isinstance(current, dict):
        return ERROR_BAD_RESPONSE
    temperature = current.get("temperature_2m")
    wind_speed = current.get("wind_speed_10m")
    when = current.get("time")
    if temperature is None or wind_speed is None or not isinstance(when, str):
        return ERROR_BAD_RESPONSE
    return f"{cleaned_city}, {country}: {temperature}C, wind {wind_speed} km/h at {when}"


@tool
def get_current_weather(city):
    """Return the current temperature and wind for a city name from Open-Meteo."""
    return get_weather(city)


LIVE_TOOLS = [get_current_weather]
