from src.risk_analyzer import RiskAnalyzer


def test_detect_known_risk_phrase():
    chunks = [{
        "page": 4,
        "text": "The Service Provider shall have unlimited liability for all losses.",
        "source_file": "demo.pdf",
    }]
    risks = RiskAnalyzer.detect_rules(chunks)
    assert any(r["title"] == "Unlimited Liability" for r in risks)
    assert any(r["category"] == "Liability" for r in risks)
    assert any(r["severity"] in {"HIGH", "CRITICAL"} for r in risks)
