"""
main.py
-------
Entry point for the Weather App.
Orchestrates user input, API calls, and display output.

Usage:
    python -m src.main
"""

from src.api.weather_client import get_coordinates, get_weather
from src.ui.display import prompt_city, print_weather, print_error, print_goodbye


def main() -> None:
    """Main application loop."""
    while True:
        try:
            city = prompt_city()

            if city.lower() == "quit":
                print_goodbye()
                return

            if not city:
                print_error("City name cannot be empty.")
                continue

            if not any(char.isalpha() for char in city):
                print_error("City name must contain letters.")
                continue

            # Step 1: Geocode the city name
            result = get_coordinates(city)
            if result is None:
                print_error(f"City '{city}' not found. Please check the spelling and try again.")
                continue

            latitude, longitude, resolved_name = result

            # Step 2: Fetch weather data
            weather = get_weather(latitude, longitude)
            if weather is None:
                print_error("Failed to retrieve weather data. Please try again later.")
                continue

            # Step 3: Display results
            weather.city = resolved_name
            print_weather(weather)

        except KeyboardInterrupt:
            print_error("Interrupted by user. Exiting app.")
            return
        except EOFError:
            print_error("Input stream closed. Exiting app.")
            return
        except Exception:
            print_error("An unexpected error occurred. Please try again.")
            continue


if __name__ == "__main__":
    main()
