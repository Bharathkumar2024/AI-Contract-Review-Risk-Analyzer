import pytest

from src.vector_store import FAISSVectorStore


def test_vector_store_rejects_mismatched_metadata(tmp_path):
    store = FAISSVectorStore(tmp_path)
    store.create_index(2)
    with pytest.raises(ValueError, match="counts"):
        store.add_chunks([[1.0, 0.0]], [])


def test_vector_store_round_trip_is_contract_scoped(tmp_path):
    store = FAISSVectorStore(tmp_path)
    store.create_index(2)
    store.add_chunks([[1.0, 0.0], [0.0, 1.0]], [
        {"contract_id": "a", "text": "alpha"},
        {"contract_id": "a", "text": "beta"},
    ])
    store.save_index("a")

    loaded = FAISSVectorStore(tmp_path)
    loaded.load_index("a")
    results = loaded.search([1.0, 0.0], k=5)

    assert len(results) == 2
    assert {item["contract_id"] for item in results} == {"a"}
