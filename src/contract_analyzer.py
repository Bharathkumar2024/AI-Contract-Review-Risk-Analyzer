from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from src.chunker import ContractChunker
from src.clause_classifier import ClauseClassifier
from src.config import DEFAULT_EMBEDDING_MODEL, TOP_K_RESULTS, VECTOR_STORE_DIR
from src.database import ContractDatabase
from src.document_parser import parse_document
from src.embeddings import embed_texts
from src.logger import log_error, log_info
from src.obligation_extractor import ObligationExtractor
from src.risk_analyzer import RiskAnalyzer
from src.summarizer import ContractSummarizer
from src.text_processor import build_page_text
from src.vector_store import FAISSVectorStore


class ContractAnalyzer:
    def __init__(self, db_path: str | Path | None = None):
        self.db = ContractDatabase(db_path)

    def analyze_contract(self, file_path: str | Path, contract_id: str | None = None) -> dict[str, Any]:
        file_path = Path(file_path)
        contract_id = contract_id or str(uuid.uuid4())
        log_info(f"Starting analysis for {file_path.name} with contract_id {contract_id}")

        pages = parse_document(file_path)
        processed_pages = build_page_text(pages)
        chunks = ContractChunker().chunk_pages(processed_pages, contract_id)
        embeddings = embed_texts([chunk["text"] for chunk in chunks], DEFAULT_EMBEDDING_MODEL)

        vector_store = FAISSVectorStore(index_path=VECTOR_STORE_DIR)
        vector_store.create_index(len(embeddings[0]) if embeddings else 384)
        metadata = [{
            "contract_id": chunk["contract_id"],
            "chunk_id": chunk["chunk_id"],
            "page": chunk["page"],
            "source_file": chunk["source_file"],
            "section": chunk["section"],
            "text": chunk["text"],
        } for chunk in chunks]
        vector_store.add_chunks(embeddings, metadata)
        vector_store.save_index(contract_id)

        relevant_chunks = chunks[:TOP_K_RESULTS]
        summary = ContractSummarizer().summarize(processed_pages)
        clauses = [ClauseClassifier.classify_chunk(chunk["text"], chunk["page"]) for chunk in chunks]
        obligations = ObligationExtractor.extract_obligations(chunks)
        risks = RiskAnalyzer.detect_rules(chunks)
        overall_risk = RiskAnalyzer.overall_risk(risks)

        contract_record = {
            "id": contract_id,
            "filename": file_path.name,
            "contract_type": summary.get("Contract Type", "Commercial Agreement"),
            "upload_date": datetime.utcnow().isoformat(),
            "page_count": len(processed_pages),
            "summary": summary,
            "overall_risk": overall_risk,
        }
        self.db.insert_contract(contract_record)
        self.db.insert_clauses(contract_id, [{**clause, "summary": clause.get("explanation", "")} for clause in clauses])
        self.db.insert_obligations(contract_id, obligations)
        self.db.insert_risks(contract_id, risks)

        return {
            "contract_id": contract_id,
            "filename": file_path.name,
            "page_count": len(processed_pages),
            "summary": summary,
            "clauses": clauses,
            "obligations": obligations,
            "risks": risks,
            "overall_risk": overall_risk,
            "chunks": chunks,
            "vector_store": str(vector_store.index_path / contract_id),
        }
