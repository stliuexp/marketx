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

def test_auth_error_on_not_logged_in_dict_format():
    # bb-browser 真实形态：{"error": {"message": "Not logged in"}, "hint": "..."}
    runner, _ = fake_runner([{
        "error": {"message": "Not logged in"},
        "hint": "Please log in to https://www.xiaohongshu.com",
    }])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(AuthError):
        ad.search("迷你主机", limit=5)

def test_runtime_error_on_adapter_missing():
    # 适配器未安装的真实形态
    runner, _ = fake_runner([{
        "success": False, "error": "Site adapter \"xiaohongshu/search\" not found",
    }])
    ad = XhsAdapter(runner=runner)
    with pytest.raises(RuntimeError):
        ad.search("x", limit=1)

def test_default_runner_resolves_exe(monkeypatch):
    # 验证 Windows 上 default_runner 用 shutil.which 解析可执行文件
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
    assert captured["cmd"][0] == r"C:\fake\bb-browser.CMD"  # 解析后的真实路径
    assert captured["cmd"][-1] == "--json"

def test_default_runner_missing_exe(monkeypatch):
    import marketx.collector.xhs_adapter as mod
    monkeypatch.setattr(mod.shutil, "which", lambda name: None)
    with pytest.raises(RuntimeError, match="未找到 bb-browser"):
        mod.default_runner(["x"])
