#!/usr/bin/env python
import os, sys, uuid
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
from app.core.db import SessionLocal, Base, engine
from app.models.document import Document, DocType, DocStatus
from app.tasks.ingestion import ingest_document
SAMPLES=[('sample_ipc_theft_excerpt.pdf', DocType.act), ('sample_service_agreement.pdf', DocType.contract)]
Base.metadata.create_all(bind=engine); db=SessionLocal(); os.makedirs('uploaded_docs', exist_ok=True)
for filename,doc_type in SAMPLES:
    src=os.path.join(os.path.dirname(__file__),'..','samples',filename); dst=os.path.join('uploaded_docs',f'{uuid.uuid4()}_{filename}')
    with open(src,'rb') as s, open(dst,'wb') as d: d.write(s.read())
    document=Document(doc_name=filename, doc_type=doc_type, status=DocStatus.pending, file_path=dst); db.add(document); db.commit(); db.refresh(document); ingest_document(str(document.id)); print('Done', filename)
db.close()
