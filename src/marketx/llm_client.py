import json
import os
from marketx.config import LLMConfig

class LLMClient:
    def __init__(self, cfg: LLMConfig):
        self.cfg = cfg
        self.total_tokens = 0
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(
                base_url=self.cfg.base_url,
                api_key=os.environ.get(self.cfg.api_key_env, ""),
            )
        return self._client

    def _chat(self, system: str, user: str) -> str:
        resp = self._get_client().chat.completions.create(
            model=self.cfg.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        self.total_tokens += resp.usage.total_tokens if resp.usage else 0
        return resp.choices[0].message.content or ""

    def extract_json(self, system: str, user: str) -> dict:
        last_err = None
        for _ in range(self.cfg.json_retry + 1):
            try:
                raw = self._chat(system, user)
                return json.loads(raw)
            except Exception as e:  # 包含 JSON 解析失败与网络错误
                last_err = e
        raise RuntimeError(f"LLM JSON extraction failed after retries: {last_err}")
