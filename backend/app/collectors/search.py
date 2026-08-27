import httpx

from app.collectors.base import SearchProvider, SearchResult


class DisabledSearchProvider(SearchProvider):
    name = "none"

    def search(self, query: str) -> list[SearchResult]:
        return []


class BraveSearchProvider(SearchProvider):
    name = "brave"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def search(self, query: str) -> list[SearchResult]:
        response = httpx.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers={"X-Subscription-Token": self.api_key, "Accept": "application/json"},
            params={"q": query, "count": 10},
            timeout=20,
        )
        response.raise_for_status()
        return [
            SearchResult(url=item["url"], title=item["title"], description=item.get("description", ""))
            for item in response.json().get("web", {}).get("results", [])
        ]


def create_search_provider(name: str, api_key: str) -> SearchProvider:
    if name.lower() == "brave" and api_key:
        return BraveSearchProvider(api_key)
    return DisabledSearchProvider()

