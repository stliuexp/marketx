from marketx.normalizer import normalize, dedup

def raw(id, likes=1, author="a", title="t", mtime=1783063822000):
    # 对齐 bb-browser xiaohongshu/note 真实结构
    return {
        "note_id": id, "title": title, "desc": "内容 " + id, "tags": ["x"],
        "author": author, "author_id": "aid_" + author,
        "likes": str(likes), "collects": "0", "comments_count": "0", "shares": "0",
        "created_time": mtime, "url": f"http://x/{id}",
        "comments": [{"text": "好", "likes": "2"}],
        "images": ["img1", "img2"],
    }

def test_normalize_basic():
    notes = normalize([raw("1", likes=5)], {}, "xiaohongshu")
    assert len(notes) == 1
    n = notes[0]
    assert n.note_id == "1" and n.metrics.likes == 5
    assert n.content == "内容 1"
    assert n.author.name == "a" and n.author.id == "aid_a"
    assert n.comments[0].text == "好" and n.comments[0].likes == 2
    assert n.media.image_count == 2

def test_normalize_skips_invalid_but_keeps_rest():
    notes = normalize([{"foo": "bar"}, raw("2")], {}, "xiaohongshu")
    assert [n.note_id for n in notes] == ["2"]

def test_normalize_string_metrics_and_ms_time():
    notes = normalize([raw("1", likes=12)], {}, "xiaohongshu")
    assert notes[0].metrics.likes == 12
    assert notes[0].publish_time.year == 2026  # 1783063822000 ms ≈ 2026-07

def test_normalize_falls_back_to_comments_by_id():
    r = raw("9")
    r.pop("comments")
    notes = normalize([r], {"9": [{"text": "外评", "likes": "4"}]}, "xiaohongshu")
    assert notes[0].comments[0].text == "外评"

def test_dedup_removes_same_id_keeps_higher_interaction():
    a = normalize([raw("1", likes=10)], {}, "xiaohongshu")[0]
    b = normalize([raw("1", likes=3)], {}, "xiaohongshu")[0]
    out = dedup([a, b])
    assert len(out) == 1 and out[0].metrics.likes == 10
