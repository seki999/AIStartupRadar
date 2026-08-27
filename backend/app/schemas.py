from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class ArticleAnalysis(BaseModel):
    relevant: bool
    category: str | None = None
    company_name: str | None = None
    founder_name: str | None = None
    product_name: str | None = None
    summary: str
    business_model: str | None = None
    target_customer: str | None = None
    pricing: str | None = None
    revenue: str | None = None
    technology: list[str] = Field(default_factory=list)
    customer_acquisition: list[str] = Field(default_factory=list)
    key_insights: list[str] = Field(default_factory=list)
    solo_founder: bool | None = None
    solo_developer_score: int = Field(ge=1, le=10)
    opportunity_score: int = Field(ge=1, le=10)
    confidence_score: int = Field(ge=1, le=10)
    reason: str


class CandidateScore(BaseModel):
    relevant: bool
    score: int = Field(ge=1, le=10)


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    final_url: str | None
    title: str
    author: str | None
    source: str
    published_at: datetime | None
    collected_at: datetime
    content: str
    category: str | None
    company_name: str | None
    founder_name: str | None
    product_name: str | None
    summary: str
    business_model: str | None
    target_customer: str | None
    pricing: str | None
    revenue: str | None
    technology: list[str]
    customer_acquisition: list[str]
    key_insights: list[str]
    solo_founder: bool | None
    solo_developer_score: int
    opportunity_score: int
    confidence_score: int
    analysis_reason: str
    discovery_query: str | None
    created_at: datetime

    @field_serializer("published_at", "collected_at", "created_at")
    def serialize_utc(self, value: datetime | None):
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
