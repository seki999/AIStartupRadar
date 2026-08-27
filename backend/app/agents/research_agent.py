import logging
from datetime import datetime, timezone
from pathlib import Path

from filelock import FileLock, Timeout
from sqlalchemy import desc, select

from app.agents.query_planner import QueryPlanner
from app.collectors.base import Candidate, SearchProvider
from app.collectors.hackernews import HackerNewsCollector
from app.collectors.rss import RSSCollector
from app.core.config import PROJECT_DIR, Settings, get_settings, load_yaml
from app.db.models import Article, ResearchRun, RunSource, SearchQuery
from app.db.session import SessionLocal, init_db
from app.llm.analyzer import ArticleAnalyzer, CandidateRanker
from app.llm.client import LLMClient
from app.tools.url_tools import content_hash, normalize_url
from app.tools.web import fetch_page

logger = logging.getLogger("Agent")


class ResearchAgent:
    def __init__(
        self,
        settings: Settings | None = None,
        llm: LLMClient | None = None,
        search_provider: SearchProvider | None = None,
        rss_collector: RSSCollector | None = None,
        hn_collector: HackerNewsCollector | None = None,
        page_fetcher=fetch_page,
    ):
        self.settings = settings or get_settings()
        self.llm = llm or LLMClient(self.settings)
        if search_provider is None:
            from app.collectors.search import create_search_provider
            search_provider = create_search_provider(self.settings.search_provider, self.settings.brave_search_api_key)
        self.search_provider = search_provider
        self.rss = rss_collector or RSSCollector()
        self.hn = hn_collector or HackerNewsCollector()
        self.page_fetcher = page_fetcher
        self.config = load_yaml("agent.yaml")
        self.goals = load_yaml("research_goals.yaml")
        self.sources = load_yaml("sources.yaml")
        self.llm_calls = 0

    def run(self) -> int | None:
        init_db()
        lock_path = PROJECT_DIR / "data" / "agent.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with FileLock(lock_path, timeout=0):
                return self._run_locked()
        except Timeout:
            logger.warning("Another research run is already active")
            return None

    def _run_locked(self) -> int:
        started = datetime.now(timezone.utc)
        with SessionLocal() as db:
            run = ResearchRun(started_at=started, status="running")
            db.add(run)
            db.commit()
            db.refresh(run)
            run_id = run.id
        logger.info("Research run %d started", run_id)
        try:
            self._execute(run_id)
            status = "completed"
        except Exception as exc:
            logger.exception("Research run %d failed", run_id)
            self._add_error(run_id, f"Fatal: {exc}")
            status = "failed"
        with SessionLocal() as db:
            run = db.get(ResearchRun, run_id)
            run.finished_at = datetime.now(timezone.utc)
            run.duration_seconds = (run.finished_at - started).total_seconds()
            run.status = status
            db.commit()
        logger.info("Research run %d %s", run_id, status)
        return run_id

    def _execute(self, run_id: int) -> None:
        with SessionLocal() as db:
            recent = list(db.scalars(select(SearchQuery.query).order_by(desc(SearchQuery.created_at)).limit(30)))
        planner = QueryPlanner(self.llm)
        queries = planner.generate(self.goals, self.config["max_search_queries"], recent)
        self.llm_calls += 1
        candidates: list[Candidate] = []

        rss_items, rss_errors = self.rss.collect(self.sources.get("feeds", []))
        candidates.extend(rss_items)
        self._record_source(run_id, "RSS", len(rss_items))
        for error in rss_errors:
            self._add_error(run_id, error)

        hn_config = self.sources.get("hackernews", {})
        if hn_config.get("enabled", True):
            hn_items, hn_errors = self.hn.collect(hn_config.get("story_types", []), hn_config.get("items_per_type", 20))
            candidates.extend(hn_items)
            self._record_source(run_id, "Hacker News", len(hn_items))
            for error in hn_errors:
                self._add_error(run_id, error)

        for query in queries:
            try:
                results = self.search_provider.search(query["query"])
                candidates.extend(Candidate(
                    url=item.url, title=item.title, description=item.description,
                    source=self.search_provider.name, discovery_query=query["query"],
                ) for item in results)
                self._record_query(run_id, query, len(results))
            except Exception as exc:
                self._record_query(run_id, query, 0)
                self._add_error(run_id, f"Search {query['query']}: {exc}")

        unique = self._remove_known(candidates[: self.config["max_candidates"]])
        self._update_run(run_id, queries_generated=len(queries), candidates_found=len(candidates))
        if hasattr(self.llm, "status"):
            llm_status = self.llm.status()
            if not llm_status.get("connected"):
                self._add_error(run_id, f"LLM unavailable; candidate analysis skipped: {llm_status.get('error', 'unknown error')}")
                return
        ranker = CandidateRanker(self.llm)
        selected: list[Candidate] = []
        for candidate in unique:
            if self.llm_calls >= self.config["max_llm_calls"]:
                break
            try:
                score = ranker.score(candidate.title, candidate.description, candidate.source)
                self.llm_calls += 1
                logger.info("Candidate score %d: %s", score.score, candidate.title)
                if score.relevant and score.score >= self.config["stage_a_threshold"]:
                    selected.append(candidate)
                if len(selected) >= self.config["max_articles_per_run"]:
                    break
            except Exception as exc:
                self._add_error(run_id, f"Rank {candidate.url}: {exc}")

        analyzer = ArticleAnalyzer(self.llm)
        for candidate in selected:
            if self.llm_calls >= self.config["max_llm_calls"]:
                break
            try:
                page = self.page_fetcher(candidate.url, min(self.config["max_article_chars"], self.settings.max_article_chars))
                self._increment(run_id, "articles_fetched")
                digest = content_hash(page.content)
                if self._is_duplicate(candidate.url, page.final_url, digest):
                    self._increment(run_id, "duplicates_skipped")
                    continue
                analysis = analyzer.analyze(candidate.title, page.content)
                self.llm_calls += 1
                self._increment(run_id, "articles_analyzed")
                if analysis.relevant:
                    self._save_article(run_id, candidate, page.final_url, page.content, digest, analysis)
            except Exception as exc:
                logger.warning("Article failed %s: %s", candidate.url, exc)
                self._add_error(run_id, f"Article {candidate.url}: {exc}")

    def _remove_known(self, candidates: list[Candidate]) -> list[Candidate]:
        seen: set[str] = set()
        with SessionLocal() as db:
            known = set(db.scalars(select(Article.url))) | set(db.scalars(select(Article.final_url).where(Article.final_url.is_not(None))))
        result = []
        for candidate in candidates:
            normalized = normalize_url(candidate.url)
            if normalized not in seen and normalized not in known:
                candidate.url = normalized
                seen.add(normalized)
                result.append(candidate)
        return result

    def _is_duplicate(self, url: str, final_url: str, digest: str) -> bool:
        normalized_final = normalize_url(final_url)
        with SessionLocal() as db:
            return db.scalar(select(Article.id).where(
                (Article.url.in_([url, normalized_final])) | (Article.final_url.in_([url, normalized_final])) | (Article.content_hash == digest)
            )) is not None

    def _save_article(self, run_id, candidate, final_url, content, digest, analysis) -> None:
        with SessionLocal() as db:
            db.add(Article(
                research_run_id=run_id, url=candidate.url, final_url=normalize_url(final_url),
                title=candidate.title, source=candidate.source, published_at=candidate.published_at,
                content=content, category=analysis.category, company_name=analysis.company_name,
                founder_name=analysis.founder_name, product_name=analysis.product_name,
                summary=analysis.summary, business_model=analysis.business_model,
                target_customer=analysis.target_customer, pricing=analysis.pricing, revenue=analysis.revenue,
                technology=analysis.technology, customer_acquisition=analysis.customer_acquisition,
                key_insights=analysis.key_insights, solo_founder=analysis.solo_founder,
                solo_developer_score=analysis.solo_developer_score,
                opportunity_score=analysis.opportunity_score, confidence_score=analysis.confidence_score,
                analysis_reason=analysis.reason, content_hash=digest, discovery_query=candidate.discovery_query,
            ))
            run = db.get(ResearchRun, run_id)
            run.articles_saved += 1
            db.commit()
        logger.info("Article saved: %s", candidate.title)

    def _record_query(self, run_id: int, item: dict, count: int) -> None:
        with SessionLocal() as db:
            db.add(SearchQuery(research_run_id=run_id, query=item["query"], language=item["language"], provider=self.search_provider.name, results_count=count))
            db.commit()

    def _record_source(self, run_id: int, source: str, count: int) -> None:
        with SessionLocal() as db:
            db.add(RunSource(research_run_id=run_id, source=source, results_count=count))
            db.commit()

    def _add_error(self, run_id: int, message: str) -> None:
        with SessionLocal() as db:
            run = db.get(ResearchRun, run_id)
            run.errors = [*(run.errors or []), message]
            db.commit()

    def _increment(self, run_id: int, field: str) -> None:
        with SessionLocal() as db:
            run = db.get(ResearchRun, run_id)
            setattr(run, field, getattr(run, field) + 1)
            db.commit()

    def _update_run(self, run_id: int, **values) -> None:
        with SessionLocal() as db:
            run = db.get(ResearchRun, run_id)
            for key, value in values.items():
                setattr(run, key, value)
            db.commit()
