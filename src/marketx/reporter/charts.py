from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False


def _save(fig, out_dir: Path, name: str) -> str:
    p = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return str(p)


def _heat(stats, out_dir):
    fig, ax = plt.subplots()
    trend = stats.get("trend", [])
    if trend:
        ax.plot([t["month"] for t in trend], [t["count"] for t in trend], marker="o")
        ax.set_title("发布趋势"); ax.set_xlabel("月份"); ax.set_ylabel("笔记数")
    return _save(fig, out_dir, "heat")


def _sellpoints(stats, out_dir):
    fig, ax = plt.subplots()
    freq = stats.get("freq", [])
    if freq:
        labels = [f["label"] for f in freq][:10]
        vals = [f["weighted"] for f in freq][:10]
        ax.barh(labels[::-1], vals[::-1])
        ax.set_title("卖点声量(top, 互动加权)")
    return _save(fig, out_dir, "sellpoints")


def _preferences(stats, out_dir):
    fig, ax = plt.subplots()
    s = stats.get("sentiment", {})
    vals = [s.get(k, 0) for k in ("pos", "neu", "neg")]
    if any(v > 0 for v in vals):  # 全 0 时 pie 会抛 ValueError，必须跳过
        ax.pie(vals, labels=["正面", "中性", "负面"], autopct="%1.0f%%")
        ax.set_title("情绪占比")
    else:
        ax.set_title("情绪占比（无数据）")
        ax.axis("off")
    return _save(fig, out_dir, "preferences")


def _pricing(stats, out_dir):
    fig, ax = plt.subplots()
    bands = stats.get("bands", [])
    if bands:
        ax.bar([b["range"] for b in bands], [b["count"] for b in bands])
        ax.set_title("价格带分布"); ax.set_xlabel("价格区间(元)"); ax.set_ylabel("提及数")
    return _save(fig, out_dir, "pricing")


def _persona(stats, out_dir):
    fig, ax = plt.subplots()
    skin = stats.get("skin_type", [])
    if skin:
        ax.bar([s["value"] for s in skin], [s["count"] for s in skin])
        ax.set_title("肤质分布")
    return _save(fig, out_dir, "persona")


def render_charts(stats: dict, out_dir: Path) -> dict[str, str]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    return {
        "heat": _heat(stats.get("heat", {}), out_dir),
        "sellpoints": _sellpoints(stats.get("sellpoints", {}), out_dir),
        "preferences": _preferences(stats.get("preferences", {}), out_dir),
        "pricing": _pricing(stats.get("pricing", {}), out_dir),
        "persona": _persona(stats.get("persona", {}), out_dir),
    }
