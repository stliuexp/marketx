from marketx.reporter.narrative import generate_narratives
from marketx.reporter.markdown import assemble_report

class FakeClient:
    def __init__(self, text): self.text = text
    def extract_json(self, s, u):
        return {"text": self.text}

def test_generate_narratives_one_call_per_section():
    c = FakeClient("解读文字")
    stats = {"heat": {}, "sellpoints": {}, "preferences": {}, "pricing": {}, "persona": {}}
    out = generate_narratives(stats, {}, c)
    assert set(out.keys()) == {"heat", "sellpoints", "preferences", "pricing", "persona", "summary"}
    assert out["heat"] == "解读文字"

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
