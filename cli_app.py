import argparse
import json
import sys
from typing import List

from weather_api import get_current_weather, get_forecast, WeatherAPIError

def print_current(weather: dict) -> None:
    unit = weather.get("units", "C")
    print(f"Current weather for {weather['city']}:")
    print(f"  Temperature: {weather['temperature']}°{unit} (feels like {weather['feels_like']}°{unit})")
    print(f"  Humidity: {weather['humidity']}%")
    print(f"  Condition: {weather['condition']} ({weather['description']})")
    print(f"  Wind speed: {weather['wind_speed']} m/s")

def print_forecast(forecast: List[dict]) -> None:
    if not forecast:
        print("No forecast data available.")
        return
    unit = forecast[0].get("units", "C")
    print("\nForecast:")
    for day in forecast:
        avg = f"{day['temp_avg']:.1f}" if day['temp_avg'] is not None else "N/A"
        print(f"  {day['date']}: {avg}°{unit}, {day['description']}")

def save_json(data, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved JSON to {path}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Weather CLI – fetch current weather and forecast.")
    parser.add_argument("--city", required=False, help="City name to query (e.g., London)")
    parser.add_argument("--units", choices=["metric", "imperial"], default="metric",
                        help="Units: metric for °C, imperial for °F (default: metric)")
    parser.add_argument("--forecast", type=int, default=3,
                        help="Number of forecast days to retrieve (default: 3)")
    parser.add_argument("--save", action="store_true",
                        help="Save raw JSON responses to files in the current directory")
    args = parser.parse_args()

    # Interactive fallback if city not provided
    city = args.city
    if not city:
        city = input("Enter city name: ").strip()
        if not city:
            print("City name required.")
            sys.exit(1)

    try:
        current = get_current_weather(city, units=args.units)
        forecast = get_forecast(city, units=args.units, days=args.forecast)
    except WeatherAPIError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print_current(current)
    print_forecast(forecast)

    if args.save:
        save_json(current, f"current_{city.replace(' ', '_')}.json")
        save_json(forecast, f"forecast_{city.replace(' ', '_')}.json")

if __name__ == "__main__":
    main()
