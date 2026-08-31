from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"
VECTOR_STORE_DIR = PROJECT_ROOT / os.getenv("VECTORSTORE_PATH", os.getenv("VECTOR_STORE_PATH", "vectorstore"))
DATABASE_PATH = PROJECT_ROOT / os.getenv("DATABASE_PATH", "data/contracts.db")

MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))
DEFAULT_EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
DEFAULT_LLM_MODEL = os.getenv("LLM_MODEL", os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
LLM_PROVIDER = (os.getenv("LLM_PROVIDER") or "ollama").strip().lower()

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

HUMAN_REVIEW_DISCLAIMER = (
    "Human Review Required: This tool provides AI-assisted contract analysis for informational and review purposes only. "
    "It does not provide legal advice or constitute a final legal opinion. Identified risks, obligations, and interpretations "
    "should be reviewed by a qualified legal professional."
)

SUPPORTED_FILE_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
}

CLAUSE_TYPES = [
    "Payment",
    "Confidentiality",
    "Termination",
    "Liability",
    "Indemnity",
    "Intellectual Property",
    "Data Privacy",
    "Data Protection",
    "Governing Law",
    "Dispute Resolution",
    "Warranty",
    "Renewal",
    "Non-Compete",
    "Non-Solicitation",
    "Force Majeure",
    "Insurance",
    "Security",
    "Delivery",
    "Service Level Agreement",
    "Audit",
    "Compliance",
    "Assignment",
    "Confidential Information",
    "Other",
]
