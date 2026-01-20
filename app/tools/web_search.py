from duckduckgo_search import DDGS

def get_live_results(query: str, max_results: int = 3):
    """
    Fetches live search results from DuckDuckGo.
    """
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=max_results)]
            if not results:
                return "No live results found."
            
            context = "Live Search Results:\n"
            for i, r in enumerate(results, 1):
                context += f"{i}. {r['title']}: {r['body']} (Link: {r['href']})\n"
            return context
    except Exception as e:
        return f"Error fetching live results: {str(e)}"
