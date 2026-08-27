from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Candidate:
    url: str
    title: str
    description: str = ""
    source: str = ""
    published_at: datetime | None = None
    discovery_query: str | None = None


@dataclass(slots=True)
class SearchResult:
    url: str
    title: str
    description: str = ""


class SearchProvider:
    name = "base"

    def search(self, query: str) -> list[SearchResult]:
        raise NotImplementedError

