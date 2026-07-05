from pathlib import Path
from marketx.reporter.charts import render_charts

def _stats():
    return {
        "heat": {"trend": [{"month": "2026-01", "count": 5}], "top_words": [{"word": "美白", "count": 3}]},
        "sellpoints": {"freq": [{"label": "美白", "weighted": 100}], "category_distribution": [{"category": "功效", "count": 3}]},
        "preferences": {"sentiment": {"pos": 0.6, "neu": 0.2, "neg": 0.2}, "painpoints": [{"category": "刺激", "count": 2}]},
        "pricing": {"bands": [{"range": "50-100", "count": 3}]},
        "persona": {"skin_type": [{"value": "油痘肌", "count": 1}]},
    }

def test_render_charts_creates_pngs(tmp_path):
    paths = render_charts(_stats(), tmp_path)
    assert set(paths.keys()) == {"heat", "sellpoints", "preferences", "pricing", "persona"}
    for p in paths.values():
        assert Path(p).exists() and Path(p).suffix == ".png"

def test_render_charts_handles_empty(tmp_path):
    paths = render_charts({
        "heat": {"trend": [], "top_words": []},
        "sellpoints": {"freq": [], "category_distribution": []},
        "preferences": {"sentiment": {}, "painpoints": []},
        "pricing": {"bands": []},
        "persona": {"skin_type": []},
    }, tmp_path)
    assert all(Path(p).exists() for p in paths.values())  # 不崩即可

def test_render_charts_zero_sentiment_no_crash(tmp_path):
    # 情绪全 0（features 为空时的真实场景）pie 不能崩
    paths = render_charts({
        "heat": {"trend": [], "top_words": []},
        "sellpoints": {"freq": [], "category_distribution": []},
        "preferences": {"sentiment": {"pos": 0.0, "neu": 0.0, "neg": 0.0}, "painpoints": []},
        "pricing": {"bands": []},
        "persona": {"skin_type": []},
    }, tmp_path)
    assert Path(paths["preferences"]).exists()
