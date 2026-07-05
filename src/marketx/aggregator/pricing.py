from collections import Counter
from statistics import median
from marketx.schemas import Features
from marketx.config import ReportConfig

_BANDS = [(0, 50), (50, 100), (100, 200), (200, 400), (400, float("inf"))]

def aggregate_pricing(features: list[Features], cfg: ReportConfig) -> dict:
    amounts = [p.amount for f in features for p in f.price_mentions]
    used = sum(1 for f in features if f.price_mentions)
    total = len(features) or 1
    coverage = used / total
    if not amounts:
        return {"bands": [], "median": None, "p25": None, "p75": None,
                "context_distribution": [], "coverage": coverage,
                "low_confidence": coverage < cfg.confidence_threshold}
    bands = []
    for lo, hi in _BANDS:
        c = sum(1 for a in amounts if lo <= a < hi)
        if c:
            bands.append({"range": f"{lo}-{hi if hi != float('inf') else '+'}", "count": c})
    ctx = Counter(p.context for f in features for p in f.price_mentions if p.context)
    return {
        "bands": bands,
        "median": median(amounts),
        "p25": sorted(amounts)[max(0, int(0.25 * (len(amounts) - 1)))],
        "p75": sorted(amounts)[max(0, int(0.75 * (len(amounts) - 1)))],
        "context_distribution": [{"context": c, "count": n} for c, n in ctx.most_common()],
        "coverage": coverage,
        "low_confidence": coverage < cfg.confidence_threshold,
    }
