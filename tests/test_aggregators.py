from marketx.schemas import Note, Features, Sellpoint, PriceMention, PainPoint, Sentiment, Persona
from marketx.config import ReportConfig
from marketx.aggregator.sellpoints import aggregate_sellpoints
from marketx.aggregator.preferences import aggregate_preferences
from marketx.aggregator.pricing import aggregate_pricing
from marketx.aggregator.persona import aggregate_persona

def note(i, likes):
    return Note.model_validate({
        "note_id": str(i), "platform": "p", "url": "u", "title": "t", "content": "c",
        "author": {"id": "a", "name": "n"},
        "publish_time": "2026-01-01T00:00:00", "crawl_time": "2026-01-02T00:00:00",
        "metrics": {"likes": likes, "collects": 0, "comments_count": 0, "shares": 0},
    })

def feats():
    return [
        Features(note_id="1", sellpoints=[Sellpoint(label="美白", category="功效", sentiment="pos"),
                                           Sellpoint(label="保湿", category="功效", sentiment="pos")],
                 sentiment=Sentiment(overall="pos"),
                 pain_points=[PainPoint(text="略刺激", category="刺激")],
                 price_mentions=[PriceMention(amount=99, context="日常价"),
                                 PriceMention(amount=199, context="性价比")],
                 persona=Persona(skin_type="油痘肌", age_range="25-30")),
        Features(note_id="2", sellpoints=[Sellpoint(label="美白", category="功效", sentiment="neg")],
                 sentiment=Sentiment(overall="neg"),
                 pain_points=[PainPoint(text="辣眼", category="刺激")],
                 price_mentions=[PriceMention(amount=99, context="日常价")],
                 persona=Persona(skin_type="干皮")),
    ]

def test_sellpoints_count_and_weight():
    notes = [note(1, 100), note(2, 10)]
    s = aggregate_sellpoints(notes, feats(), ReportConfig())
    by_label = {x["label"]: x for x in s["freq"]}
    assert by_label["美白"]["count"] == 2
    assert by_label["美白"]["weighted"] == 110   # 100 + 10
    assert {"category": "功效"} and s["coverage"] == 1.0

def test_preferences_sentiment_and_pain():
    p = aggregate_preferences(feats(), ReportConfig())
    assert p["sentiment"]["pos"] == 0.5 and p["sentiment"]["neg"] == 0.5
    pain = {x["category"]: x for x in p["painpoints"]}
    assert pain["刺激"]["count"] == 2

def test_pricing_band_and_coverage():
    pr = aggregate_pricing(feats(), ReportConfig())
    assert pr["median"] == 99.0
    assert pr["coverage"] == 1.0
    assert any(b["count"] >= 2 for b in pr["bands"])  # 99 出现两次

def test_pricing_low_coverage_flag():
    f = feats(); f[1] = Features(note_id="2")  # 去掉第二条的价格
    pr = aggregate_pricing(f, ReportConfig(confidence_threshold=0.9))
    assert pr["low_confidence"] is True

def test_persona_distribution():
    pe = aggregate_persona(feats(), ReportConfig())
    skin = {x["value"]: x["count"] for x in pe["skin_type"]}
    assert skin["油痘肌"] == 1 and skin["干皮"] == 1

def test_persona_coverage_with_identity_tags():
    from marketx.schemas import Features, Persona
    from marketx.aggregator.persona import aggregate_persona
    from marketx.config import ReportConfig
    feats = [
        Features(note_id="1", persona=Persona(identity_tags=["学生"])),
        Features(note_id="2", persona=Persona()),
        Features(note_id="3", persona=Persona(identity_tags=["宝妈"])),
    ]
    pe = aggregate_persona(feats, ReportConfig(confidence_threshold=0.9))
    assert pe["coverage"] == 2/3
    assert pe["low_confidence"] is True
