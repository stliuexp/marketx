from datetime import datetime
from marketx.schemas import Note, Metrics, Author, MediaInfo, Comment


def _parse_time(value):
    # 真实 note 详情里 created_time 是毫秒级 epoch；search 里 time 多为 null
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(value / 1000.0 if value > 1e12 else value)
        except (OSError, ValueError, OverflowError):
            return datetime.now()
    try:
        return datetime.fromisoformat(str(value).replace("Z", ""))
    except Exception:
        return datetime.now()


def _to_int(v) -> int:
    try:
        return int(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return 0


def _to_note(r: dict, platform: str, comments: list) -> Note | None:
    try:
        nid = str(r.get("note_id") or r.get("id") or "")
        if not nid:
            return None
        title = r.get("title") or ""
        content = r.get("desc") if r.get("desc") is not None else r.get("content", "")
        # author 可能是字符串（真实）或对象（旧契约）
        a = r.get("author")
        if isinstance(a, dict):
            author = Author(id=str(a.get("id", "")), name=str(a.get("name", "")),
                            desc=str(a.get("desc", "")))
        else:
            author = Author(id=str(r.get("author_id", "")), name=str(a or ""), desc="")

        metrics_src = r.get("metrics") if isinstance(r.get("metrics"), dict) else r
        metrics = Metrics(
            likes=_to_int(metrics_src.get("likes", 0)),
            collects=_to_int(metrics_src.get("collects", 0)),
            comments_count=_to_int(r.get("comments_count", metrics_src.get("comments_count", 0))),
            shares=_to_int(metrics_src.get("shares", 0)),
        )
        media = MediaInfo(
            image_count=len(r.get("images") or []) if isinstance(r.get("images"), list)
            else _to_int(r.get("image_count", 0)),
            has_video=bool(r.get("has_video", False)),
        )
        return Note(
            note_id=nid,
            platform=platform,
            url=str(r.get("url", "")),
            title=str(title or ""),
            content=str(content or ""),
            tags=list(r.get("tags") or []),
            author=author,
            publish_time=_parse_time(r.get("created_time") or r.get("time")
                                     or r.get("publish_time")),
            crawl_time=datetime.now(),
            metrics=metrics,
            comments=[Comment(text=str(c.get("text", "")),
                              likes=_to_int(c.get("likes", 0))) for c in comments],
            media=media,
        )
    except Exception:
        return None


def normalize(raw_notes: list[dict], comments_by_id: dict, platform: str) -> list[Note]:
    out = []
    for r in raw_notes:
        if not isinstance(r, dict):
            continue
        nid = str(r.get("note_id") or r.get("id") or "")
        # 优先用 _collect_raw 直接挂在 note 上的评论列表；否则回退 comments_by_id
        c = r.get("comments")
        comments = c if isinstance(c, list) else comments_by_id.get(nid, [])
        n = _to_note(r, platform, comments)
        if n is not None:
            out.append(n)
    return out


def dedup(notes: list[Note]) -> list[Note]:
    best: dict[str, Note] = {}
    for n in notes:
        cur = best.get(n.note_id)
        if cur is None or _interaction(n) > _interaction(cur):
            best[n.note_id] = n
    return list(best.values())


def _interaction(n: Note) -> int:
    return n.metrics.likes + n.metrics.collects + n.metrics.comments_count
