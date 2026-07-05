import json
from pathlib import Path
from marketx.store import Store
from marketx.schemas import Note, Features

def test_new_run_creates_dirs(tmp_path):
    s = Store.new_run(tmp_path, "早C晚A", "xiaohongshu")
    assert s.root.exists()
    import re
    assert "xiaohongshu" in s.run_id                      # platform slug present
    assert re.search(r"\d{8}-\d{6}", s.run_id)            # timestamp prefix YYYYMMDD-HHMMSS
    assert s.charts_dir.exists()

def test_save_and_load_notes(tmp_path):
    s = Store.new_run(tmp_path, "kw", "xiaohongshu")
    n = Note.model_validate({
        "note_id": "1", "platform": "xiaohongshu", "url": "u", "title": "t",
        "content": "c", "author": {"id": "a", "name": "n"},
        "publish_time": "2026-01-01T00:00:00", "crawl_time": "2026-01-02T00:00:00",
        "metrics": {"likes": 1, "collects": 0, "comments_count": 0, "shares": 0},
    })
    s.save_notes([n])
    loaded = s.load_notes()
    assert loaded[0].note_id == "1"

def test_save_features_and_stats(tmp_path):
    s = Store.new_run(tmp_path, "kw", "xiaohongshu")
    s.save_features([Features(note_id="1"), Features(note_id="2")])
    assert len(s.load_features()) == 2
    s.save_stats({"meta": {"n": 2}})
    assert s.load_stats()["meta"]["n"] == 2

def test_save_report(tmp_path):
    s = Store.new_run(tmp_path, "kw", "xiaohongshu")
    p = s.save_report("# title\n正文")
    assert Path(p).read_text(encoding="utf-8").startswith("# title")
