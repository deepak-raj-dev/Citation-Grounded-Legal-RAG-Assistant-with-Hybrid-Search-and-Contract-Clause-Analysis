from uuid import UUID
from typing import Dict, List
from qdrant_client.http import models as qm
from app.core.qdrant_client import qdrant_client
from app.core.config import get_settings
from app.services.embeddings import embed_dense
from app.services.reranking import rerank
from app.schemas.contract import ClauseHit, CLAUSE_TYPES
settings=get_settings()
CLAUSE_QUERIES={
    'termination':'conditions and notice period for terminating or ending this agreement',
    'indemnity':'indemnification obligations and who indemnifies whom against losses',
    'liability':'limitation of liability and maximum liability cap between parties',
    'arbitration':'dispute resolution and arbitration clause, seat and rules of arbitration',
    'confidentiality':'confidentiality obligations and non-disclosure of confidential information',
}
def _search_document_for_clause(document_id:UUID, clause_query:str, top_k:int=3):
    filt=qm.Filter(must=[qm.FieldCondition(key='doc_id', match=qm.MatchValue(value=str(document_id)))])
    results=qdrant_client.query_points(collection_name=settings.qdrant_collection,query=embed_dense([clause_query])[0],using='dense',limit=10,query_filter=filt,with_payload=True).points
    return rerank(clause_query,[{"point_id":str(p.id),**p.payload} for p in results])[:top_k]
def extract_clauses(document_id:UUID)->Dict[str,List[ClauseHit]]:
    out={}
    for ct in CLAUSE_TYPES:
        out[ct]=[ClauseHit(clause_type=ct,text=c.get('text',''),section_label=c.get('section_label'),page_number=c.get('page_number'),similarity_score=float(s)) for c,s in _search_document_for_clause(document_id, CLAUSE_QUERIES[ct])]
    return out
def compare_contracts(document_id_a:UUID, document_id_b:UUID):
    a=extract_clauses(document_id_a); b=extract_clauses(document_id_b)
    return {ct:{'a':a[ct],'b':b[ct]} for ct in CLAUSE_TYPES}
