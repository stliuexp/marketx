import subprocess
import json
from marketx.collector.base import NoteRef

class AuthError(RuntimeError):
    pass

def default_runner(args: list[str]) -> dict:
    proc = subprocess.run(
        ["bb-browser", *args, "--json"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"bb-browser failed: {proc.stderr}")
    return json.loads(proc.stdout)

class XhsAdapter:
    platform = "xiaohongshu"

    def __init__(self, runner=None):
        self._run = runner or default_runner

    def _check(self, data):
        if isinstance(data, dict) and data.get("error") in ("login_required", "auth"):
            raise AuthError("登录态失效，请在 Chrome 登录小红书后重试")
        return data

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
