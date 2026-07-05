def assemble_report(stats, narratives, chart_paths, meta, evidence_index) -> str:
    lines = []
    lines.append(f"# 《{meta['keyword']}》小红书市场情报报告\n")
    lines.append(f"> 生成于 {meta.get('crawled_at','-')} | 样本 {meta.get('sample_size','-')} | "
                 f"数据源 {meta.get('platform','-')} | 模型 {meta.get('model','-')} | ⚠️ 仅供参考\n")
    lines.append(f"## 0. 执行摘要与建议\n\n{narratives.get('summary','')}\n")
    sections = [
        ("1. 市场热度概览", "heat"),
        ("2. 产品卖点风向", "sellpoints"),
        ("3. 用户喜好与痛点", "preferences"),
        ("4. 价格带与定价信号", "pricing"),
        ("5. 人群画像", "persona"),
    ]
    for title, key in sections:
        bs = stats.get(key, {})
        flag = " 🔶 低置信" if bs.get("low_confidence") else ""
        lines.append(f"## {title}{flag}\n")
        lines.append(f"![{key}]({chart_paths.get(key,'')})\n")
        lines.append(narratives.get(key, "") + "\n")
        lines.append("**证据来源：**\n")
        for e in evidence_index:
            lines.append(f"- [{e['n']}] {e['title']} · 互动 {e.get('likes','-')} · {e.get('url','')}")
        lines.append("")
    lines.append("---\n*非全量样本，聚合统计仅供参考决策。*")
    return "\n".join(lines)
