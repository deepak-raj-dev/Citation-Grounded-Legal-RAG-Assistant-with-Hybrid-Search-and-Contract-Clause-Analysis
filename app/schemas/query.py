from typing import Optional, List
from pydantic import BaseModel, Field
class QueryRequest(BaseModel):
    query:str=Field(..., min_length=3)
    doc_type:Optional[str]=None
    doc_name:Optional[str]=None
    top_k:int=5
class CitedChunk(BaseModel):
    doc_name:str; section_label:Optional[str]=None; page_number:Optional[int]=None; chunk_text:str; rerank_score:float
class QueryResponse(BaseModel):
    answer:str; citations:List[CitedChunk]; abstained:bool; cached:bool=False
