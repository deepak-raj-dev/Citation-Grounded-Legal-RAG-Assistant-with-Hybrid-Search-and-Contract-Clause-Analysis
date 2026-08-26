import uuid, enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Enum, ForeignKey, Text, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.db import Base
class DocType(str, enum.Enum): act='act'; judgment='judgment'; contract='contract'
class DocStatus(str, enum.Enum): pending='pending'; processing='processing'; ready='ready'; failed='failed'
class Document(Base):
    __tablename__='documents'
    id=Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doc_name=Column(String, nullable=False)
    doc_type=Column(Enum(DocType, name='doctype'), nullable=False)
    status=Column(Enum(DocStatus, name='docstatus'), default=DocStatus.pending, nullable=False)
    file_path=Column(String, nullable=False)
    num_chunks=Column(Integer, default=0)
    error_message=Column(Text)
    created_at=Column(DateTime, default=datetime.utcnow)
    chunks=relationship('ChunkMetadata', back_populates='document', cascade='all, delete-orphan')
class ChunkMetadata(Base):
    __tablename__='chunk_metadata'
    id=Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id=Column(UUID(as_uuid=True), ForeignKey('documents.id'), nullable=False)
    qdrant_point_id=Column(String, nullable=False)
    chunk_index=Column(Integer, nullable=False)
    section_label=Column(String)
    page_number=Column(Integer)
    text_preview=Column(Text)
    document=relationship('Document', back_populates='chunks')
class QueryLog(Base):
    __tablename__='query_logs'
    id=Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_text=Column(Text, nullable=False)
    answer_text=Column(Text)
    top_rerank_score=Column(Float)
    abstained=Column(Integer, default=0)
    created_at=Column(DateTime, default=datetime.utcnow)
