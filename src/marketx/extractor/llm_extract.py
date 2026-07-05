import json
from marketx.schemas import (
    Note, Features, Sellpoint, Sentiment, PainPoint, PriceMention,
    Persona, Evidence, ContentFlags,
)
from marketx.config import Taxonomies
from marketx.extractor.rules import extract_prices, content_flags
from marketx.llm_client import LLMClient

_SYSTEM = """你是市场情报抽取器。基于小红书笔记与评论，抽取结构化字段，严格输出 JSON。
规则：
1) sellpoints[].sentiment ∈ {pos,neu,neg}；category 必须从给定类目表选取。
2) pain_points[].category 必须从给定痛点类目表选取。
3) price_contexts[]：为每个出现的价格金额补充 context ∈ {日常价,活动价,到手价,性价比}；amount 必须与原文金额一致，禁止臆造。
4) persona：尽力从作者资料/正文/评论推断 skin_type 等标签，无则留空字符串。
5) evidence[]：为每个非空字段附一条原文引用 {field,quote,note_id}。
6) 缺失字段返回空数组/空对象，不要编造。"""

def _build_user(note: Note, tax: Taxonomies) -> str:
    bundle = {
        "note_id": note.note_id,
        "title": note.title,
        "content": note.content,
        "tags": note.tags,
        "author": {"desc": note.author.desc},
        "comments": [{"text": c.text} for c in note.comments],
        "rule_prices": [p["amount"] for p in extract_prices(note.content)],
        "content_flags": content_flags(note.content),
        "sellpoint_categories": tax.sellpoint_categories,
        "painpoint_categories": tax.painpoint_categories,
    }
    return "抽取 JSON：\n" + json.dumps(bundle, ensure_ascii=False)

def extract_features(note: Note, client: LLMClient, tax: Taxonomies) -> Features:
    data = {}
    try:
        data = client.extract_json(_SYSTEM, _build_user(note, tax)) or {}
    except Exception:
        data = {}

    # 价格：金额以规则为准，context 用 LLM 补充（按 amount 匹配）
    rule_prices = extract_prices(note.content)
    ctx_by_amount = {p.get("amount"): p.get("context", "")
                     for p in data.get("price_contexts", []) if isinstance(p, dict)}
    price_mentions = [
        PriceMention(amount=p["amount"], context=ctx_by_amount.get(p["amount"], ""))
        for p in rule_prices
    ]

    cf = content_flags(note.content)  # 规则初判，作为 content_elements
    flags = ContentFlags(**cf)

    try:
        sellpoints = [
            Sellpoint(**s) for s in data.get("sellpoints", [])
            if isinstance(s, dict) and {"label", "category", "sentiment"} <= s.keys()
        ]
        pain_points = [
            PainPoint(**p) for p in data.get("pain_points", [])
            if isinstance(p, dict) and {"text", "category"} <= p.keys()
        ]
        sent = data.get("sentiment", {}) or {}
        sentiment = Sentiment(overall=sent.get("overall", "neu"),
                              per_aspect=sent.get("per_aspect", {}))
        persona = Persona(**(data.get("persona", {}) or {}))
        evidence = [Evidence(**e) for e in data.get("evidence", [])
                    if isinstance(e, dict) and {"field", "quote", "note_id"} <= e.keys()]
        demands = list(data.get("demands", []) or [])
    except Exception:
        sellpoints, pain_points, sentiment = [], [], Sentiment()
        persona, evidence, demands = Persona(), [], []

    return Features(
        note_id=note.note_id,
        sellpoints=sellpoints,
        content_elements=flags,
        sentiment=sentiment,
        pain_points=pain_points,
        demands=demands,
        price_mentions=price_mentions,
        persona=persona,
        evidence=evidence,
    )
