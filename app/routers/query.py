import hashlib, json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.redis_client import redis_client
from app.core.config import get_settings
from app.models.document import QueryLog
from app.schemas.query import QueryRequest, QueryResponse, CitedChunk
from app.services.retrieval import retrieve_and_rerank
from app.services.generation import generate_answer, is_confident
from app.services.idf_cache import get_idf_lookup
router=APIRouter(prefix='/api/query', tags=['query']); settings=get_settings()
def _cache_key(payload:QueryRequest)->str: return 'query_cache:'+hashlib.sha256(f'{payload.query}|{payload.doc_type}|{payload.doc_name}'.encode()).hexdigest()
@router.post('', response_model=QueryResponse)
def run_query(payload:QueryRequest, db:Session=Depends(get_db)):
    key=_cache_key(payload); cached=redis_client.get(key)
    if cached:
        data=json.loads(cached); data['cached']=True; return QueryResponse(**data)
    reranked=retrieve_and_rerank(payload.query, get_idf_lookup(db), payload.doc_type, payload.doc_name); confident=is_confident(reranked); answer=generate_answer(payload.query, reranked)
    citations=[CitedChunk(doc_name=c.get('doc_name','unknown'),section_label=c.get('section_label'),page_number=c.get('page_number'),chunk_text=c.get('text',''),rerank_score=float(s)) for c,s in reranked] if confident else []
    db.add(QueryLog(query_text=payload.query, answer_text=answer, top_rerank_score=float(reranked[0][1]) if reranked else None, abstained=0 if confident else 1)); db.commit()
    response=QueryResponse(answer=answer, citations=citations, abstained=not confident, cached=False); redis_client.set(key, response.model_dump_json(), ex=settings.query_cache_ttl_seconds); return response
