# Example using TheSportsDB (free tier); ya koi aur provider
import httpx
from app.config import settings

async def team_next_event(team: str) -> str:
    if not settings.SPORTS_API_KEY:
        return "Sports API key missing. .env me SPORTS_API_KEY set karo."
    # NOTE: replace with actual endpoint of chosen provider
    url = f"https://www.thesportsdb.com/api/v1/json/{settings.SPORTS_API_KEY}/searchevents.php"
    params = {"e": team}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url, params=params)
        data = r.json()
        if not data or not any(data.values()):
            return "Koi event nahi mila."
        return f"Sports (demo): kuch events mil gaye—detail integration aglay step me."
