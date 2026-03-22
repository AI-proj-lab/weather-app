"""
weather.py
----------
Defines the WeatherData dataclass used to store and pass
parsed weather information throughout the application.
"""

from dataclasses import dataclass, field
from typing import Optional


# WMO Weather interpretation codes → (description, emoji)
# Reference: https://open-meteo.com/en/docs#weathervariables
_WMO_DESCRIPTIONS: dict[int, tuple[str, str]] = {
    0:  ("Clear sky",                          "☀️"),
    1:  ("Mainly clear",                       "🌤️"),
    2:  ("Partly cloudy",                      "⛅"),
    3:  ("Overcast",                           "☁️"),
    45: ("Foggy",                              "🌫️"),
    48: ("Icy fog",                            "🌫️"),
    51: ("Light drizzle",                      "🌦️"),
    53: ("Moderate drizzle",                   "🌦️"),
    55: ("Dense drizzle",                      "🌧️"),
    56: ("Light freezing drizzle",             "🌨️"),
    57: ("Heavy freezing drizzle",             "🌨️"),
    61: ("Slight rain",                        "🌧️"),
    63: ("Moderate rain",                      "🌧️"),
    65: ("Heavy rain",                         "🌧️"),
    66: ("Light freezing rain",                "🌨️"),
    67: ("Heavy freezing rain",                "🌨️"),
    71: ("Slight snowfall",                    "❄️"),
    73: ("Moderate snowfall",                  "❄️"),
    75: ("Heavy snowfall",                     "❄️"),
    77: ("Snow grains",                        "🌨️"),
    80: ("Slight rain showers",                "🌦️"),
    81: ("Moderate rain showers",              "🌧️"),
    82: ("Violent rain showers",               "⛈️"),
    85: ("Slight snow showers",                "🌨️"),
    86: ("Heavy snow showers",                 "🌨️"),
    95: ("Thunderstorm",                       "⛈️"),
    96: ("Thunderstorm with slight hail",      "⛈️"),
    99: ("Thunderstorm with heavy hail",       "⛈️"),
}

_WMO_NIGHT_EMOJI_OVERRIDES: dict[int, str] = {
    0: "🌙",      # Clear sky
    1: "🌙",      # Mainly clear
    2: "🌙☁️",    # Partly cloudy
    3: "☁️",      # Overcast
}


@dataclass
class DailyForecast:
    """Represents one daily forecast entry."""

    date: str
    weather_code: int
    temperature_max: float
    temperature_min: float

    def weather_description(self) -> str:
        """Returns a human-readable description for this day's weather code."""
        desc, _ = _WMO_DESCRIPTIONS.get(self.weather_code, ("Unknown", "❓"))
        return desc


@dataclass
class WeatherData:
    """Holds current weather information for a city."""

    city: str
    temperature: float          # °C
    apparent_temperature: float # °C (feels like)
    humidity: int               # %
    wind_speed: float           # km/h
    wind_direction: int         # degrees
    weather_code: int           # WMO weather interpretation code
    is_day: bool                # True if daytime
    local_time: Optional[str] = None  # local datetime from API (ISO format)
    timezone: Optional[str] = None    # IANA timezone (e.g. Europe/Rome)
    daily_forecast: list[DailyForecast] = field(default_factory=list)

    def weather_description(self) -> str:
        """
        Returns a human-readable description based on the WMO weather code.
        Reference: https://open-meteo.com/en/docs#weathervariables
        """
        desc, _ = _WMO_DESCRIPTIONS.get(self.weather_code, ("Unknown", "❓"))
        return desc

    def weather_emoji(self) -> str:
        """Returns an emoji representing the current weather condition."""
        if not self.is_day and self.weather_code in _WMO_NIGHT_EMOJI_OVERRIDES:
            return _WMO_NIGHT_EMOJI_OVERRIDES[self.weather_code]

        _, emoji = _WMO_DESCRIPTIONS.get(self.weather_code, ("Unknown", "❓"))
        return emoji

    def wind_direction_label(self) -> str:
        """Converts wind direction in degrees to a compass label (N, NE, E, …)."""
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        index = round(self.wind_direction / 45) % 8
        return directions[index]
