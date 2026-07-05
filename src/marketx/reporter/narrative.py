import json
from marketx.llm_client import LLMClient

_SYSTEM = """你是市场分析师。基于给定的【统计数据 JSON】写中文解读，严格规则：
1) 所有数字必须原样引用自数据，禁止臆造或四舍五入改写。
2) 若数据中 low_confidence=true，必须写出"🔶 样本有限，仅供参考"。
3) 每条关键结论后用 [n] 标注证据脚注（n 来自证据池）。
4) 输出 JSON：{"text": "现状解读 → 关键发现(3-5条) → 可执行建议"}。"""

_SUMMARY_SYSTEM = """你是市场分析师。基于 5 个板块的统计摘要，输出"产品方向建议 + 定价区间建议"。
规则同上（数字原样引用、低置信提示）。输出 JSON：{"text": "..."}。"""

def _section(board: str, stats: dict, evidence_pool: dict, client: LLMClient, system: str) -> str:
    payload = {"board": board, "stats": stats.get(board, {}), "evidence_pool": evidence_pool}
    try:
        return (client.extract_json(system, json.dumps(payload, ensure_ascii=False)) or {}).get("text", "")
    except Exception:
        return "（本板块叙事生成失败，请查看上方统计数据。）"

def generate_narratives(stats: dict, evidence_pool: dict, client: LLMClient) -> dict[str, str]:
    sections = ["heat", "sellpoints", "preferences", "pricing", "persona"]
    out = {b: _section(b, stats, evidence_pool, client, _SYSTEM) for b in sections}
    payload = {"board": "summary", "stats": stats, "evidence_pool": evidence_pool}
    try:
        out["summary"] = (client.extract_json(_SUMMARY_SYSTEM, json.dumps(payload, ensure_ascii=False)) or {}).get("text", "")
    except Exception:
        out["summary"] = "（综合结论生成失败，请查看各板块数据。）"
    return out
