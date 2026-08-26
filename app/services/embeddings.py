import re
import zlib
from functools import lru_cache
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from app.core.config import get_settings
settings=get_settings()
@lru_cache
def get_dense_model(): return SentenceTransformer(settings.dense_model_name)
def embed_dense(texts:List[str])->List[List[float]]:
    return get_dense_model().encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()
def tokenize(text:str)->List[str]: return re.findall(r'[a-zA-Z0-9]+', text.lower())
def _term_to_id(term:str)->int: return zlib.crc32(term.encode('utf-8')) % (2**31)
def build_sparse_vector(text:str, corpus_tokenized:List[List[str]])->Dict[int,float]:
    bm25=BM25Okapi(corpus_tokenized); tokens=tokenize(text); tf={}
    for t in tokens: tf[t]=tf.get(t,0)+1
    vec={}
    for term,count in tf.items():
        idf=bm25.idf.get(term,0.0); weight=idf*count
        if weight>0: vec[_term_to_id(term)] = float(weight)
    return vec
def build_sparse_query_vector(query:str, idf_lookup:Dict[str,float])->Dict[int,float]:
    vec={}
    for term in tokenize(query):
        tid=_term_to_id(term)
        vec[tid]=vec.get(tid,0.0)+idf_lookup.get(term,1.0)
    return vec
def build_corpus_idf(all_texts:List[str])->Dict[str,float]:
    return dict(BM25Okapi([tokenize(t) for t in all_texts]).idf) if all_texts else {}

