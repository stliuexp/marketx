from datetime import datetime
from marketx.schemas import Note, Features, Metrics
from marketx.config import ReportConfig
from marketx.aggregator.heat import aggregate_heat

def mknote(i, likes, month="2026-01"):
    return Note.model_validate({
        "note_id": str(i), "platform": "xiaohongshu", "url": "u", "title": f"美白精华 {i}",
        "content": "美白", "tags": ["美白"],
        "author": {"id": "a", "name": "n"},
        "publish_time": f"{month}-{i%28+1:02d}T00:00:00",
        "crawl_time": "2026-02-01T00:00:00",
        "metrics": {"likes": likes, "collects": 0, "comments_count": 0, "shares": 0},
    })

def test_heat_basic():
    notes = [mknote(i, likes) for i, likes in enumerate([5,5,5,5,100], start=1)]
    feats = [Features(note_id=n.note_id) for n in notes]
    h = aggregate_heat(notes, feats, ReportConfig(min_sample_for_dist=3))
    assert h["sample_size"] == 5
    assert h["interaction"]["median"] == 5
    assert h["interaction"]["p90"] == 100
    assert "hot_score" in h and 0 <= h["hot_score"] <= 100
    assert h["top_words"]                         # 含热词

def test_heat_small_sample_skips_distribution():
    notes = [mknote(1, 5)]
    feats = [Features(note_id="1")]
    h = aggregate_heat(notes, feats, ReportConfig(min_sample_for_dist=10))
    assert h["interaction"] is None               # 样本不足
