from __future__ import annotations

import json
import re
from typing import Any

import streamlit as st

from src.config import TOP_K_RESULTS, VECTOR_STORE_DIR
from src.llm_client import generate_text
from src.prompts import RAG_QA_PROMPT
from src.retriever import ContractRetriever
from src.vector_store import FAISSVectorStore
from ui.styles import empty_state, page_header, info_banner


INSUFFICIENT_CONTEXT = "The uploaded contract does not provide sufficient information to answer this question."


def _has_context_overlap(question: str, context: str) -> bool:
    question_terms = set(re.findall(r"[a-z]{4,}", question.lower()))
    context_terms = set(re.findall(r"[a-z]{4,}", context.lower()))
    return bool(question_terms & context_terms)


def render_chat_view(analysis: dict[str, Any]) -> None:
    page_header(
        "Ask Your Contract",
        "Ask questions and receive answers grounded in the uploaded contract.",
        "09 / ASK AI"
    )
    
    if not analysis:
        empty_state(
            "No Contract Available",
            "Upload and analyze a contract before asking questions.",
            "💬"
        )
        return

    # Suggested questions section
    st.markdown("### 💡 Suggested Questions")
    suggestions = [
        "What is the termination notice period?",
        "What are the payment obligations?",
        "Does the contract automatically renew?",
        "What are the confidentiality obligations?",
        "What are the key dates?",
        "Who are the parties to this contract?"
    ]
    
    cols = st.columns(3)
    suggestion = None
    for idx, (col, sug) in enumerate(zip(cols, suggestions)):
        with col:
            if st.button(f"💬 {sug[:25]}...", use_container_width=True, key=f"suggest_{idx}"):
                suggestion = sug

    # Question input
    st.markdown("### ❓ Ask a Question")
    question = st.text_area(
        "Question",
        value=suggestion or "",
        placeholder="Ask about clauses, obligations, dates, payment terms, or any contract-related question...",
        height=100,
        key="question_input"
    )

    if st.button("🚀 Get Answer", type="primary", use_container_width=True):
        if not question.strip():
            st.warning("⚠️ Please enter a question about the uploaded contract.")
            st.stop()
        
        try:
            with st.status("🔍 Searching contract...", expanded=True) as status:
                store = FAISSVectorStore(VECTOR_STORE_DIR)
                st.write("✓ Loading vector index")
                
                store.load_index(analysis["contract_id"])
                st.write("✓ Searching for relevant sections")
                
                retrieved = ContractRetriever(store).search(question, k=TOP_K_RESULTS)
                
                if not retrieved:
                    status.update(label="❌ Search complete", state="complete", expanded=False)
                    info_banner(
                        "No Relevant Content Found",
                        INSUFFICIENT_CONTEXT,
                        "warning"
                    )
                    st.stop()

                context = "\n\n".join(
                    f"Source: {item.get('source_file', 'Unknown')}; Page: {item.get('page', 0)}; Section: {item.get('section') or 'Unknown'}\n{item.get('text', '')}"
                    for item in retrieved
                )
                
                if not _has_context_overlap(question, context):
                    status.update(label="❌ Search complete", state="complete", expanded=False)
                    info_banner(
                        "Insufficient Context",
                        INSUFFICIENT_CONTEXT,
                        "warning"
                    )
                    st.stop()

                st.write("✓ Generating answer with AI")
                response = generate_text(
                    f"{RAG_QA_PROMPT}\n\nUser question: {question}\n\nContract context:\n{context}",
                    system_prompt="You are a cautious contract review assistant. Use only the supplied excerpts.",
                )
                
                try:
                    answer_data = json.loads(response)
                except json.JSONDecodeError:
                    answer_data = {"answer": response.strip()}
                
                answer = answer_data.get("answer") or INSUFFICIENT_CONTEXT
                status.update(label="✅ Answer generated", state="complete", expanded=False)
        
            # Display answer
            st.markdown("### 📝 AI Answer")
            st.markdown(
                f'''<div class="surface" style="background: linear-gradient(135deg, rgba(46, 216, 182, 0.05) 0%, rgba(46, 216, 182, 0.02) 100%); border-left: 4px solid var(--success);">
                    <p style="color: var(--text); line-height: 1.8; margin: 0;">{answer}</p>
                </div>''',
                unsafe_allow_html=True,
            )
            
            if answer != INSUFFICIENT_CONTEXT:
                col1, col2 = st.columns(2)
                with col1:
                    st.caption(f"📄 Source: {answer_data.get('source') or retrieved[0].get('source', 'Unknown')}")
                with col2:
                    st.caption(f"📄 Page: {answer_data.get('page') or retrieved[0].get('page', 0)}")
                st.caption("✓ Answer generated from retrieved contract evidence")
            
            # Show evidence sources
            st.markdown("### 📋 Evidence Sources")
            sources = retrieved[:3]
            for idx, source in enumerate(sources, 1):
                with st.expander(
                    f"📄 Source {idx}: {source.get('source_file', 'Unknown')} · Page {source.get('page', 0)}",
                    expanded=False
                ):
                    st.code(source.get("text", ""), language="text")
            
            if answer == INSUFFICIENT_CONTEXT:
                info_banner(
                    "Limited Evidence",
                    "The answer was based on limited contract evidence. Consider rephrasing your question.",
                    "warning"
                )
        
        except FileNotFoundError:
            st.error("❌ No vector index is available for this contract. Analyze the contract again.")
        except KeyError as e:
            st.error(f"❌ Contract data not found: {e}")
        except RuntimeError as exc:
            info_banner(
                "AI Service Unavailable",
                f"Local AI service is unavailable. Make sure Ollama is running and the configured model is installed.",
                "error"
            )
            st.caption(f"Technical details: {exc}")
