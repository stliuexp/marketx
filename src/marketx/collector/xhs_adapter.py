import subprocess
import json
import shutil
from marketx.collector.base import NoteRef

class AuthError(RuntimeError):
    pass

_LOGIN_HINTS = ("not logged in", "login", "auth", "登录", "未登录")

def default_runner(args: list[str]) -> dict:
    # Windows: npm 全局 bin 是 bb-browser.CMD，subprocess 不会自动补 PATHEXT，
    # 必须用 shutil.which 解析到真实可执行文件。
    exe = shutil.which("bb-browser") or shutil.which("bb-browser.cmd")
    if exe is None:
        raise RuntimeError(
            "未找到 bb-browser。请先运行：npm install -g bb-browser，"
            "并执行 `bb-browser site update` 拉取小红书适配器。"
        )
    proc = subprocess.run(
        [exe, *args, "--json"],
        capture_output=True, text=True, encoding="utf-8",
    )
    out = (proc.stdout or "").strip()
    if out:
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            pass
    raise RuntimeError(f"bb-browser 执行失败 (exit {proc.returncode})：{proc.stderr or out}")

class XhsAdapter:
    platform = "xiaohongshu"

    def __init__(self, runner=None):
        self._run = runner or default_runner

    def _check(self, data):
        # 兼容 bb-browser 的真实错误形态：
        #   {"error": {"message": "Not logged in"}, "hint": "..."}
        #   {"success": false, "error": "Site adapter ... not found"}
        if not isinstance(data, dict):
            return data
        err = data.get("error")
        failed = data.get("success") is False or bool(err)
        if not failed:
            return data
        msg = err.get("message", "") if isinstance(err, dict) else (err or "")
        low = str(msg).lower()
        if any(k in low for k in _LOGIN_HINTS):
            hint = data.get("hint", "")
            raise AuthError(
                "未登录小红书，请先在 Chrome 登录 https://www.xiaohongshu.com 后重试。"
                + (f"（{hint}）" if hint else "")
            )
        raise RuntimeError(f"bb-browser 返回错误：{msg or err}")

    def search(self, keyword: str, limit: int) -> list[NoteRef]:
        data = self._check(self._run(["site", "xiaohongshu/search", keyword]))
        items = data.get("items", [])[:limit]
        return [NoteRef(note_id=i["id"], title=i.get("title", "")) for i in items]

    def get_note(self, note_id: str) -> dict:
        return self._check(self._run(["site", "xiaohongshu/thread", note_id]))

    def get_comments(self, note_id: str, top_k: int) -> list[dict]:
        thread = self.get_note(note_id)
        comments = thread.get("comments") or []
        if not comments:  # 退化：eval 抓评论
            comments = self._check(
                self._run(["eval", f"window.__comments__('{note_id}')"])
            ).get("items", comments)
        return sorted(comments, key=lambda c: c.get("likes", 0), reverse=True)[:top_k]
