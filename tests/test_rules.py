from app.ai.rules import parse_nl_rule

def test_parse_nl_rule_amount():
    r = parse_nl_rule("flag transactions over $5000 within 3 days if repeated 2 times")
    assert "NLRule" in r.name
