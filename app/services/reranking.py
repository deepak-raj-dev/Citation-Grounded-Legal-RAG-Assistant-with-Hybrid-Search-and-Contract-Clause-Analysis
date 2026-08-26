from functools import lru_cache
from typing import List, Tuple
from sentence_transformers import CrossEncoder
from app.core.config import get_settings
settings=get_settings()
@lru_cache
def get_cross_encoder(): return CrossEncoder(settings.cross_encoder_model_name)
def rerank(query:str, candidates:List[dict])->List[Tuple[dict,float]]:
    if not candidates: return []
    scores=get_cross_encoder().predict([(query,c['text']) for c in candidates])
    scored=list(zip(candidates,scores)); scored.sort(key=lambda x:x[1], reverse=True); return scored
