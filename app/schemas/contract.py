from uuid import UUID
from typing import Dict, List, Optional
from pydantic import BaseModel
CLAUSE_TYPES=["termination","indemnity","liability","arbitration","confidentiality"]
class ClauseHit(BaseModel):
    clause_type:str; text:str; section_label:Optional[str]=None; page_number:Optional[int]=None; similarity_score:float
class ClauseExtractionRequest(BaseModel): document_id:UUID
class ClauseExtractionResponse(BaseModel): document_id:UUID; clauses:Dict[str,List[ClauseHit]]
class ContractCompareRequest(BaseModel): document_id_a:UUID; document_id_b:UUID
class ContractCompareResponse(BaseModel): document_id_a:UUID; document_id_b:UUID; comparison:Dict[str,Dict[str,List[ClauseHit]]]
