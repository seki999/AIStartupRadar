from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session

from app.agents.research_agent import ResearchAgent
from app.core.config import get_settings, load_yaml
from app.db.models import Article, ResearchRun, RunSource, SearchQuery
from app.db.session import SessionLocal
from app.llm.client import LLMClient
from app.schemas import ArticleOut

router = APIRouter(prefix="/api")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/health")
def health():
    return {"status": "ok", "service": "AIStartupRadar"}


@router.get("/llm/status")
def llm_status():
    return LLMClient().status()


@router.get("/agent/status")
def agent_status(db: Session = Depends(get_db)):
    settings = get_settings()
    last = db.scalar(select(ResearchRun).order_by(desc(ResearchRun.started_at)).limit(1))
    llm = LLMClient().status()
    if not settings.agent_enabled:
        status = "disabled"
    elif last and last.status == "running":
        status = "running"
    elif last and last.status == "failed":
        status = "error"
    else:
        status = "idle"
    last_time = as_utc(last.finished_at or last.started_at) if last else None
    return {
        "status": status,
        "enabled": settings.agent_enabled,
        "last_run": last_time,
        "next_run": last_time + timedelta(hours=settings.agent_interval_hours) if last_time and settings.agent_enabled else None,
        "current_model": llm.get("model"),
        "llm_connected": llm["connected"],
        "articles_found": last.candidates_found if last else 0,
        "articles_saved": last.articles_saved if last else 0,
        "errors": last.errors if last else [],
    }


@router.post("/agent/run", status_code=202)
def run_agent(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    running = db.scalar(select(ResearchRun.id).where(ResearchRun.status == "running").limit(1))
    if running:
        raise HTTPException(409, "A research run is already active")
    background_tasks.add_task(ResearchAgent().run)
    return {"accepted": True, "message": "Research run queued"}


@router.get("/research-runs")
def research_runs(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(ResearchRun)) or 0
    items = db.scalars(select(ResearchRun).order_by(desc(ResearchRun.started_at)).offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [serialize_run(item) for item in items], "total": total, "page": page, "page_size": page_size}


@router.get("/research-runs/{run_id}")
def research_run(run_id: int, db: Session = Depends(get_db)):
    run = db.get(ResearchRun, run_id)
    if not run:
        raise HTTPException(404, "Research run not found")
    data = serialize_run(run)
    data["queries"] = [
        {"query": item.query, "language": item.language, "provider": item.provider, "results_count": item.results_count}
        for item in db.scalars(select(SearchQuery).where(SearchQuery.research_run_id == run_id))
    ]
    data["sources"] = [
        {"source": item.source, "results_count": item.results_count}
        for item in db.scalars(select(RunSource).where(RunSource.research_run_id == run_id))
    ]
    data["articles"] = [
        {"id": item.id, "title": item.title, "source": item.source, "opportunity_score": item.opportunity_score}
        for item in db.scalars(select(Article).where(Article.research_run_id == run_id))
    ]
    return data


@router.get("/articles")
def articles(
    keyword: str | None = None,
    category: str | None = None,
    min_solo_score: int | None = Query(None, ge=1, le=10),
    min_opportunity_score: int | None = Query(None, ge=1, le=10),
    source: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort: str = "collected_at_desc",
    db: Session = Depends(get_db),
):
    filters = []
    if keyword:
        term = f"%{keyword}%"
        filters.append(Article.title.ilike(term) | Article.summary.ilike(term) | Article.company_name.ilike(term))
    if category:
        filters.append(Article.category == category)
    if min_solo_score:
        filters.append(Article.solo_developer_score >= min_solo_score)
    if min_opportunity_score:
        filters.append(Article.opportunity_score >= min_opportunity_score)
    if source:
        filters.append(Article.source == source)
    if date_from:
        filters.append(Article.collected_at >= date_from)
    if date_to:
        filters.append(Article.collected_at <= date_to)
    sort_columns = {
        "collected_at_desc": Article.collected_at.desc(),
        "opportunity_desc": Article.opportunity_score.desc(),
        "solo_desc": Article.solo_developer_score.desc(),
        "title_asc": Article.title.asc(),
    }
    if sort not in sort_columns:
        raise HTTPException(422, "Unsupported sort value")
    where = and_(*filters) if filters else True
    total = db.scalar(select(func.count()).select_from(Article).where(where)) or 0
    items = db.scalars(select(Article).where(where).order_by(sort_columns[sort]).offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [ArticleOut.model_validate(item) for item in items], "total": total, "page": page, "page_size": page_size}


@router.get("/articles/{article_id}", response_model=ArticleOut)
def article(article_id: int, db: Session = Depends(get_db)):
    item = db.get(Article, article_id)
    if not item:
        raise HTTPException(404, "Article not found")
    return item


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return {
        "total_articles": db.scalar(select(func.count()).select_from(Article)) or 0,
        "today_articles": db.scalar(select(func.count()).select_from(Article).where(Article.collected_at >= today)) or 0,
        "high_opportunity": db.scalar(select(func.count()).select_from(Article).where(Article.opportunity_score >= 7)) or 0,
        "solo_friendly": db.scalar(select(func.count()).select_from(Article).where(Article.solo_developer_score >= 7)) or 0,
        "categories": dict(db.execute(select(Article.category, func.count()).group_by(Article.category)).all()),
    }


@router.get("/settings")
def settings_view():
    settings = get_settings()
    sources = load_yaml("sources.yaml")
    agent = load_yaml("agent.yaml")
    return {
        "database": settings.database_url,
        "lm_studio_url": settings.lm_studio_base_url,
        "current_model": LLMClient().status().get("model"),
        "agent_interval_hours": settings.agent_interval_hours,
        "search_provider": settings.search_provider,
        "rss_feeds": sources.get("feeds", []),
        "max_articles_per_run": agent["max_articles_per_run"],
    }


def serialize_run(run: ResearchRun) -> dict:
    return {
        "id": run.id, "started_at": as_utc(run.started_at), "finished_at": as_utc(run.finished_at),
        "status": run.status, "queries_generated": run.queries_generated,
        "candidates_found": run.candidates_found, "articles_fetched": run.articles_fetched,
        "articles_analyzed": run.articles_analyzed, "articles_saved": run.articles_saved,
        "duplicates_skipped": run.duplicates_skipped, "errors": run.errors,
        "duration_seconds": run.duration_seconds,
    }


def as_utc(value: datetime | None) -> datetime | None:
    if value is not None and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value
