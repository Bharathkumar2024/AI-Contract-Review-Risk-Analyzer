CONTRACT_SUMMARY_PROMPT = """
You are reviewing a contract for an internal human review workflow. Summarize the contract using only the supplied contract text.

Requirements:
- Return valid JSON with keys: contract_type, parties, effective_date, expiration_date, renewal_terms, payment_terms, termination_terms, governing_law, main_obligations, major_risks, executive_summary, plain_language_summary
- Extract facts only from the contract.
- If information is not found, set the value to 'Not specified in the contract.'.
- Clearly separate 'Extracted from contract' and 'AI interpretation' in the plain-language summary.
- Do not invent dates, parties, obligations, penalties, or legal conclusions.
- If the contract text does not contain enough evidence, return a conservative summary.
"""

CLAUSE_CLASSIFICATION_PROMPT = """
Classify the supplied contractual excerpt into relevant clause categories. Use only the provided text.

Return valid JSON with keys: clause_type, confidence, explanation, page, source_text.
- clause_type must be one of the supported categories: Payment, Confidentiality, Termination, Liability, Indemnity, Intellectual Property, Data Privacy, Data Protection, Governing Law, Dispute Resolution, Warranty, Renewal, Non-Compete, Non-Solicitation, Force Majeure, Insurance, Security, Delivery, Service Level Agreement, Audit, Compliance, Assignment, Confidential Information, Other.
- confidence must be a float from 0 to 1.
- explanation must explain the clause in plain language without legal certainty.
- page should be an integer if known, otherwise 0.
- When uncertain, use 'Other' with lower confidence.
"""

OBLIGATION_EXTRACTION_PROMPT = """
Extract contractual obligations from the contract section provided. Use only facts present in the text.

Return valid JSON as a list of objects with keys: party, obligation, deadline, frequency, consequence, page, source_text.
- If values are not specified, use 'Not specified in the contract.'.
- Do not invent missing obligations, deadlines, penalties, or consequences.
- Keep all extractions tied to the source text.
"""

RISK_ANALYSIS_PROMPT = """
Analyze the contract excerpt for potential issues that may warrant legal review.

Return valid JSON as a list of risk objects with keys: category, severity, title, description, reason, confidence, source_text, page, recommended_action.
- Category should be one of: Financial, Legal, Operational, Privacy, Security, Compliance, Liability, Intellectual Property, Payment, Termination, Commercial, Regulatory.
- Severity must be one of LOW, MEDIUM, HIGH, CRITICAL.
- Describe the issue as a potential risk rather than a proven violation.
- Cite the relevant text and explain why a human reviewer should assess it.
- If not supported by text, do not generate a risk.
"""

RAG_QA_PROMPT = """
Answer the user question using only the supplied contract context.

Rules:
1. Use only the provided contract excerpts.
2. If the information is not present in the context, respond with exactly: The uploaded contract does not provide sufficient information to answer this question.
3. Never invent clauses, dates, obligations, or penalties.
4. Do not claim legal certainty.
5. Cite relevant source pages.
6. Distinguish factual extraction from AI interpretation.
7. Keep the answer concise and source-grounded.

Return valid JSON with keys: answer, source, page, relevant_clause.
"""
