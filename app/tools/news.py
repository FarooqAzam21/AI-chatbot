import httpx
from app.config import settings

async def top_news(query: str) -> str:
    """NewsAPI.org se top headlines (simple 3 list)."""
    if not settings.NEWSAPI_API_KEY:
        return "News API key missing. .env me NEWSAPI_API_KEY set karo."
    url = "https://newsapi.org/v2/everything"
    params = {"q": query, "apiKey": settings.NEWSAPI_API_KEY, "pageSize": 3, "sortBy":"publishedAt", "language": "en"}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        data = r.json()
        if data.get("status") != "ok":
            return f"News API error: {data.get('message')}"
        arts = data.get("articles", [])[:3]
        if not arts:
            return "Is query par koi fresh news nahi mili."
        lines = []
        for a in arts:
            lines.append(f"- {a['title']} ({a['source']['name']})")
        return "Top News:\n" + "\n".join(lines)
