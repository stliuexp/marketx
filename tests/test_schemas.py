from datetime import datetime
import pytest
from pydantic import ValidationError
from marketx.schemas import (
    Note, Features, Metrics, Sellpoint, PriceMention, PainPoint,
)

def _note(**kw):
    base = dict(
        note_id="x1", platform="xiaohongshu", url="http://x/1",
        title="t", content="c", tags=[], author={"id": "a", "name": "n"},
        publish_time="2026-01-01T00:00:00", crawl_time="2026-01-02T00:00:00",
        metrics={"likes": 10, "collects": 5, "comments_count": 2, "shares": 1},
        comments=[], media={"image_count": 3, "has_video": False},
    )
    base.update(kw)
    return Note.model_validate(base)

def test_note_roundtrip():
    n = _note()
    assert n.metrics.likes == 10
    assert n.media.image_count == 3

def test_features_all_optional_lists():
    f = Features(note_id="x1")
    assert f.sellpoints == [] and f.price_mentions == [] and f.evidence == []

def test_price_mention_requires_amount():
    with pytest.raises(ValidationError):
        PriceMention(context="日常价")  # amount 缺失

def test_sellpoint_sentiment_enum():
    s = Sellpoint(label="美白", category="功效", sentiment="pos")
    assert s.sentiment == "pos"
    with pytest.raises(ValidationError):
        Sellpoint(label="x", category="功效", sentiment="maybe")

def test_painpoint_has_category():
    p = PainPoint(text="辣眼睛", category="刺激")
    assert p.category == "刺激"
