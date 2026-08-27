from app.tools.url_tools import content_hash, normalize_url
from app.tools.web import limit_article


def test_normalize_url_removes_tracking_and_fragment():
    value = normalize_url("HTTPS://Example.COM/story/?utm_source=x&keep=1#part")
    assert value == "https://example.com/story?keep=1"


def test_content_hash_ignores_whitespace_variation():
    assert content_hash("hello   world") == content_hash("hello\nworld")


def test_article_limit_preserves_start_and_end():
    result = limit_article("A" * 500 + "Z" * 500, 200)
    assert result.startswith("A") and result.endswith("Z")
    assert "truncated" in result

