import logging

import httpx

from app.collectors.base import Candidate

logger = logging.getLogger("Search")
API = "https://hacker-news.firebaseio.com/v0"
KEYWORDS = {
    "ai", "startup", "saas", "solo founder", "indie", "bootstrapped",
    "agent", "llm", "automation", "developer tool", "ask hn", "show hn",
}


class HackerNewsCollector:
    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    def collect(self, story_types: list[str], items_per_type: int) -> tuple[list[Candidate], list[str]]:
        candidates: list[Candidate] = []
        errors: list[str] = []
        endpoints = {"top": "topstories", "new": "newstories", "ask": "askstories", "show": "showstories"}
        with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
            for story_type in story_types:
                try:
                    ids = client.get(f"{API}/{endpoints[story_type]}.json").raise_for_status().json()
                    count = 0
                    for item_id in ids[: items_per_type * 2]:
                        item = client.get(f"{API}/item/{item_id}.json").raise_for_status().json() or {}
                        title = item.get("title", "")
                        text = item.get("text", "")
                        if not any(keyword in f"{title} {text}".lower() for keyword in KEYWORDS):
                            continue
                        candidates.append(Candidate(
                            url=item.get("url") or f"https://news.ycombinator.com/item?id={item_id}",
                            title=title,
                            description=text,
                            source=f"Hacker News {story_type.title()}",
                        ))
                        count += 1
                        if count >= items_per_type:
                            break
                    logger.info("Hacker News %s returned %d relevant items", story_type, count)
                except Exception as exc:
                    message = f"Hacker News {story_type}: {exc}"
                    logger.warning(message)
                    errors.append(message)
        return candidates, errors

