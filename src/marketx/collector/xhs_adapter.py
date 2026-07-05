import subprocess
import json
import shutil
import time
from marketx.collector.base import NoteRef

class AuthError(RuntimeError):
    pass

_LOGIN_HINTS = ("not logged in", "login", "auth", "登录", "未登录")
_TRANSIENT_HINTS = ("timed out", "timeout", "daemon", "busy", "rate limit", "econnreset", "network", "timeoutexpired")


def _err_msg(data) -> str:
    if not isinstance(data, dict):
        return ""
    err = data.get("error")
    if isinstance(err, dict):
        return str(err.get("message", ""))
    if isinstance(err, str):
        return err
    return ""


def default_runner(args: list[str], retries: int = 3, timeout: int = 60) -> dict:
    # Windows: npm 全局 bin 是 bb-browser.CMD，subprocess 不会自动补 PATHEXT，
    # 必须用 shutil.which 解析到真实可执行文件。
    exe = shutil.which("bb-browser") or shutil.which("bb-browser.cmd")
    if exe is None:
        raise RuntimeError(
            "未找到 bb-browser。请先运行：npm install -g bb-browser，"
            "并执行 `bb-browser site update` 拉取小红书适配器。"
        )
    last = ""
    for attempt in range(retries + 1):
        try:
            # errors="replace" 避免 bb-browser 在 Windows stderr 输出非 utf-8 字节时崩溃
            proc = subprocess.run(
                [exe, *args, "--json"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            last = f"超时（>{timeout}s）"
            if attempt < retries:
                time.sleep(2)
            continue
        out = (proc.stdout or "").strip()
        if out:
            try:
                data = json.loads(out)
            except json.JSONDecodeError:
                last = f"非 JSON 输出：{out[:120]}"
                if attempt < retries:
                    time.sleep(2)
                continue
            if isinstance(data, dict) and data.get("error"):
                low = _err_msg(data).lower()
                # 登录类错误不重试（重试也不会好），交给 _check 抛 AuthError
                if any(k in low for k in _LOGIN_HINTS):
                    return data
                # 瞬时错误（daemon 超时等）→ 重试
                if any(k in low for k in _TRANSIENT_HINTS) and attempt < retries:
                    last = _err_msg(data)
                    time.sleep(2)
                    continue
                # 其它错误（如适配器缺失）→ 直接返回交给 _check 抛 RuntimeError
                return data
            return data
        last = f"空输出 (exit {proc.returncode})：{(proc.stderr or '')[:120]}"
        if attempt < retries:
            time.sleep(2)
    raise RuntimeError(f"bb-browser 调用失败（重试 {retries} 次仍失败）：{last}")


class XhsAdapter:
    platform = "xiaohongshu"

    def __init__(self, runner=None, retries: int = 3):
        # runner 用于测试注入；默认走真实 default_runner（带重试/超时）
        self._run = runner or (lambda args: default_runner(args, retries=retries))

    def _check(self, data):
        if isinstance(data, dict) and data.get("error"):
            msg = _err_msg(data)
            low = msg.lower()
            if any(k in low for k in _LOGIN_HINTS):
                hint = data.get("hint", "")
                raise AuthError(
                    "未登录小红书，请先在 Chrome 登录 https://www.xiaohongshu.com 后重试。"
                    + (f"（{hint}）" if hint else "")
                )
            raise RuntimeError(f"bb-browser 返回错误：{msg or data['error']}")
        return data

    @staticmethod
    def _unwrap(data) -> dict:
        # bb-browser 真实响应包在 result 里
        if isinstance(data, dict) and isinstance(data.get("result"), (dict, list)):
            return data["result"]
        return data

    def search(self, keyword: str, limit: int) -> list[NoteRef]:
        data = self._unwrap(self._check(self._run(["site", "xiaohongshu/search", keyword])))
        items = data.get("notes") or data.get("items") or []
        out = []
        for i in items[:limit]:
            if not isinstance(i, dict):
                continue
            nid = i.get("note_id") or i.get("id")
            if not nid:
                continue
            out.append(NoteRef(note_id=str(nid), title=i.get("title", "") or "",
                               url=i.get("url", "") or ""))
        return out

    def get_note(self, ref: str) -> dict:
        # 取详情必须用含 xsec_token 的完整 URL（裸 note_id 会报 Missing xsec token）
        url = ref if isinstance(ref, str) else ""
        if not url.startswith("http"):
            raise RuntimeError("缺少笔记 URL（含 xsec_token），无法获取详情。请通过 search 取得 url。")
        data = self._unwrap(self._check(self._run(["site", "xiaohongshu/note", url])))
        return data if isinstance(data, dict) else {}

    def get_comments(self, ref: str, top_k: int) -> list[dict]:
        url = ref if isinstance(ref, str) else ""
        if not url.startswith("http"):
            return []
        data = self._unwrap(self._check(self._run(["site", "xiaohongshu/comments", url])))
        if isinstance(data, dict):
            comments = data.get("comments") or data.get("items") or []
        elif isinstance(data, list):
            comments = data
        else:
            comments = []
        norm = []
        for c in comments:
            if isinstance(c, dict):
                norm.append({"text": c.get("content") or c.get("text") or "",
                             "likes": int(c.get("likes") or 0)})
            else:
                norm.append({"text": str(c), "likes": 0})
        return sorted(norm, key=lambda c: c.get("likes", 0), reverse=True)[:top_k]
