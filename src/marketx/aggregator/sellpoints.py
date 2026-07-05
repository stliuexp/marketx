from collections import Counter
from marketx.schemas import Note, Features
from marketx.config import ReportConfig

_SYNONYMS = {}  # 可在 config.taxonomies 扩展；v1.0 仅小写归一

def _norm(label: str) -> str:
    return _SYNONYMS.get(label, label).lower().strip()

def aggregate_sellpoints(notes: list[Note], features: list[Features], cfg: ReportConfig) -> dict:
    by_note = {n.note_id: n.metrics.likes + n.metrics.collects for n in notes}
    count = Counter(); weighted = Counter(); cat = Counter()
    used = 0
    for f in features:
        if f.sellpoints:
            used += 1
        for s in f.sellpoints:
            lbl = _norm(s.label)
            count[lbl] += 1
            weighted[lbl] += by_note.get(f.note_id, 0)
            cat[s.category] += 1
    total = len(features) or 1
    freq = sorted(
        ({"label": l, "count": count[l], "weighted": weighted[l]} for l in count),
        key=lambda x: x["weighted"], reverse=True,
    )
    return {
        "freq": freq,
        "category_distribution": [{"category": c, "count": n} for c, n in cat.most_common()],
        "coverage": used / total,
        "low_confidence": (used / total) < cfg.confidence_threshold,
    }
