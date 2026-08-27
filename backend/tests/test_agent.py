from app.agents.research_agent import ResearchAgent
from app.collectors.base import SearchProvider, SearchResult
from app.db.models import Article, ResearchRun
from app.db.session import Base, SessionLocal, engine
from app.schemas import ArticleAnalysis, CandidateScore
from app.tools.web import FetchedPage


class MockLLM:
    def list_completion(self, system, user):
        return [{"query": "solo AI business revenue", "language": "en"}]

    def json_completion(self, system, user, schema):
        if schema is CandidateScore:
            return CandidateScore(relevant=True, score=9)
        return ArticleAnalysis(
            relevant=True, category="AI SaaS", company_name="Example Labs",
            founder_name=None, product_name="Example Tool", summary="A cited AI SaaS case.",
            business_model="Subscription", target_customer="Developers", pricing=None,
            revenue=None, technology=[], customer_acquisition=["Content"],
            key_insights=["Small focused market"], solo_founder=None,
            solo_developer_score=8, opportunity_score=8, confidence_score=7,
            reason="The article describes a focused, low-overhead product.",
        )


class MockSearch(SearchProvider):
    name = "mock"
    def search(self, query):
        return [SearchResult("https://example.test/story?utm_source=test", "Solo AI SaaS case", "A revenue case study")]


class EmptyCollector:
    def collect(self, *args, **kwargs):
        return [], []


def mock_fetch(url, max_chars):
    content = "A focused subscription AI tool for developers. " * 20
    return FetchedPage("https://example.test/story", "<html></html>", content)


def test_complete_research_pipeline_saves_analyzed_article():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    agent = ResearchAgent(
        llm=MockLLM(), search_provider=MockSearch(), rss_collector=EmptyCollector(),
        hn_collector=EmptyCollector(), page_fetcher=mock_fetch,
    )
    run_id = agent.run()
    with SessionLocal() as db:
        run = db.get(ResearchRun, run_id)
        article = db.query(Article).one()
        assert run.status == "completed"
        assert run.articles_saved == 1
        assert article.revenue is None
        assert article.url == "https://example.test/story"

