from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    postgres_url:str='postgresql://legal:legal@postgres:5432/legalrag'
    redis_url:str='redis://redis:6379/0'
    query_cache_ttl_seconds:int=3600
    qdrant_host:str='qdrant'
    qdrant_port:int=6333
    qdrant_collection:str='legal_chunks'
    dense_model_name:str='BAAI/bge-small-en-v1.5'
    dense_dim:int=384
    cross_encoder_model_name:str='cross-encoder/ms-marco-MiniLM-L-6-v2'
    rerank_score_threshold:float=0.15
    chunk_token_size:int=512
    chunk_token_overlap:int=50
    dense_top_k:int=20
    sparse_top_k:int=20
    rrf_k:int=60
    final_top_k:int=5
    llm_provider:str='openai'
    openai_api_key:str='sk-changeme'
    openai_base_url:str='https://api.openai.com/v1'
    llm_model_name:str='gpt-4o-mini'
    celery_broker_url:str='redis://redis:6379/1'
    celery_result_backend:str='redis://redis:6379/2'
    class Config:
        env_file='.env'
@lru_cache
def get_settings(): return Settings()
