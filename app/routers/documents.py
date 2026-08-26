import os, uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.document import Document, DocType, DocStatus
from app.schemas.document import DocumentOut, DocumentUploadResponse
from app.tasks.ingestion import ingest_document
router=APIRouter(prefix='/api/documents', tags=['documents'])
UPLOAD_DIR='uploaded_docs'; os.makedirs(UPLOAD_DIR, exist_ok=True)
@router.post('/upload', response_model=DocumentUploadResponse)
def upload_document(file:UploadFile=File(...), doc_type:DocType=Form(...), db:Session=Depends(get_db)):
    if not file.filename.lower().endswith('.pdf'): raise HTTPException(status_code=400, detail='Only PDF files are supported')
    fid=str(uuid.uuid4()); path=os.path.join(UPLOAD_DIR, f'{fid}_{file.filename}')
    with open(path,'wb') as f: f.write(file.file.read())
    document=Document(doc_name=file.filename, doc_type=doc_type, status=DocStatus.pending, file_path=path)
    db.add(document); db.commit(); db.refresh(document); task=ingest_document.delay(str(document.id))
    return DocumentUploadResponse(document_id=document.id, task_id=task.id, message='Document accepted, ingestion started in background')
@router.get('', response_model=List[DocumentOut])
def list_documents(db:Session=Depends(get_db)): return db.query(Document).order_by(Document.created_at.desc()).all()
