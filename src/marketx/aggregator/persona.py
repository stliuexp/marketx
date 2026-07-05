from collections import Counter
from marketx.schemas import Features
from marketx.config import ReportConfig

def _dist(features, attr):
    c = Counter()
    used = 0
    for f in features:
        val = getattr(f.persona, attr)
        if val:
            used += 1
            if isinstance(val, list):
                for v in val:
                    c[v] += 1
            else:
                c[val] += 1
    total = len(features) or 1
    return [{"value": v, "count": n} for v, n in c.most_common()], used / total

def aggregate_persona(features: list[Features], cfg: ReportConfig) -> dict:
    skin, _ = _dist(features, "skin_type")
    age, _ = _dist(features, "age_range")
    gender, _ = _dist(features, "gender")
    ident, used = _dist(features, "identity_tags")
    total = len(features) or 1
    return {
        "skin_type": skin, "age_range": age, "gender": gender, "identity_tags": ident,
        "coverage": used / total,
        "low_confidence": (used / total) < cfg.confidence_threshold,
    }
