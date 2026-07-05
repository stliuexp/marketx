from datetime import datetime
from marketx.schemas import Note, Metrics, Author, MediaInfo, Comment

def _parse_time(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", ""))
    except Exception:
        return datetime.now()

def _to_note(r: dict, platform: str, comments: list[dict]) -> Note | None:
    try:
        if not (r.get("title") or r.get("content") or r.get("author")
                or r.get("time") or r.get("publish_time")):
            return None
        m = r.get("metrics") or {}
        if not m and any(k in r for k in ("likes", "collects")):
            m = r
        return Note(
            note_id=str(r["id"]),
            platform=platform,
            url=r.get("url", ""),
            title=r.get("title", ""),
            content=r.get("content", ""),
            tags=r.get("tags", []) or [],
            author=Author(
                id=str((r.get("author") or {}).get("id", "")),
                name=(r.get("author") or {}).get("name", ""),
                desc=(r.get("author") or {}).get("desc", ""),
            ),
            publish_time=_parse_time(r.get("time") or r.get("publish_time")),
            crawl_time=datetime.now(),
            metrics=Metrics(
                likes=int(m.get("likes", 0) or 0),
                collects=int(m.get("collects", 0) or 0),
                comments_count=int(m.get("comments_count", 0) or 0),
                shares=int(m.get("shares", 0) or 0),
            ),
            comments=[Comment(text=str(c.get("text", "")), likes=int(c.get("likes", 0) or 0)) for c in comments],
            media=MediaInfo(
                image_count=int(r.get("image_count", 0) or 0),
                has_video=bool(r.get("has_video", False)),
            ),
        )
    except Exception:
        return None

def normalize(raw_notes: list[dict], comments_by_id: dict, platform: str) -> list[Note]:
    out = []
    for r in raw_notes:
        nid = str(r.get("id", ""))
        n = _to_note(r, platform, comments_by_id.get(nid, []))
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
