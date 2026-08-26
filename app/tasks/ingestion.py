import uuid
from qdrant_client.http import models as qm
from app.core.celery_app import celery_app
from app.core.db import SessionLocal
from app.core.qdrant_client import qdrant_client, ensure_collection
from app.core.config import get_settings
from app.models.document import Document, ChunkMetadata, DocStatus
from app.services.pdf_parser import extract_pages
from app.services.chunking import structure_aware_chunk
from app.services.embeddings import embed_dense, build_sparse_vector, tokenize
settings=get_settings()
@celery_app.task(name='app.tasks.ingestion.ingest_document')
def ingest_document(document_id:str):
    db=SessionLocal()
    try:
        document=db.query(Document).filter(Document.id==uuid.UUID(document_id)).first()
        if document is None: return {'status':'error','reason':'document not found'}
        document.status=DocStatus.processing; db.commit(); ensure_collection()
        pages=extract_pages(document.file_path); chunks=structure_aware_chunk(pages)
        if not chunks:
            document.status=DocStatus.failed; document.error_message='No extractable text found in PDF'; db.commit(); return {'status':'failed'}
        texts=[c.text for c in chunks]; dense_vectors=embed_dense(texts); corpus=[tokenize(t) for t in texts]; points=[]
        for chunk,dv in zip(chunks,dense_vectors):
            sv=build_sparse_vector(chunk.text, corpus); pid=str(uuid.uuid4())
            points.append(qm.PointStruct(id=pid, vector={'dense':dv,'sparse':qm.SparseVector(indices=list(sv.keys()), values=list(sv.values()))}, payload={'doc_id':str(document.id),'doc_name':document.doc_name,'doc_type':document.doc_type.value,'section_label':chunk.section_label,'chunk_index':chunk.chunk_index,'page_number':chunk.page_number,'text':chunk.text}))
            db.add(ChunkMetadata(document_id=document.id,qdrant_point_id=pid,chunk_index=chunk.chunk_index,section_label=chunk.section_label,page_number=chunk.page_number,text_preview=chunk.text[:200]))
        qdrant_client.upsert(collection_name=settings.qdrant_collection, points=points)
        document.status=DocStatus.ready; document.num_chunks=len(chunks); db.commit(); return {'status':'ready','num_chunks':len(chunks)}
    except Exception as exc:
        db.rollback(); document=db.query(Document).filter(Document.id==uuid.UUID(document_id)).first()
        if document: document.status=DocStatus.failed; document.error_message=str(exc); db.commit()
        raise
    finally:
        db.close()
@celery_app.task(name='app.tasks.ingestion.refresh_idf_cache_task')
def refresh_idf_cache_task():
    from app.services.idf_cache import refresh_idf_cache
    db=SessionLocal()
    try: refresh_idf_cache(db)
    finally: db.close()
