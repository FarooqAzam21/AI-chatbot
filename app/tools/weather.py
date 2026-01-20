import httpx
from app.config import settings

async def get_weather(city: str) -> str:
    """OpenWeatherMap se current weather (metric)."""
    if not settings.OPENWEATHER_API_KEY:
        return "Weather API key missing. .env me OPENWEATHER_API_KEY set karo."
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": settings.OPENWEATHER_API_KEY, "units": "metric"}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        data = r.json()
        if data.get("cod") != 200:
            return f"City not found ya API error: {data.get('message')}"
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"{city} ka mausam: {temp}°C, {desc}"
