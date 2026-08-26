from typing import List, Tuple
from app.core.llm_client import get_llm_client
from app.core.config import get_settings
settings = get_settings()
ABSTAIN_MESSAGE = "I don't have enough information in the uploaded documents to answer this confidently."
SYSTEM_PROMPT = """You are a legal research assistant for Indian legal documents.
1. Answer ONLY from provided context.
2. Cite every factual claim as [doc_name, section, page].
3. If context is insufficient, say so.
4. Do not speculate.
"""
def build_context_block(reranked: List[Tuple[dict, float]]) -> str:
    return "\n\n---\n\n".join([
        f"[{c.get('doc_name','unknown')}, {c.get('section_label') or 'N/A'}, page {c.get('page_number','N/A')}]\n{c.get('text','')}" 
        for c, _ in reranked
    ])
def is_confident(reranked):
    return bool(reranked) and float(reranked[0][1]) >= settings.rerank_score_threshold
def generate_answer(query: str, reranked):
    if not is_confident(reranked):
        return ABSTAIN_MESSAGE
    ctx = build_context_block(reranked)
    prompt = f"Context chunks:\n{ctx}\n\nQuestion: {query}\n\nAnswer using only context above with inline citations in the format [doc_name, section, page]."
    return get_llm_client().generate(SYSTEM_PROMPT, prompt)
