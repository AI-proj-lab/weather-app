"""
weather_client.py
-----------------
Handles all API communication:
  - Geocoding: converts city name → (latitude, longitude) via Open-Meteo Geocoding API
  - Weather:   fetches current weather data from Open-Meteo using coordinates
"""

import requests
from typing import Optional
from src.models.weather import WeatherData, DailyForecast

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Weather variables requested from the Open-Meteo forecast API
_CURRENT_VARIABLES = [
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "wind_speed_10m",
    "wind_direction_10m",
    "weather_code",
    "is_day",
]

_DAILY_VARIABLES = [
    "weather_code",
    "temperature_2m_max",
    "temperature_2m_min",
]


def get_coordinates(city_name: str) -> Optional[tuple[float, float, str]]:
    """
    Resolve a city name into geographic coordinates.

    This function calls the Open-Meteo Geocoding API and returns the first
    matching result as latitude, longitude, and a human-readable city label.

    Args:
        city_name (str): City name provided by the user.

    Returns:
        Optional[tuple[float, float, str]]:
            - A tuple `(latitude, longitude, resolved_city_name)` when a match
              is found.
            - `None` if the request fails, no results are returned, or expected
              fields are missing.

    Example:
        >>> result = get_coordinates("Naples")
        >>> if result:
        ...     lat, lon, city = result
        ...     print(city, lat, lon)
        ... else:
        ...     print("City not found")
    """
    try:
        response = requests.get(
            GEOCODING_URL,
            params={"name": city_name, "count": 1, "language": "en", "format": "json"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        results = data.get("results")
        if not results:
            return None

        first = results[0]
        latitude: float = first["latitude"]
        longitude: float = first["longitude"]

        # Build a human-readable resolved name: "City, Country"
        name: str = first.get("name", city_name)
        country: str = first.get("country", "")
        resolved_name = f"{name}, {country}" if country else name

        return latitude, longitude, resolved_name

    except (requests.RequestException, KeyError, ValueError):
        return None


def get_weather(latitude: float, longitude: float) -> Optional[WeatherData]:
    """
    Retrieve current weather conditions for a geographic location.

    This function calls the Open-Meteo Forecast API using latitude and longitude,
    parses the `current` payload, and maps it to a `WeatherData` object used by
    the application UI.

    Args:
        latitude (float): Geographic latitude of the target location.
        longitude (float): Geographic longitude of the target location.

    Returns:
        Optional[WeatherData]:
            - A populated `WeatherData` instance when the API response is valid.
            - `None` if the request fails, the payload is malformed, or required
              fields are missing.

    Example:
        >>> weather = get_weather(40.8518, 14.2681)
        >>> if weather:
        ...     print(weather.temperature)
        ... else:
        ...     print("Unable to fetch weather data")
    """
    try:
        response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": ",".join(_CURRENT_VARIABLES),
                "daily": ",".join(_DAILY_VARIABLES),
                "forecast_days": 4,
                "wind_speed_unit": "kmh",
                "timezone": "auto",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        current = data.get("current", {})
        daily = data.get("daily", {})

        dates = daily.get("time", [])
        daily_codes = daily.get("weather_code", [])
        daily_max = daily.get("temperature_2m_max", [])
        daily_min = daily.get("temperature_2m_min", [])

        daily_forecast: list[DailyForecast] = []
        max_entries = min(4, len(dates), len(daily_codes), len(daily_max), len(daily_min))
        for index in range(1, max_entries):
            daily_forecast.append(
                DailyForecast(
                    date=str(dates[index]),
                    weather_code=int(daily_codes[index]),
                    temperature_max=float(daily_max[index]),
                    temperature_min=float(daily_min[index]),
                )
            )

        return WeatherData(
            city="",  # filled in by main.py after geocoding
            temperature=float(current["temperature_2m"]),
            apparent_temperature=float(current["apparent_temperature"]),
            humidity=int(current["relative_humidity_2m"]),
            wind_speed=float(current["wind_speed_10m"]),
            wind_direction=int(current["wind_direction_10m"]),
            weather_code=int(current["weather_code"]),
            is_day=bool(current["is_day"]),
            local_time=current.get("time"),
            timezone=data.get("timezone"),
            daily_forecast=daily_forecast,
        )

    except (requests.RequestException, KeyError, ValueError, TypeError):
        return None
