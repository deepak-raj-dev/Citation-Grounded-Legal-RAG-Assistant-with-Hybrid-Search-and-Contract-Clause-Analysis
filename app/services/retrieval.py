from typing import List, Optional, Dict
from qdrant_client.http import models as qm
from app.core.qdrant_client import qdrant_client
from app.core.config import get_settings
from app.services.embeddings import embed_dense, build_sparse_query_vector
from app.services.reranking import rerank
settings=get_settings()
def _build_filter(doc_type:Optional[str], doc_name:Optional[str]):
    cond=[]
    if doc_type: cond.append(qm.FieldCondition(key='doc_type', match=qm.MatchValue(value=doc_type)))
    if doc_name: cond.append(qm.FieldCondition(key='doc_name', match=qm.MatchValue(value=doc_name)))
    return qm.Filter(must=cond) if cond else None
def reciprocal_rank_fusion(rank_lists:List[List[str]], k:int=60)->Dict[str,float]:
    # RRF: score(d) = sum over lists of 1 / (k + rank(d)) for each list containing d.
    out={}
    for rank_list in rank_lists:
        for rank,point_id in enumerate(rank_list,start=1): out[point_id]=out.get(point_id,0.0)+1.0/(k+rank)
    return out
def hybrid_search(query:str,idf_lookup:Dict[str,float],doc_type:Optional[str]=None,doc_name:Optional[str]=None)->List[dict]:
    filt=_build_filter(doc_type,doc_name)
    dense=qdrant_client.query_points(collection_name=settings.qdrant_collection,query=embed_dense([query])[0],using='dense',limit=settings.dense_top_k,query_filter=filt,with_payload=True).points
    sparse_vec=build_sparse_query_vector(query,idf_lookup)
    if sparse_vec:
        sparse=qdrant_client.query_points(collection_name=settings.qdrant_collection,query=qm.SparseVector(indices=list(sparse_vec.keys()), values=list(sparse_vec.values())),using='sparse',limit=settings.sparse_top_k,query_filter=filt,with_payload=True).points
    else:
        sparse=[]
    dense_ids=[str(p.id) for p in dense]; sparse_ids=[str(p.id) for p in sparse]; fused=reciprocal_rank_fusion([dense_ids,sparse_ids], k=settings.rrf_k)
    payload={str(p.id):p.payload for p in dense}
    for p in sparse: payload.setdefault(str(p.id), p.payload)
    return [{"point_id":pid,"fused_score":score,**payload.get(pid,{})} for pid,score in sorted(fused.items(), key=lambda x:x[1], reverse=True)[:settings.dense_top_k]]
def retrieve_and_rerank(query:str,idf_lookup:Dict[str,float],doc_type:Optional[str]=None,doc_name:Optional[str]=None):
    return rerank(query, hybrid_search(query,idf_lookup,doc_type,doc_name))[:settings.final_top_k]
