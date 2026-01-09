from typing import Any
import httpx

from mcp.server.fastmcp import FastMCP 

# Initialize FastMCP server
mcp = FastMCP("weather")

# Constants
OPEN_METEO_BASE = "https://api.open-meteo.com/v1/forecast"
USER_AGENT = "weather-app/1.0"


async def make_weather_request(url: str, params: dict[str, Any]) -> dict[str, Any] | None:
    """Make a request to the Open-Meteo API with proper error handling."""
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None


@mcp.tool()
async def get_current_weather(latitude: float, longitude: float) -> str:
    """Get current weather for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m",
        "timezone": "auto"
    }
    
    data = await make_weather_request(OPEN_METEO_BASE, params)

    if not data or "current" not in data:
        return "Unable to fetch current weather data for this location."

    current = data["current"]
    units = data.get("current_units", {})
    
    return f"""
Current Weather for ({latitude}, {longitude}):
Temperature: {current.get("temperature_2m")} {units.get("temperature_2m", "°C")}
Feels Like: {current.get("apparent_temperature")} {units.get("apparent_temperature", "°C")}
Humidity: {current.get("relative_humidity_2m")} {units.get("relative_humidity_2m", "%")}
Wind Speed: {current.get("wind_speed_10m")} {units.get("wind_speed_10m", "km/h")}
Wind Direction: {current.get("wind_direction_10m")}°
"""


@mcp.tool()
async def get_forecast(latitude: float, longitude: float, days: int = 7) -> str:
    """Get weather forecast for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
        days: Number of forecast days (1-16, default 7)
    """
    days = max(1, min(16, days))  # Clamp between 1 and 16
    
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,wind_speed_10m_max",
        "timezone": "auto",
        "forecast_days": days
    }

    data = await make_weather_request(OPEN_METEO_BASE, params)

    if not data or "daily" not in data:
        return "Unable to fetch forecast data for this location."

    daily = data["daily"]
    units = data.get("daily_units", {})
    
    forecasts = []
    for i, date in enumerate(daily.get("time", [])):
        forecast = f"""
{date}:
  High: {daily["temperature_2m_max"][i]} {units.get("temperature_2m_max", "°C")}
  Low: {daily["temperature_2m_min"][i]} {units.get("temperature_2m_min", "°C")}
  Precipitation: {daily["precipitation_sum"][i]} {units.get("precipitation_sum", "mm")}
  Max Wind: {daily["wind_speed_10m_max"][i]} {units.get("wind_speed_10m_max", "km/h")}"""
        forecasts.append(forecast)
    
    return f"Weather Forecast for ({latitude}, {longitude}):\n" + "\n---".join(forecasts)

def main():
    # Initialize and run the server
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
