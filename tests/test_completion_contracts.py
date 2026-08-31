from src.clause_classifier import ClauseClassifier
from src.document_parser import DocumentParseError, parse_document
from src.obligation_extractor import ObligationExtractor
from src.summarizer import ContractSummarizer


def test_sample_contract_summary_extracts_required_facts():
    pages = parse_document("sample_contracts/demo_contract.txt")
    summary = ContractSummarizer().summarize(pages)

    assert summary["Contract Type"] == "Service Agreement"
    assert "ABC Technologies" in summary["Parties"]
    assert summary["Effective Date"] == "January 15, 2025"
    assert "New York" in summary["Governing Law"]
    assert "Automatic renewal" in summary["Renewal Terms"]


def test_analysis_records_include_source_and_missing_value_contract():
    clause = ClauseClassifier.classify_chunk("Payment terms: Party A shall pay fees.", page=2)
    obligations = ObligationExtractor.extract_obligations([{
        "text": "Party A shall pay fees.",
        "page": 2,
        "source_file": "contract.txt",
    }])

    assert clause["type"] == "Payment"
    assert clause["source"] == clause["source_text"]
    assert obligations[0]["source"] == "contract.txt"
    assert obligations[0]["deadline"] == "Not specified in the contract."


def test_missing_document_is_reported_as_parse_error(tmp_path):
    try:
        parse_document(tmp_path / "missing.txt")
    except DocumentParseError as exc:
        assert "could not be found" in str(exc)
    else:
        raise AssertionError("Expected a parse error for a missing document")