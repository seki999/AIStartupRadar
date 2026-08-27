import json

from app.llm.client import LLMClient
from app.schemas import ArticleAnalysis, CandidateScore

STRICT_FACT_RULES = """
Never infer facts not explicitly stated in the supplied text. Missing revenue, pricing,
founder, user count, funding, or technology must be null or []. Scores must be integers 1-10.
Return only valid JSON matching the requested fields.
"""


class CandidateRanker:
    def __init__(self, client: LLMClient):
        self.client = client

    def score(self, title: str, description: str, source: str) -> CandidateScore:
        return self.client.json_completion(
            "You quickly screen startup research candidates. " + STRICT_FACT_RULES,
            f"Title: {title}\nSource: {source}\nDescription: {description[:2000]}\n"
            "Return {relevant: boolean, score: integer 1-10}.",
            CandidateScore,
        )


class ArticleAnalyzer:
    def __init__(self, client: LLMClient):
        self.client = client

    def analyze(self, title: str, content: str) -> ArticleAnalysis:
        fields = json.dumps(ArticleAnalysis.model_json_schema(), ensure_ascii=False)
        return self.client.json_completion(
            "You are a precise AI startup research analyst. " + STRICT_FACT_RULES,
            f"Analyze this article. Schema: {fields}\n\nTITLE: {title}\n\nARTICLE:\n{content}",
            ArticleAnalysis,
        )

