from marketx.schemas import Note, Features
from marketx.config import Config
from marketx.aggregator import aggregate

def _notes():
    return [Note.model_validate({
        "note_id": str(i), "platform": "p", "url": "u", "title": "t"+str(i), "content": "c",
        "author": {"id": "a", "name": "n"},
        "publish_time": "2026-01-01T00:00:00", "crawl_time": "2026-01-02T00:00:00",
        "metrics": {"likes": i, "collects": 0, "comments_count": 0, "shares": 0},
    }) for i in range(1, 13)]

def test_aggregate_returns_all_boards_and_meta():
    notes = _notes()
    feats = [Features(note_id=n.note_id) for n in notes]
    stats = aggregate(notes, feats, Config())
    assert {"heat", "sellpoints", "preferences", "pricing", "persona", "meta"} <= stats.keys()
    assert stats["meta"]["sample_size"] == 12
    assert "coverages" in stats["meta"]
