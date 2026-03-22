# Weather App (CLI)

## Project Overview
Weather App is a Python command-line application that fetches and displays current weather data for a city using Open-Meteo services.
It provides a clean, interactive terminal experience with formatted output, local city time, weather emoji, and a short perceived-weather summary.

## Installation Instructions
1. Clone the repository and move into the project folder:
```bash
git clone <your-repo-url>
cd weather-app
```

2. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage Guide
Run the app from the project root:
```bash
python -m src.main
```

How interaction works:
- Enter a city name to fetch weather.
- Enter `quit` to exit the app.
- After each weather result, the app prompts for another city.

## Example Output
```text
-----------------------------------------------------------------------------
								  🌙 🌙 🌙
							   Naples, Italy
						   🕒 21/03/2026 01:27
-----------------------------------------------
Clear sky
🌡  Temperature:   16.0 °C
🤔  Feels like:    15.2 °C
💧  Humidity:      67 %
💨  Wind:          10.4 km/h  NE (45°)
🌙  Time of day:   Night

✨  Perceived:     The temperature feels pleasant, with light wind.
-----------------------------------------------
```

## Features
- City lookup via geocoding (city name to coordinates).
- Current weather retrieval (temperature, feels-like, humidity, wind, day/night).
- Local city time display using the API timezone.
- Context-aware weather emoji (includes moon for clear sky at night).
- Perceived-weather sentence with optional umbrella suggestion when raining.
- Continuous interactive loop for multiple city checks in one run.
- Unit tests for API layer, display layer, and main flow.

## Error Handling
The app handles common failure scenarios gracefully:
- Empty input and numeric-only input are rejected with user-friendly messages.
- Unknown city names trigger a retry prompt instead of stopping the app.
- API/network failures (timeouts, request issues, malformed payloads) are caught and reported.
- `Ctrl+C` and `Ctrl+D` exit cleanly with clear messages.
- Unexpected runtime exceptions are caught to avoid crashes and keep the loop alive.

## API Information
This app uses two Open-Meteo endpoints (no API key required):
- Geocoding API: `https://geocoding-api.open-meteo.com/v1/search`
- Forecast API: `https://api.open-meteo.com/v1/forecast`

Primary request behavior:
- Geocoding resolves the user city input to latitude/longitude.
- Forecast requests `current` weather variables and automatic timezone handling.

## Running Tests
Run the full test suite:
```bash
python -m unittest -q
```

## License
This project is released under the MIT License.
See [LICENSE](LICENSE) for details.
