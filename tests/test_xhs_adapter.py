import json
import pytest
from marketx.collector.base import NoteRef
from marketx.collector.xhs_adapter import XhsAdapter, AuthError

def fake_runner(responses):
    calls = []
    def _run(args):
        calls.append(args)
        return responses.pop(0)
    return _run, calls

def test_search_returns_refs():
    runner, calls = fake_runner([{
        "items": [{"id": "a", "title": "t1"}, {"id": "b", "title": "t2"}],
    }])
    ad = XhsAdapter(runner=runner)
    refs = ad.search("早C晚A", limit=2)
    assert refs == [NoteRef(note_id="a", title="t1"), NoteRef(note_id="b", title="t2")]

def test_get_note_returns_raw():
    runner, _ = fake_runner([{"id": "a", "title": "t", "content": "c"}])
    ad = XhsAdapter(runner=runner)
    note = ad.get_note("a")
    assert note["id"] == "a"

def test_get_comments_falls_back_when_thread_has_none():
    # thread 不含评论 -> 退化调用 eval，runner 第二次返回评论
    runner, calls = fake_runner([
        {"id": "a"},                       # get_note
        {"items": [{"text": "好评", "likes": 3}]},  # comments
    ])
    ad = XhsAdapter(runner=runner)
    cs = ad.get_comments("a", top_k=5)
    assert cs[0]["text"] == "好评"

def test_auth_error_when_login_redirect():
    runner, _ = fake_runner([{"error": "login_required"}])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(AuthError):
        ad.search("x", limit=1)
