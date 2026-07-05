import re
from collections import Counter
from statistics import median
from marketx.schemas import Note, Features
from marketx.config import ReportConfig

def _pct(sorted_vals, p):
    if not sorted_vals:
        return 0
    k = max(0, min(len(sorted_vals) - 1, int(round(p / 100 * (len(sorted_vals) - 1)))))
    return sorted_vals[k]

def _interaction(n: Note) -> int:
    m = n.metrics
    return m.likes + m.collects + m.comments_count

def _hot_words(notes, top_k=10):
    stop = {"的","了","和","是","我","也","都","在","就","一个","真的","很","太"}
    c = Counter()
    for n in notes:
        for w in re.findall(r"[\u4e00-\u9fa5]{2,}", n.title + " " + "".join(n.tags)):
            if w not in stop:
                c[w] += 1
    return [{"word": w, "count": cnt} for w, cnt in c.most_common(top_k)]

def aggregate_heat(notes: list[Note], features: list[Features], cfg: ReportConfig) -> dict:
    n = len(notes)
    vals = sorted(_interaction(x) for x in notes)
    if n < cfg.min_sample_for_dist:
        interaction = None
    else:
        interaction = {
            "min": vals[0], "median": median(vals),
            "p75": _pct(vals, 75), "p90": _pct(vals, 90), "mean": sum(vals) / n,
        }
    p90 = _pct(vals, 90) if vals else 0
    hot_rate = (sum(1 for v in vals if v >= p90 and p90 > 0) / n) if n else 0
    # 时间趋势：按月聚合
    by_month = Counter()
    for x in notes:
        by_month[x.publish_time.strftime("%Y-%m")] += 1
    trend = [{"month": m, "count": c} for m, c in sorted(by_month.items())]
    recent_ratio = (sum(c for m, c in by_month.items()) / n) if n else 0
    mean = (sum(vals) / n) if n else 0
    hot_score = round(min(100, hot_rate * 100 * 0.4 + (mean / max(p90, 1)) * 30 + recent_ratio * 30), 1)
    return {
        "sample_size": n,
        "comment_total": sum(x.metrics.comments_count for x in notes),
        "interaction": interaction,
        "hot_rate": round(hot_rate, 3),
        "trend": trend,
        "hot_score": hot_score,
        "top_words": _hot_words(notes),
    }
