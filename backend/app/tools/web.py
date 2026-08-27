from dataclasses import dataclass

import httpx
import trafilatura


@dataclass(slots=True)
class FetchedPage:
    final_url: str
    html: str
    content: str


def limit_article(content: str, maximum: int) -> str:
    if len(content) <= maximum:
        return content
    first = int(maximum * 0.7)
    last = maximum - first
    return f"{content[:first]}\n\n[...content truncated...]\n\n{content[-last:]}"


def fetch_page(url: str, max_chars: int, timeout: float = 20.0) -> FetchedPage:
    headers = {"User-Agent": "AIStartupRadar/1.0 (+local research tool)"}
    response = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
    response.raise_for_status()
    content_type = response.headers.get("content-type", "")
    if "html" not in content_type:
        raise ValueError(f"Unsupported content type: {content_type}")
    extracted = trafilatura.extract(response.text, include_comments=False, include_tables=False)
    if not extracted or len(extracted) < 200:
        raise ValueError("No substantial article content found")
    return FetchedPage(str(response.url), response.text, limit_article(extracted, max_chars))
