from datetime import datetime
from marketx.normalizer import normalize, dedup

def raw(id, likes=1, author="a", title="t", mtime="2026-01-01T00:00:00"):
    return {
        "id": id, "title": title, "content": "c", "tags": ["x"],
        "author": {"id": author, "name": author},
        "time": mtime, "likes": likes, "collects": 0,
        "comments_count": 0, "shares": 0, "image_count": 2, "has_video": False,
        "url": f"http://x/{id}",
    }

def test_normalize_basic():
    notes = normalize([raw("1", likes=5)], {"1": [{"text": "好", "likes": 2}]}, "xiaohongshu")
    assert len(notes) == 1
    n = notes[0]
    assert n.note_id == "1" and n.metrics.likes == 5
    assert n.comments[0].text == "好" and n.media.image_count == 2

def test_normalize_skips_invalid_but_keeps_rest():
    notes = normalize([{"id": "1"}, raw("2")], {}, "xiaohongshu")
    assert [n.note_id for n in notes] == ["2"]

def test_dedup_removes_same_id_keeps_higher_interaction():
    a = normalize([raw("1", likes=10)], {}, "xiaohongshu")[0]
    b = normalize([raw("1", likes=3)], {}, "xiaohongshu")[0]
    out = dedup([a, b])
    assert len(out) == 1 and out[0].metrics.likes == 10
