import json
from typing import Dict
from sqlalchemy.orm import Session
from app.core.redis_client import redis_client
from app.models.document import ChunkMetadata
from app.services.embeddings import build_corpus_idf
IDF_CACHE_KEY='corpus_idf_lookup'; IDF_CACHE_TTL_SECONDS=600
def refresh_idf_cache(db:Session)->Dict[str,float]:
    previews=[c.text_preview for c in db.query(ChunkMetadata).all() if c.text_preview]
    idf=build_corpus_idf(previews); redis_client.set(IDF_CACHE_KEY, json.dumps(idf), ex=IDF_CACHE_TTL_SECONDS); return idf
def get_idf_lookup(db:Session)->Dict[str,float]:
    cached=redis_client.get(IDF_CACHE_KEY)
    return json.loads(cached) if cached else refresh_idf_cache(db)
