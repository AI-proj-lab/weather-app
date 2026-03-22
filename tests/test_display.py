"""
test_display.py
---------------
Unit tests for the display module.
"""

import unittest
from unittest.mock import patch, call
from src.models.weather import WeatherData, DailyForecast
from src.ui.display import print_weather, print_error


class TestDisplay(unittest.TestCase):

    def _sample_weather(self) -> WeatherData:
        return WeatherData(
            city="Rome",
            temperature=22.5,
            apparent_temperature=21.0,
            humidity=60,
            wind_speed=15.0,
            wind_direction=180,
            weather_code=1,
            is_day=True,
        )

    @patch("src.ui.display.console")
    def test_print_weather_does_not_raise(self, mock_console):
        """print_weather should run without raising exceptions."""
        try:
            print_weather(self._sample_weather())
        except Exception as e:
            self.fail(f"print_weather raised an exception: {e}")

    @patch("src.ui.display.console")
    def test_print_weather_calls_console_print(self, mock_console):
        """print_weather should call console.print at least once."""
        print_weather(self._sample_weather())
        self.assertTrue(mock_console.print.called)

    @patch("src.ui.display.console")
    def test_print_weather_starts_with_separator_line(self, mock_console):
        """Weather output should start with the fixed separator line."""
        print_weather(self._sample_weather())
        first_call_args, _ = mock_console.print.call_args_list[0]
        self.assertEqual(
            first_call_args[0],
            "[bright_blue]-----------------------------------------------------------------------------[/bright_blue]",
        )

    @patch("src.ui.display.console")
    def test_print_weather_night_does_not_raise(self, mock_console):
        """print_weather should work correctly for night-time data."""
        data = self._sample_weather()
        data.is_day = False
        try:
            print_weather(data)
        except Exception as e:
            self.fail(f"print_weather raised an exception for night data: {e}")

    @patch("src.ui.display.console")
    def test_print_weather_with_daily_forecast_does_not_raise(self, mock_console):
        """print_weather should render correctly when daily forecast data is present."""
        data = self._sample_weather()
        data.daily_forecast = [
            DailyForecast(date="2026-03-22", weather_code=63, temperature_max=20.0, temperature_min=12.0),
            DailyForecast(date="2026-03-23", weather_code=3, temperature_max=18.0, temperature_min=11.0),
            DailyForecast(date="2026-03-24", weather_code=0, temperature_max=21.0, temperature_min=13.0),
        ]

        try:
            print_weather(data)
        except Exception as e:
            self.fail(f"print_weather raised an exception with daily forecast data: {e}")

    @patch("src.ui.display.console")
    def test_print_error_calls_console(self, mock_console):
        """print_error should call console.print with the error message."""
        print_error("Something went wrong")
        mock_console.print.assert_called_once()

    @patch("src.ui.display.console")
    def test_print_error_message_contains_text(self, mock_console):
        """print_error should pass a string containing the error text."""
        print_error("disk full")
        args, _ = mock_console.print.call_args
        self.assertTrue(any("disk full" in str(a) for a in args))


class TestWeatherDataHelpers(unittest.TestCase):
    """Tests for WeatherData helper methods used by display."""

    def _make(self, code: int, direction: int = 0, is_day: bool = True) -> WeatherData:
        return WeatherData(
            city="Test",
            temperature=20.0,
            apparent_temperature=19.0,
            humidity=50,
            wind_speed=10.0,
            wind_direction=direction,
            weather_code=code,
            is_day=is_day,
        )

    def test_weather_description_clear_sky(self):
        self.assertEqual(self._make(0).weather_description(), "Clear sky")

    def test_weather_description_thunderstorm(self):
        self.assertEqual(self._make(95).weather_description(), "Thunderstorm")

    def test_weather_description_unknown_code(self):
        self.assertEqual(self._make(999).weather_description(), "Unknown")

    def test_weather_emoji_returns_string(self):
        emoji = self._make(0).weather_emoji()
        self.assertIsInstance(emoji, str)
        self.assertTrue(len(emoji) > 0)

    def test_weather_emoji_clear_sky_night_returns_moon(self):
        self.assertEqual(self._make(0, is_day=False).weather_emoji(), "🌙")

    def test_weather_emoji_mainly_clear_night_returns_moon(self):
        self.assertEqual(self._make(1, is_day=False).weather_emoji(), "🌙")

    def test_weather_emoji_partly_cloudy_night_returns_moon_cloud(self):
        self.assertEqual(self._make(2, is_day=False).weather_emoji(), "🌙☁️")

    def test_weather_emoji_overcast_night_returns_cloud(self):
        self.assertEqual(self._make(3, is_day=False).weather_emoji(), "☁️")

    def test_wind_direction_north(self):
        self.assertEqual(self._make(0, direction=0).wind_direction_label(), "N")

    def test_wind_direction_south(self):
        self.assertEqual(self._make(0, direction=180).wind_direction_label(), "S")

    def test_wind_direction_east(self):
        self.assertEqual(self._make(0, direction=90).wind_direction_label(), "E")

    def test_wind_direction_west(self):
        self.assertEqual(self._make(0, direction=270).wind_direction_label(), "W")

    def test_wind_direction_northeast(self):
        self.assertEqual(self._make(0, direction=45).wind_direction_label(), "NE")


if __name__ == "__main__":
    unittest.main()
