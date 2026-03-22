"""
test_main.py
------------
Unit tests for the main application flow.
"""

import unittest
from unittest.mock import patch

from src.main import main
from src.models.weather import WeatherData


class TestMainFlow(unittest.TestCase):

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_quit_exits_immediately(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Typing quit should exit the app without API calls."""
        mock_prompt_city.return_value = "quit"

        main()

        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_error.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_goodbye.assert_called_once()

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_invalid_then_valid_city_then_quit(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Should allow retry on invalid city and prompt again after showing weather."""
        mock_prompt_city.side_effect = ["WrongCity", "Rome", "quit"]
        mock_get_coordinates.side_effect = [None, (41.8955, 12.4823, "Rome, Italy")]
        mock_get_weather.return_value = WeatherData(
            city="",
            temperature=20.0,
            apparent_temperature=19.5,
            humidity=50,
            wind_speed=12.0,
            wind_direction=180,
            weather_code=1,
            is_day=True,
        )

        main()

        self.assertEqual(mock_prompt_city.call_count, 3)
        self.assertEqual(mock_get_coordinates.call_count, 2)
        mock_print_error.assert_any_call(
            "City 'WrongCity' not found. Please check the spelling and try again."
        )
        mock_print_weather.assert_called_once()
        mock_print_goodbye.assert_called_once()

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_empty_input_shows_error_then_quit(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Empty input should show an error and ask again."""
        mock_prompt_city.side_effect = ["", "quit"]

        main()

        self.assertEqual(mock_prompt_city.call_count, 2)
        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_error.assert_called_once_with("City name cannot be empty.")
        mock_print_goodbye.assert_called_once()

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_numeric_only_input_shows_error_then_quit(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Numeric-only input should be rejected before geocoding."""
        mock_prompt_city.side_effect = ["123", "quit"]

        main()

        self.assertEqual(mock_prompt_city.call_count, 2)
        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_error.assert_called_once_with("City name must contain letters.")
        mock_print_goodbye.assert_called_once()

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_keyboard_interrupt_exits_cleanly(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Ctrl+C should be handled with a friendly message and clean exit."""
        mock_prompt_city.side_effect = KeyboardInterrupt

        main()

        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_goodbye.assert_not_called()
        mock_print_error.assert_called_once_with("Interrupted by user. Exiting app.")

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_eof_error_exits_cleanly(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Ctrl+D should be handled with a friendly message and clean exit."""
        mock_prompt_city.side_effect = EOFError

        main()

        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_goodbye.assert_not_called()
        mock_print_error.assert_called_once_with("Input stream closed. Exiting app.")

    @patch("src.main.print_goodbye")
    @patch("src.main.print_weather")
    @patch("src.main.print_error")
    @patch("src.main.get_weather")
    @patch("src.main.get_coordinates")
    @patch("src.main.prompt_city")
    def test_unexpected_exception_continues_loop(
        self,
        mock_prompt_city,
        mock_get_coordinates,
        mock_get_weather,
        mock_print_error,
        mock_print_weather,
        mock_print_goodbye,
    ):
        """Unexpected errors should show message and continue to next prompt."""
        mock_prompt_city.side_effect = [RuntimeError("boom"), "quit"]

        main()

        self.assertEqual(mock_prompt_city.call_count, 2)
        mock_get_coordinates.assert_not_called()
        mock_get_weather.assert_not_called()
        mock_print_weather.assert_not_called()
        mock_print_goodbye.assert_called_once()
        mock_print_error.assert_called_once_with(
            "An unexpected error occurred. Please try again."
        )


if __name__ == "__main__":
    unittest.main()
