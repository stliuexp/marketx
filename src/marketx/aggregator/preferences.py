from collections import Counter
from marketx.schemas import Features
from marketx.config import ReportConfig

def aggregate_preferences(features: list[Features], cfg: ReportConfig) -> dict:
    sent = Counter(f.sentiment.overall for f in features)
    total = len(features) or 1
    sentiment = {k: round(sent.get(k, 0) / total, 3) for k in ("pos", "neu", "neg")}
    # 卖点×情绪
    matrix = Counter()
    for f in features:
        for s in f.sellpoints:
            matrix[(s.label.lower(), s.sentiment)] += 1
    pain = Counter()
    used = 0
    for f in features:
        if f.pain_points:
            used += 1
        for p in f.pain_points:
            pain[p.category] += 1
    demands = Counter()
    for f in features:
        for d in f.demands:
            demands[d] += 1
    return {
        "sentiment": sentiment,
        "sellpoint_sentiment": [
            {"label": l, "sentiment": s, "count": c} for (l, s), c in matrix.most_common()
        ],
        "painpoints": [{"category": c, "count": n} for c, n in pain.most_common()],
        "demands": [{"demand": d, "count": n} for d, n in demands.most_common()],
        "coverage": used / total,
        "low_confidence": (used / total) < cfg.confidence_threshold,
    }
