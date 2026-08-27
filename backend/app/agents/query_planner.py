import logging

from app.llm.client import LLMClient

logger = logging.getLogger("Agent")

FALLBACK_QUERIES = [
    {"query": '"solo founder" AI SaaS revenue', "language": "en"},
    {"query": '"bootstrapped AI SaaS" MRR', "language": "en"},
    {"query": '"AI agent startup" revenue', "language": "en"},
    {"query": "AI 一人公司 SaaS 收入", "language": "zh"},
    {"query": "AI 個人開発 SaaS 売上", "language": "ja"},
]


class QueryPlanner:
    def __init__(self, client: LLMClient):
        self.client = client

    def generate(self, goals: dict, limit: int, recent_queries: list[str]) -> list[dict]:
        try:
            result = self.client.list_completion(
                "Plan diverse web searches for AI startup intelligence. Return JSON only.",
                f"Goals: {goals}\nAvoid recent queries: {recent_queries[-30:]}\n"
                f"Generate up to {limit} queries across English, Chinese, and Japanese as "
                '{"queries":[{"query":"...","language":"en"}]}.',
            )
            cleaned = [item for item in result if item.get("query") and item.get("language") in {"en", "zh", "ja"}]
            if cleaned:
                return cleaned[:limit]
        except Exception as exc:
            logger.warning("Query generation failed; using bounded fallback queries: %s", exc)
        return [item for item in FALLBACK_QUERIES if item["query"] not in recent_queries][:limit]
