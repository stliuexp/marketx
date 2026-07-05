from marketx.extractor.rules import extract_prices, parse_int, content_flags

def test_price_yuan():
    assert {"amount": 99.0} in [{k: v for k, v in p.items() if k == "amount"} for p in extract_prices("只要¥99")]

def test_price_multi_and_chinese_unit():
    ps = extract_prices("一百出头，到手 159元，3位数")
    amounts = sorted(p["amount"] for p in ps)
    assert 159.0 in amounts

def test_price_ignores_year_like_numbers():
    # 2026 年份不应被当作价格
    ps = extract_prices("发布于2026年")
    assert all(p["amount"] != 2026 for p in ps)

def test_parse_int():
    assert parse_int("1,234") == 1234 and parse_int("x") == 0

def test_content_flags_keywords():
    f = content_flags("用了前后对比，成分是烟酰胺")
    assert f["has_before_after"] is True
    assert f["has_comparison"] is True
    assert f["has_ingredient"] is True
    assert f["has_tutorial"] is False
