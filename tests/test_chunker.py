from src.chunker import ContractChunker


def test_chunk_text_preserves_metadata():
    chunks = ContractChunker(chunk_size=200, chunk_overlap=20).chunk_pages([
        {"page": 1, "text": "Sample contract. This agreement shall terminate upon notice. The Service Provider shall have unlimited liability for all losses.", "source": "demo.txt"}
    ], "contract123")

    assert len(chunks) > 0
    assert chunks[0]["contract_id"] == "contract123"
    assert chunks[0]["source_file"] == "demo.txt"
    assert chunks[0]["page"] == 1
