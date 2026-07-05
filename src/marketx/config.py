from pathlib import Path
import yaml
from pydantic import BaseModel, Field

class LLMConfig(BaseModel):
    base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "MARKETX_LLM_KEY"
    model: str = "gpt-4o-mini"
    json_retry: int = 2

class CollectorConfig(BaseModel):
    request_interval: list[float] = Field(default_factory=lambda: [1.5, 4.0])
    max_concurrency: int = 2
    retries: int = 3

class ReportConfig(BaseModel):
    confidence_threshold: float = 0.30
    min_sample_for_dist: int = 10

class Taxonomies(BaseModel):
    sellpoint_categories: list[str] = Field(default_factory=list)
    painpoint_categories: list[str] = Field(default_factory=list)

class Config(BaseModel):
    llm: LLMConfig = Field(default_factory=LLMConfig)
    collector: CollectorConfig = Field(default_factory=CollectorConfig)
    report: ReportConfig = Field(default_factory=ReportConfig)
    taxonomies: Taxonomies = Field(default_factory=Taxonomies)

def load_config(path: Path | str) -> Config:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8") ) or {}
    return Config.model_validate(data)
