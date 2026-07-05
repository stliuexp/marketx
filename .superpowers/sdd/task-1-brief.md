## Task 1: 项目脚手架与配置

**Files:**
- Create: `pyproject.toml`
- Create: `src/marketx/__init__.py`
- Create: `src/marketx/config.py`
- Create: `tests/__init__.py`
- Create: `tests/test_config.py`

**Interfaces:**
- Produces: `load_config(path: Path | str) -> Config`；`Config`、`LLMConfig`、`CollectorConfig`、`ReportConfig`、`Taxonomies`。

- [ ] **Step 1: git init + .gitignore**

Run:
```powershell
git init
```
Create `.gitignore`:
```
__pycache__/
*.pyc
.venv/
*.egg-info/
.pytest_cache/
~/.marketx/
```
（首次提交在 Step 7，此时已有文件可提交。）

- [ ] **Step 2: 写 pyproject.toml**

Create `pyproject.toml`:
```toml
[project]
name = "marketx"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "pydantic>=2.6",
  "pyyaml",
  "typer",
  "rich",
  "matplotlib",
  "openai",
]
[project.scripts]
marketx = "marketx.cli:app"

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
```

- [ ] **Step 3: 写失败测试 `tests/test_config.py`**

```python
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
```

- [ ] **Step 4: 运行测试确认失败**

Run: `pytest tests/test_config.py -v`
Expected: FAIL（`marketx.config` 不存在）

- [ ] **Step 5: 实现 `src/marketx/__init__.py` 与 `src/marketx/config.py`**

`src/marketx/__init__.py`:
```python
__version__ = "0.1.0"
```

`src/marketx/config.py`:
```python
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
```

- [ ] **Step 6: 安装可编辑包并运行测试**

Run:
```powershell
pip install -e .; pip install pytest
pytest tests/test_config.py -v
```
Expected: 2 passed

- [ ] **Step 7: 提交**

```powershell
git add -A; git commit -m "feat: project scaffold and config loader"
```

---

