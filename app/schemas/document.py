from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from app.models.document import DocType, DocStatus
class DocumentOut(BaseModel):
    id:UUID; doc_name:str; doc_type:DocType; status:DocStatus; num_chunks:int; created_at:datetime
    class Config: from_attributes=True
class DocumentUploadResponse(BaseModel):
    document_id:UUID; task_id:str; message:str
