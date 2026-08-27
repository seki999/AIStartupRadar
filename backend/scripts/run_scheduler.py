from pathlib import Path
import sys
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apscheduler.schedulers.blocking import BlockingScheduler  # noqa: E402

from app.agents.research_agent import ResearchAgent  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.logging import configure_logging  # noqa: E402


if __name__ == "__main__":
    configure_logging()
    settings = get_settings()
    if not settings.agent_enabled:
        print("Scheduler disabled by AGENT_ENABLED=false")
        raise SystemExit(0)
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(
        ResearchAgent().run,
        "interval",
        hours=settings.agent_interval_hours,
        id="research-agent",
        max_instances=1,
        coalesce=True,
        next_run_time=datetime.now(timezone.utc),
    )
    print(f"Scheduler started; interval={settings.agent_interval_hours} hours")
    scheduler.start()
