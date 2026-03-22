"""
display.py
----------
Handles all user-facing output using the `rich` library
for a colourful, well-formatted CLI experience.
"""

from rich.console import Console
from rich.table import Table
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from src.models.weather import WeatherData

console = Console()


def _format_local_time(local_time: str | None, timezone: str | None) -> str:
    """Formats city local time, preferring real current time from timezone."""
    if timezone:
        try:
            now_in_city = datetime.now(ZoneInfo(timezone))
            return now_in_city.strftime("%d/%m/%Y %H:%M")
        except ZoneInfoNotFoundError:
            pass

    if not local_time:
        return "N/A"

    try:
        dt = datetime.fromisoformat(local_time)
        return dt.strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return local_time


def _format_forecast_date(date_value: str) -> str:
    """Formats YYYY-MM-DD date as 'Mon 22/03' for display."""
    try:
        parsed = datetime.fromisoformat(date_value)
        return parsed.strftime("%a %d/%m")
    except ValueError:
        return date_value


def _perceived_weather_summary(data: WeatherData) -> str:
    """Builds a short perceived-weather summary for the user."""
    feels = data.apparent_temperature
    if feels <= 5:
        temp_note = "It feels quite cold"
    elif feels <= 15:
        temp_note = "It feels cool"
    elif feels <= 27:
        temp_note = "The temperature feels pleasant"
    else:
        temp_note = "It feels quite warm"

    if data.wind_speed >= 35:
        wind_note = "with strong wind"
    elif data.wind_speed >= 20:
        wind_note = "with moderate wind"
    else:
        wind_note = "with light wind"

    rainy_codes = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
    umbrella_note = " You may need an umbrella." if data.weather_code in rainy_codes else ""

    return f"{temp_note}, {wind_note}.{umbrella_note}"


def print_weather(data: WeatherData) -> None:
    """
    Print a formatted weather report to the terminal.

    Args:
        data: A WeatherData instance with current conditions.
    """
    emoji = data.weather_emoji()
    description = data.weather_description()
    local_time_label = _format_local_time(data.local_time, data.timezone)
    time_label = "Day" if data.is_day else "Night"
    time_icon = "🌞" if data.is_day else "🌙"

    rows = [
        ("🌡", "Temperature", f"{data.temperature:.1f} °C"),
        ("🤔", "Feels like", f"{data.apparent_temperature:.1f} °C"),
        ("💧", "Humidity", f"{data.humidity} %"),
        ("💨", "Wind", f"{data.wind_speed:.1f} km/h  {data.wind_direction_label()} ({data.wind_direction}°)"),
        (time_icon, "Time of day", time_label),
    ]

    table = Table.grid(padding=(0, 2), expand=True)
    table.add_column(style="bold cyan", width=3, justify="left", no_wrap=True)
    table.add_column(style="bold cyan", width=14, no_wrap=True)
    table.add_column(style="white", ratio=1, overflow="fold")

    for icon, label, value in rows:
        table.add_row(icon, f"{label}:", value)

    console.print("[bright_blue]-----------------------------------------------------------------------------[/bright_blue]")
    console.print(f"[bold yellow]{emoji} {emoji} {emoji}[/bold yellow]", justify="center")
    console.print(f"[bold yellow]{data.city}[/bold yellow]", justify="center")
    console.print(f"[bold bright_blue]🕒 {local_time_label}[/bold bright_blue]", justify="center")
    console.rule(characters="-", style="bright_blue")
    console.print(f"[italic bright_blue]{description}[/italic bright_blue]")
    console.print(table)
    console.print()

    summary_table = Table.grid(padding=(0, 2), expand=True)
    summary_table.add_column(style="bold magenta", width=3, justify="left", no_wrap=True)
    summary_table.add_column(style="bold magenta", width=14, no_wrap=True)
    summary_table.add_column(style="magenta", ratio=1, overflow="fold")
    summary_table.add_row("✨", "Perceived:", _perceived_weather_summary(data))

    console.print(summary_table)

    if data.daily_forecast:
        console.print()
        console.print("[bright_blue]-----------------------------------------------------------------------------[/bright_blue]")
        console.print("[bold cyan]📅 Next 3 days[/bold cyan]")

        daily_table = Table.grid(padding=(0, 2), expand=True)
        daily_table.add_column(style="bold cyan", width=12, no_wrap=True)
        daily_table.add_column(style="bold cyan", ratio=1, no_wrap=False, overflow="fold")
        daily_table.add_column(style="bold cyan", width=10, justify="right", no_wrap=True)
        daily_table.add_column(style="bold cyan", width=10, justify="right", no_wrap=True)

        daily_table.add_row("Date", "Condition", "Min", "Max")
        for day in data.daily_forecast[:3]:
            daily_table.add_row(
                _format_forecast_date(day.date),
                day.weather_description(),
                f"{day.temperature_min:.1f} °C",
                f"{day.temperature_max:.1f} °C",
            )

        console.print(daily_table)

    console.rule(characters="-", style="bright_blue")
    console.print()


def print_error(message: str) -> None:
    """
    Print a formatted error message to the terminal.

    Args:
        message: The error description to display.
    """
    console.print(f"[bold red]❌ Error:[/bold red] {message}")


def print_goodbye() -> None:
    """Print a formatted goodbye message when the app exits by user choice."""
    console.print("[bold green]👋 Bye![/bold green]")


def prompt_city() -> str:
    """
    Prompt the user to enter a city name and return the input.

    Returns:
        The city name entered by the user (stripped of whitespace).
    """
    return console.input(
        "[bold cyan]🌍 Enter city name or enter [/bold cyan][bold red]quit[/bold red][bold cyan] to exit the app.[/bold cyan] "
    ).strip()
