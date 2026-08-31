from src.database import ContractDatabase


def test_reanalysis_replaces_child_records(tmp_path):
    database = ContractDatabase(tmp_path / "contracts.db")
    contract = {
        "id": "contract-1",
        "filename": "demo.txt",
        "contract_type": "Commercial Agreement",
        "summary": {},
        "overall_risk": "LOW",
    }
    database.insert_contract(contract)
    database.insert_clauses("contract-1", [{"clause_type": "Payment", "source_text": "pay"}])
    database.insert_obligations("contract-1", [{"party": "Vendor", "obligation": "deliver", "source_text": "shall deliver"}])
    database.insert_risks("contract-1", [{"title": "Risk", "source_text": "risk"}])

    database.insert_contract(contract)

    assert database.get_clauses("contract-1") == []
    assert database.get_obligations("contract-1") == []
    assert database.get_risks("contract-1") == []
