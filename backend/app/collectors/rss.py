import logging

import feedparser
from dateutil import parser as date_parser

from app.collectors.base import Candidate

logger = logging.getLogger("Search")


class RSSCollector:
    def collect(self, feeds: list[dict]) -> tuple[list[Candidate], list[str]]:
        candidates: list[Candidate] = []
        errors: list[str] = []
        for feed in feeds:
            name, url = feed["name"], feed["url"]
            try:
                parsed = feedparser.parse(url)
                if parsed.bozo and not parsed.entries:
                    raise RuntimeError(str(parsed.bozo_exception))
                for entry in parsed.entries:
                    published_at = None
                    raw_date = entry.get("published") or entry.get("updated")
                    if raw_date:
                        try:
                            published_at = date_parser.parse(raw_date)
                        except (ValueError, TypeError):
                            pass
                    if entry.get("link"):
                        candidates.append(Candidate(
                            url=entry.link,
                            title=entry.get("title", "Untitled"),
                            description=entry.get("summary", ""),
                            source=name,
                            published_at=published_at,
                        ))
                logger.info("RSS %s returned %d items", name, len(parsed.entries))
            except Exception as exc:
                message = f"RSS {name}: {exc}"
                logger.warning(message)
                errors.append(message)
        return candidates, errors

