import re

_PRICE_RE = re.compile(
    r"(?:¥|￥|RMB|rmb)\s?(\d+(?:\.\d+)?)|"        # ¥99
    r"(\d+(?:\.\d+)?)\s*(?:元|块)|"                 # 159元
    r"到手\s*(\d+(?:\.\d+)?)",
    re.UNICODE,
)
_CN_NUM = {"零":0,"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
_CN_UNIT = {"十":10,"百":100,"千":1000}

def _cn_to_num(s: str) -> float | None:
    if s.isdigit():
        return float(s)
    total, unit, cur = 0, 1, 0
    for ch in reversed(s):
        if ch in _CN_UNIT:
            u = _CN_UNIT[ch]
            unit = u
            if cur == 0: cur = 1
        elif ch in _CN_NUM:
            cur = _CN_NUM[ch]
        else:
            return None
        total += cur * unit
    # 修正：简单中文数字（百/十 级）
    return total if any(c in _CN_UNIT for c in s) else None

def extract_prices(text: str) -> list[dict]:
    out = []
    for m in _PRICE_RE.finditer(text):
        grp = next((g for g in m.groups() if g), None)
        if not grp:
            continue
        val = _cn_to_num(grp)
        if val is None:
            continue
        # 过滤年份：前后紧跟“年”且值 > 1900
        span = text[max(0, m.start()-1): min(len(text), m.end()+2)]
        if val > 1900 and "年" in span:
            continue
        out.append({"amount": float(val), "raw": m.group(0)})
    return out

def parse_int(s) -> int:
    try:
        return int(re.sub(r"[^\d]", "", str(s))) or 0
    except Exception:
        return 0

_FLAGS = {
    "has_before_after": ["前后对比", "对比图", "使用前后", "before", "after"],
    "has_tutorial": ["教程", "步骤", "怎么用", "手法"],
    "has_comparison": ["对比", "横评", "vs", "和", "比较"],
    "has_ingredient": ["成分", "烟酰胺", "视黄醇", "a醇", "玻色因", "水杨酸"],
}

def content_flags(text: str) -> dict:
    low = text.lower()
    return {k: any(w in low for w in ws) for k, ws in _FLAGS.items()}
