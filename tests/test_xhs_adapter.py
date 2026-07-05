import pytest
from marketx.collector.base import NoteRef
from marketx.collector.xhs_adapter import XhsAdapter, AuthError

def fake_runner(responses):
    calls = []
    def _run(args):
        calls.append(args)
        return responses.pop(0)
    return _run, calls

def test_search_returns_refs_from_result_notes():
    runner, calls = fake_runner([{
        "result": {"notes": [
            {"note_id": "a", "title": "t1", "url": "http://x/a"},
            {"note_id": "b", "title": "t2", "url": "http://x/b"},
        ]}
    }])
    ad = XhsAdapter(runner=runner)
    refs = ad.search("迷你主机", limit=2)
    assert refs == [NoteRef(note_id="a", title="t1", url="http://x/a"),
                    NoteRef(note_id="b", title="t2", url="http://x/b")]

def test_get_note_returns_unwrapped_result():
    runner, _ = fake_runner([{"result": {"note_id": "a", "title": "t", "desc": "正文"}}])
    ad = XhsAdapter(runner=runner)
    note = ad.get_note("http://x/a")
    assert note["note_id"] == "a" and note["desc"] == "正文"

def test_get_note_requires_url():
    ad = XhsAdapter(runner=lambda a: {})
    with pytest.raises(RuntimeError, match="URL"):
        ad.get_note("bare_note_id")

def test_get_comments_normalizes_and_sorts():
    runner, _ = fake_runner([{"result": {"comments": [
        {"content": "好评", "likes": "3"},
        {"content": "更赞", "likes": "10"},
    ]}}])
    ad = XhsAdapter(runner=runner)
    cs = ad.get_comments("http://x/a", top_k=5)
    assert cs[0]["text"] == "更赞" and cs[0]["likes"] == 10
    assert cs[1]["likes"] == 3

def test_get_comments_handles_list_result():
    runner, _ = fake_runner([{"result": [{"content": "c1", "likes": "1"}]}])
    ad = XhsAdapter(runner=runner)
    cs = ad.get_comments("http://x/a", top_k=5)
    assert cs[0]["text"] == "c1"

def test_auth_error_when_login_redirect():
    runner, _ = fake_runner([{"error": "login_required"}])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(AuthError):
        ad.search("x", limit=1)

def test_auth_error_on_not_logged_in_dict_format():
    runner, _ = fake_runner([{
        "error": {"message": "Not logged in"},
        "hint": "Please log in to https://www.xiaohongshu.com",
    }])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(AuthError):
        ad.search("迷你主机", limit=5)

def test_runtime_error_on_adapter_missing():
    runner, _ = fake_runner([{
        "success": False, "error": "Site adapter \"xiaohongshu/search\" not found",
    }])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(RuntimeError):
        ad.search("x", limit=1)

def test_default_runner_resolves_exe(monkeypatch):
    import marketx.collector.xhs_adapter as mod
    class FakeProc:
        returncode = 0
        stdout = '{"items": []}'
        stderr = ""
    monkeypatch.setattr(mod.shutil, "which", lambda name: r"C:\fake\bb-browser.CMD")
    captured = {}
    def fake_run(cmd, **kw):
        captured["cmd"] = cmd
        return FakeProc()
    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    data = mod.default_runner(["site", "xiaohongshu/search", "kw"])
    assert data == {"items": []}
    assert captured["cmd"][0] == r"C:\fake\bb-browser.CMD"
    assert captured["cmd"][-1] == "--json"

def test_default_runner_missing_exe(monkeypatch):
    import marketx.collector.xhs_adapter as mod
    monkeypatch.setattr(mod.shutil, "which", lambda name: None)
    with pytest.raises(RuntimeError, match="未找到 bb-browser"):
        mod.default_runner(["x"])
