from pathlib import Path
import textwrap
from marketx.config import load_config, Config

def test_load_config_defaults(tmp_path):
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(textwrap.dedent("""
        llm:
          base_url: http://localhost:1234/v1
          api_key_env: MARKETX_LLM_KEY
          model: gpt-4o-mini
        collector:
          request_interval: [1.5, 4.0]
          max_concurrency: 2
          retries: 3
        report:
          confidence_threshold: 0.30
          min_sample_for_dist: 10
        taxonomies:
          sellpoint_categories: [功效, 质地, 成分, 价格, 包装]
          painpoint_categories: [刺激, 搓泥, 保湿不足, 过敏]
    """), encoding="utf-8")
    cfg = load_config(cfg_file)
    assert isinstance(cfg, Config)
    assert cfg.llm.model == "gpt-4o-mini"
    assert cfg.llm.api_key_env == "MARKETX_LLM_KEY"
    assert cfg.collector.request_interval == [1.5, 4.0]
    assert cfg.report.confidence_threshold == 0.30
    assert "功效" in cfg.taxonomies.sellpoint_categories

def test_load_config_minimal_uses_defaults(tmp_path):
    cfg_file = tmp_path / "c.yaml"
    cfg_file.write_text("llm: {model: x}", encoding="utf-8")
    cfg = load_config(cfg_file)
    assert cfg.llm.model == "x"
    assert cfg.llm.json_retry == 2  # 默认值
    assert cfg.collector.retries == 3
