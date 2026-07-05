from marketx.extractor.llm_extract import extract_features
from marketx.schemas import Note, PriceMention
from marketx.config import Taxonomies

class FakeClient:
    def __init__(self, payload): self.payload = payload; self.calls = 0
    def extract_json(self, s, u): self.calls += 1; return self.payload

def note(content="美白精华¥99，烟酰胺成分，油痘肌爱了", likes=10):
    return Note.model_validate({
        "note_id": "1", "platform": "xiaohongshu", "url": "u", "title": "t",
        "content": content, "author": {"id": "a", "name": "n"},
        "publish_time": "2026-01-01T00:00:00", "crawl_time": "2026-01-02T00:00:00",
        "metrics": {"likes": likes, "collects": 0, "comments_count": 0, "shares": 0},
        "comments": [{"text": "确实美白", "likes": 2}],
    })

def test_extract_merges_rule_prices_with_llm_context():
    payload = {
        "sellpoints": [{"label": "美白", "category": "功效", "sentiment": "pos"}],
        "sentiment": {"overall": "pos"},
        "pain_points": [{"text": "略刺激", "category": "刺激"}],
        "demands": ["提亮"],
        "price_contexts": [{"amount": 99, "context": "日常价"}],
        "persona": {"skin_type": "油痘肌"},
        "evidence": [{"field": "sellpoints", "quote": "美白", "note_id": "1"}],
    }
    c = FakeClient(payload)
    f = extract_features(note(), c, Taxonomies(sellpoint_categories=["功效"]))
    assert c.calls == 1                              # 单篇一次
    assert f.sellpoints[0].label == "美白"
    assert f.price_mentions[0].amount == 99.0        # 金额来自规则/LLM 一致
    assert f.price_mentions[0].context == "日常价"
    assert f.persona.skin_type == "油痘肌"
    assert f.evidence[0].field == "sellpoints"

def test_extract_resilient_to_partial_llm_output():
    c = FakeClient({})  # LLM 空返回
    f = extract_features(note("¥88"), c, Taxonomies())
    assert f.sellpoints == []
    assert f.price_mentions[0].amount == 88.0        # 规则兜底价格仍在

def test_llm_cannot_inject_fabricated_price():
    # 价格金额以规则为准：LLM 试图注入 999 必须被忽略
    c = FakeClient({"price_contexts": [{"amount": 999}]})
    f = extract_features(note("¥99"), c, Taxonomies())
    assert f.price_mentions == [PriceMention(amount=99.0)]
