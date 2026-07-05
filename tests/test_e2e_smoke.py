import json
from pathlib import Path
import marketx.cli as cli
from marketx.config import Config

def test_e2e_rebuild_from_fixture(tmp_path, monkeypatch):
    # 准备一份落盘的 notes + features fixture
    store = cli.Store.new_run(tmp_path, "美白精华", "xiaohongshu")
    notes_json = [{
        "note_id": str(i), "platform": "xiaohongshu", "url": f"http://x/{i}",
        "title": "美白精华"+str(i), "content": "美白 ¥99 烟酰胺", "tags": ["美白"],
        "author": {"id": "a", "name": "n"},
        "publish_time": "2026-01-01T00:00:00", "crawl_time": "2026-01-02T00:00:00",
        "metrics": {"likes": i*5, "collects": 0, "comments_count": 0, "shares": 0},
        "comments": [], "media": {"image_count": 1, "has_video": False},
    } for i in range(1, 16)]
    store.save_notes([cli.Note.model_validate(n) for n in notes_json])
    feats = [cli.Features(note_id=n["note_id"]) for n in notes_json]
    store.save_features(feats)

    class C:
        total_tokens = 0
        def extract_json(self, s, u): return {"text": "解读"}
    monkeypatch.setattr(cli, "LLMClient", lambda cfg: C())

    p = cli.run_pipeline("美白精华", limit=15, cache_dir=tmp_path,
                         config=Config(), rebuild=store.run_id)
    md = Path(p).read_text(encoding="utf-8")
    assert "市场情报报告" in md
    assert all(f"charts/{k}.png" in md for k in ("heat","sellpoints","preferences","pricing","persona"))
    assert "证据来源" in md
