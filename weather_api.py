import os
import requests
from typing import Dict, Any, List
from datetime import datetime
from dotenv import load_dotenv

# Load .env file if present
load_dotenv()

# Load API key from environment (or .env via python-dotenv when user runs the app)
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5"

# Default units mapping
UNITS_MAP = {
    "metric": "C",
    "imperial": "F",
}

class WeatherAPIError(Exception):
    """Custom exception for API‑related errors."""
    pass

def _request(endpoint: str, params: Dict[str, str]) -> Dict[str, Any]:
    """Internal helper to perform a GET request and return JSON.
    Raises :class:`WeatherAPIError` on HTTP/network problems or bad responses.
    """
    if not API_KEY:
        raise WeatherAPIError("OpenWeather API key not set. Set OPENWEATHER_API_KEY environment variable.")
    # Add common parameters
    params.update({"appid": API_KEY, "units": params.get("units", "metric")})
    url = f"{BASE_URL}/{endpoint}"
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        if resp.status_code == 401:
            raise WeatherAPIError("Invalid API key.") from e
        if resp.status_code == 404:
            raise WeatherAPIError("City not found.") from e
        raise WeatherAPIError(f"HTTP error {resp.status_code}: {resp.text}") from e
    except requests.exceptions.RequestException as e:
        raise WeatherAPIError(f"Network error: {e}") from e

def get_current_weather(city: str, units: str = "metric") -> Dict[str, Any]:
    """Fetch current weather for *city*.
    Returns a dictionary with selected fields.
    """
    data = _request("weather", {"q": city, "units": units})
    # Extract wanted fields with safe fallbacks
    main = data.get("main", {})
    wind = data.get("wind", {})
    weather = data.get("weather", [{}])[0]
    return {
        "city": data.get("name", city),
        "temperature": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "humidity": main.get("humidity"),
        "description": weather.get("description", ""),
        "condition": weather.get("main", ""),
        "wind_speed": wind.get("speed"),
        "timestamp": datetime.utcfromtimestamp(data.get("dt", 0)),
        "units": UNITS_MAP.get(units, "C"),
    }

def get_forecast(city: str, units: str = "metric", days: int = 5) -> List[Dict[str, Any]]:
    """Fetch *days*‑day forecast (3‑hour steps) for *city*.
    Returns a list of daily aggregates (date, avg temp, description).
    """
    data = _request("forecast", {"q": city, "units": units})
    # OpenWeather returns list of 3‑hour entries under "list"
    entries = data.get("list", [])
    daily: Dict[str, List[Dict[str, Any]]] = {}
    for entry in entries:
        dt_txt = entry.get("dt_txt", "")  # format: "2023-09-01 12:00:00"
        date_str = dt_txt.split(" ")[0]
        daily.setdefault(date_str, []).append(entry)
    # Build summary per day, limited to *days*
    forecast: List[Dict[str, Any]] = []
    for date, items in sorted(daily.items())[:days]:
        temps = [itm["main"]["temp"] for itm in items if "main" in itm]
        descriptions = [itm["weather"][0]["description"] for itm in items if itm.get("weather")]
        # Choose most common description (simple heuristic)
        desc = max(set(descriptions), key=descriptions.count) if descriptions else ""
        forecast.append({
            "date": date,
            "temp_avg": sum(temps) / len(temps) if temps else None,
            "description": desc,
            "units": UNITS_MAP.get(units, "C"),
        })
    return forecast
