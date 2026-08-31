from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from src.config import DATABASE_PATH


class ContractDatabase:
    def __init__(self, db_path: str | Path | None = None):
        self.db_path = Path(db_path) if db_path else Path(DATABASE_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.db_path))
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contracts (
                    id TEXT PRIMARY KEY,
                    filename TEXT,
                    contract_type TEXT,
                    upload_date TEXT,
                    page_count INTEGER,
                    summary TEXT,
                    overall_risk TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS clauses (
                    id TEXT PRIMARY KEY,
                    contract_id TEXT,
                    clause_type TEXT,
                    confidence REAL,
                    summary TEXT,
                    source_text TEXT,
                    page INTEGER
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS obligations (
                    id TEXT PRIMARY KEY,
                    contract_id TEXT,
                    party TEXT,
                    obligation TEXT,
                    deadline TEXT,
                    frequency TEXT,
                    consequence TEXT,
                    source_text TEXT,
                    page INTEGER
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS risks (
                    id TEXT PRIMARY KEY,
                    contract_id TEXT,
                    category TEXT,
                    severity TEXT,
                    title TEXT,
                    description TEXT,
                    reason TEXT,
                    confidence REAL,
                    source_text TEXT,
                    page INTEGER,
                    recommended_action TEXT
                )
                """
            )

    def insert_contract(self, contract: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM clauses WHERE contract_id = ?", (contract["id"],))
            conn.execute("DELETE FROM obligations WHERE contract_id = ?", (contract["id"],))
            conn.execute("DELETE FROM risks WHERE contract_id = ?", (contract["id"],))
            conn.execute(
                """
                INSERT OR REPLACE INTO contracts (id, filename, contract_type, upload_date, page_count, summary, overall_risk)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    contract["id"],
                    contract["filename"],
                    contract["contract_type"],
                    contract.get("upload_date"),
                    contract.get("page_count", 0),
                    json.dumps(contract.get("summary", {}), ensure_ascii=False),
                    contract.get("overall_risk"),
                ),
            )

    def insert_clauses(self, contract_id: str, clauses: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            for clause in clauses:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO clauses (id, contract_id, clause_type, confidence, summary, source_text, page)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        clause.get("id") or f"{contract_id}_clause_{len(self.get_clauses(contract_id)) + 1}",
                        contract_id,
                        clause.get("clause_type"),
                        clause.get("confidence", 0.0),
                        clause.get("summary"),
                        clause.get("source_text"),
                        clause.get("page", 0),
                    ),
                )

    def insert_obligations(self, contract_id: str, obligations: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            for obligation in obligations:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO obligations (id, contract_id, party, obligation, deadline, frequency, consequence, source_text, page)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        obligation.get("id") or f"{contract_id}_obligation_{len(self.get_obligations(contract_id)) + 1}",
                        contract_id,
                        obligation.get("party"),
                        obligation.get("obligation"),
                        obligation.get("deadline"),
                        obligation.get("frequency"),
                        obligation.get("consequence"),
                        obligation.get("source_text"),
                        obligation.get("page", 0),
                    ),
                )

    def insert_risks(self, contract_id: str, risks: list[dict[str, Any]]) -> None:
        with self._connect() as conn:
            for risk in risks:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO risks (id, contract_id, category, severity, title, description, reason, confidence, source_text, page, recommended_action)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        risk.get("id") or f"{contract_id}_risk_{len(self.get_risks(contract_id)) + 1}",
                        contract_id,
                        risk.get("category"),
                        risk.get("severity"),
                        risk.get("title"),
                        risk.get("description"),
                        risk.get("reason"),
                        risk.get("confidence", 0.0),
                        risk.get("source_text"),
                        risk.get("page", 0),
                        risk.get("recommended_action"),
                    ),
                )

    def get_contracts(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM contracts ORDER BY upload_date DESC").fetchall()
        return [dict(row) for row in rows]

    def get_contract(self, contract_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM contracts WHERE id = ?", (contract_id,)).fetchone()
        return dict(row) if row else None

    def get_clauses(self, contract_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM clauses WHERE contract_id = ? ORDER BY page", (contract_id,)).fetchall()
        return [dict(row) for row in rows]

    def get_obligations(self, contract_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM obligations WHERE contract_id = ? ORDER BY page", (contract_id,)).fetchall()
        return [dict(row) for row in rows]

    def get_risks(self, contract_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM risks WHERE contract_id = ? ORDER BY page", (contract_id,)).fetchall()
        return [dict(row) for row in rows]
