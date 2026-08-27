import json
import logging
import re
from typing import TypeVar

import httpx
from openai import OpenAI
from pydantic import BaseModel

from app.core.config import Settings, get_settings

logger = logging.getLogger("LLM")
T = TypeVar("T", bound=BaseModel)


class LLMClient:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self._client = OpenAI(
            base_url=self.settings.lm_studio_base_url,
            api_key=self.settings.lm_studio_api_key,
            timeout=120,
            max_retries=0,
        )
        self._model: str | None = self.settings.llm_model or None

    def model_name(self) -> str:
        if self._model:
            return self._model
        models = self._client.models.list().data
        if not models:
            raise RuntimeError("LM Studio has no loaded model")
        self._model = models[0].id
        return self._model

    def status(self) -> dict:
        try:
            return {"connected": True, "model": self.model_name(), "base_url": self.settings.lm_studio_base_url}
        except Exception as exc:
            return {"connected": False, "model": None, "base_url": self.settings.lm_studio_base_url, "error": str(exc)}

    def json_completion(self, system: str, user: str, schema: type[T]) -> T:
        response = self._client.chat.completions.create(
            model=self.model_name(),
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        content = response.choices[0].message.content or ""
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise ValueError("LLM did not return a JSON object")
        return schema.model_validate(json.loads(match.group(0)))

    def list_completion(self, system: str, user: str) -> list[dict]:
        response = self._client.chat.completions.create(
            model=self.model_name(), temperature=0.3,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        content = response.choices[0].message.content or ""
        parsed = json.loads(re.search(r"\{.*\}", content, re.DOTALL).group(0))
        return parsed.get("queries", [])
