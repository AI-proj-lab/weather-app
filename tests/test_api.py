"""
test_api.py
-----------
Unit tests for the weather_client module.
Uses unittest.mock to avoid real HTTP calls during testing.
"""

import unittest
from unittest.mock import patch, MagicMock
from src.api.weather_client import get_coordinates, get_weather
from src.models.weather import WeatherData


class TestGetCoordinates(unittest.TestCase):

    @patch("src.api.weather_client.requests.get")
    def test_valid_city_returns_coordinates(self, mock_get):
        """Should return (lat, lon, name) for a valid city."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "results": [
                {
                    "name": "Rome",
                    "latitude": 41.8955,
                    "longitude": 12.4823,
                    "country": "Italy",
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_coordinates("Rome")

        self.assertIsNotNone(result)
        lat, lon, name = result
        self.assertAlmostEqual(lat, 41.8955)
        self.assertAlmostEqual(lon, 12.4823)
        self.assertEqual(name, "Rome, Italy")

    @patch("src.api.weather_client.requests.get")
    def test_invalid_city_returns_none(self, mock_get):
        """Should return None when the city is not found."""
        mock_response = MagicMock()
        mock_response.json.return_value = {}   # no "results" key
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_coordinates("NonExistentCityXYZ")
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_empty_results_returns_none(self, mock_get):
        """Should return None when results list is empty."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"results": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_coordinates("Ghost City")
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_network_error_returns_none(self, mock_get):
        """Should return None on a network/request exception."""
        import requests as req
        mock_get.side_effect = req.RequestException("timeout")

        result = get_coordinates("Rome")
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_city_without_country_returns_name_only(self, mock_get):
        """Should return just the city name when country is missing."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "results": [
                {
                    "name": "Atlantis",
                    "latitude": 0.0,
                    "longitude": 0.0,
                    # no "country" key
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_coordinates("Atlantis")
        self.assertIsNotNone(result)
        _, _, name = result
        self.assertEqual(name, "Atlantis")


class TestGetWeather(unittest.TestCase):

    def _mock_weather_response(self, mock_get: MagicMock) -> MagicMock:
        """Helper: configure mock_get to return a valid weather payload."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "current": {
                "temperature_2m": 22.5,
                "apparent_temperature": 21.0,
                "relative_humidity_2m": 60,
                "wind_speed_10m": 15.0,
                "wind_direction_10m": 180,
                "weather_code": 1,
                "is_day": 1,
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        return mock_response

    @patch("src.api.weather_client.requests.get")
    def test_valid_coordinates_return_weather_data(self, mock_get):
        """Should return a WeatherData instance for valid coordinates."""
        self._mock_weather_response(mock_get)

        result = get_weather(41.8955, 12.4823)

        self.assertIsNotNone(result)
        self.assertIsInstance(result, WeatherData)
        self.assertAlmostEqual(result.temperature, 22.5)
        self.assertAlmostEqual(result.apparent_temperature, 21.0)
        self.assertEqual(result.humidity, 60)
        self.assertAlmostEqual(result.wind_speed, 15.0)
        self.assertEqual(result.wind_direction, 180)
        self.assertEqual(result.weather_code, 1)
        self.assertTrue(result.is_day)

    @patch("src.api.weather_client.requests.get")
    def test_api_error_returns_none(self, mock_get):
        """Should return None when the API call fails."""
        import requests as req
        mock_get.side_effect = req.RequestException("connection error")

        result = get_weather(41.8955, 12.4823)
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_server_error_returns_none(self, mock_get):
        """Should return None when API responds with an HTTP server error."""
        import requests as req

        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = req.HTTPError("500 Server Error")
        mock_get.return_value = mock_response

        result = get_weather(41.8955, 12.4823)
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_missing_current_key_returns_none(self, mock_get):
        """Should return None when 'current' key is absent from response."""
        mock_response = MagicMock()
        mock_response.json.return_value = {}   # no "current" key
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_weather(0.0, 0.0)
        self.assertIsNone(result)

    @patch("src.api.weather_client.requests.get")
    def test_city_field_is_empty_string(self, mock_get):
        """city field should be empty string (filled later by main.py)."""
        self._mock_weather_response(mock_get)

        result = get_weather(41.8955, 12.4823)
        self.assertIsNotNone(result)
        self.assertEqual(result.city, "")

    @patch("src.api.weather_client.requests.get")
    def test_daily_forecast_parses_next_three_days(self, mock_get):
        """Should parse and expose exactly the next 3 daily forecast entries."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "timezone": "Europe/Rome",
            "current": {
                "temperature_2m": 22.5,
                "apparent_temperature": 21.0,
                "relative_humidity_2m": 60,
                "wind_speed_10m": 15.0,
                "wind_direction_10m": 180,
                "weather_code": 1,
                "is_day": 1,
                "time": "2026-03-21T01:00",
            },
            "daily": {
                "time": ["2026-03-21", "2026-03-22", "2026-03-23", "2026-03-24"],
                "weather_code": [1, 63, 3, 0],
                "temperature_2m_max": [23.0, 20.0, 18.0, 21.5],
                "temperature_2m_min": [14.0, 12.0, 11.5, 13.0],
            },
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = get_weather(41.8955, 12.4823)

        self.assertIsNotNone(result)
        self.assertEqual(len(result.daily_forecast), 3)
        self.assertEqual(result.daily_forecast[0].date, "2026-03-22")
        self.assertEqual(result.daily_forecast[0].weather_description(), "Moderate rain")
        self.assertAlmostEqual(result.daily_forecast[0].temperature_max, 20.0)
        self.assertAlmostEqual(result.daily_forecast[0].temperature_min, 12.0)


if __name__ == "__main__":
    unittest.main()
