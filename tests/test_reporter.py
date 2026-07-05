import json
from marketx.reporter.narrative import generate_narratives
from marketx.reporter.markdown import assemble_report

class FakeClient:
    def __init__(self, text): self.text = text
    def extract_json(self, s, u):
        return {"text": self.text}

class RecordingClient:
    def __init__(self): self.calls = []
    def extract_json(self, s, u):
        self.calls.append((s, u))
        return {"text": "解读文字"}

def test_generate_narratives_one_call_per_section():
    c = FakeClient("解读文字")
    stats = {"heat": {}, "sellpoints": {}, "preferences": {}, "pricing": {}, "persona": {}}
    out = generate_narratives(stats, {}, c)
    assert set(out.keys()) == {"heat", "sellpoints", "preferences", "pricing", "persona", "summary"}
    assert out["heat"] == "解读文字"

def test_summary_receives_full_stats():
    c = RecordingClient()
    stats = {"heat": {}, "sellpoints": {}, "preferences": {}, "pricing": {}, "persona": {}}
    generate_narratives(stats, {}, c)
    summary_user = c.calls[-1][1]
    payload = json.loads(summary_user)
    assert "heat" in payload["stats"]
    assert "pricing" in payload["stats"]
    assert payload["board"] == "summary"

def test_assemble_report_structure():
    md = assemble_report(
        stats={"heat": {"sample_size": 30}, "pricing": {"low_confidence": True}},
        narratives={"summary": "结论", "heat": "h", "sellpoints": "s", "preferences": "p",
                    "pricing": "pr", "persona": "pe"},
        chart_paths={"heat": "charts/heat.png", "sellpoints": "charts/sellpoints.png",
                     "preferences": "charts/preferences.png", "pricing": "charts/pricing.png",
                     "persona": "charts/persona.png"},
        meta={"keyword": "早C晚A", "sample_size": 30, "platform": "xiaohongshu",
              "model": "gpt-4o-mini", "crawled_at": "2026-07-04"},
        evidence_index=[{"n": 1, "title": "t", "likes": 10, "url": "http://x/1"}],
    )
    assert "市场情报报告" in md
    assert "⚠️ 仅供参考" in md
    assert "charts/heat.png" in md
    assert "🔶" in md  # 低置信标记
    assert "证据来源" in md
    assert md.count("http://x/1") == 1  # 证据列表只出现一次（附录），而非 5×
