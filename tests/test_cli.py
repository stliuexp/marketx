from pathlib import Path
import marketx.cli as cli
from marketx.schemas import Note, Features

def _stub_collect(monkeypatch, raw_notes):
    def fake(self, keyword, limit):
        return raw_notes
    monkeypatch.setattr(cli.Orchestrator, "_collect_raw", fake)

def _stub_llm(monkeypatch, payload):
    class C:
        total_tokens = 0
        def extract_json(self, s, u): return payload
    monkeypatch.setattr(cli, "LLMClient", lambda cfg: C())

def test_cli_generates_report(tmp_path, monkeypatch):
    raw = [{
        "id": str(i), "title": "美白精华"+str(i), "content": "美白 ¥99 烟酰胺",
        "tags": ["美白"], "author": {"id": "a", "name": "n"},
        "time": "2026-01-01T00:00:00", "likes": i*10, "collects": 0,
        "comments_count": 0, "shares": 0, "image_count": 1, "has_video": False,
        "url": f"http://x/{i}",
    } for i in range(1, 13)]
    _stub_collect(monkeypatch, raw)
    _stub_llm(monkeypatch, {
        "sellpoints": [{"label": "美白", "category": "功效", "sentiment": "pos"}],
        "sentiment": {"overall": "pos"},
        "price_contexts": [{"amount": 99, "context": "日常价"}],
        "persona": {"skin_type": "油痘肌"},
        "evidence": [{"field": "sellpoints", "quote": "美白", "note_id": "1"}],
    })
    report_path = cli.run_pipeline("美白精华", limit=12, cache_dir=tmp_path,
                                   config=cli.Config(), rebuild=None)
    md = Path(report_path).read_text(encoding="utf-8")
    assert "市场情报报告" in md and "charts/heat.png" in md
    # 落盘齐全
    runs = list((tmp_path / "runs").iterdir())
    assert runs and (runs[0] / "features.json").exists()

def test_cli_rebuild_reuses_features(tmp_path, monkeypatch):
    # 先跑一次生成 features
    test_cli_generates_report(tmp_path, monkeypatch)
    run_id = next((tmp_path / "runs").iterdir()).name
    called = {"collect": False}
    monkeypatch.setattr(cli.Orchestrator, "_collect_raw",
                        lambda self, k, l: called.__setitem__("collect", True) or [])
    _stub_llm(monkeypatch, {"sentiment": {"overall": "neu"}})
    cli.run_pipeline("美白精华", limit=12, cache_dir=tmp_path,
                     config=cli.Config(), rebuild=run_id)
    assert called["collect"] is False  # rebuild 不重新采集
