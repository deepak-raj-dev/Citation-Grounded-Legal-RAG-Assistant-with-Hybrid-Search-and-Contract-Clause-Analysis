from fastapi import APIRouter
from app.schemas.contract import ClauseExtractionRequest, ClauseExtractionResponse, ContractCompareRequest, ContractCompareResponse
from app.services.clause_extraction import extract_clauses, compare_contracts
router=APIRouter(prefix='/api/contracts', tags=['contracts'])
@router.post('/clauses', response_model=ClauseExtractionResponse)
def get_clauses(payload:ClauseExtractionRequest): return ClauseExtractionResponse(document_id=payload.document_id, clauses=extract_clauses(payload.document_id))
@router.post('/compare', response_model=ContractCompareResponse)
def compare(payload:ContractCompareRequest): return ContractCompareResponse(document_id_a=payload.document_id_a, document_id_b=payload.document_id_b, comparison=compare_contracts(payload.document_id_a,payload.document_id_b))
