from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision='0001'; down_revision=None; branch_labels=None; depends_on=None
def upgrade():
    doc_type_enum=postgresql.ENUM('act','judgment','contract',name='doctype', create_type=False); doc_status_enum=postgresql.ENUM('pending','processing','ready','failed',name='docstatus', create_type=False)
    postgresql.ENUM('act','judgment','contract',name='doctype').create(op.get_bind(), checkfirst=True)
    postgresql.ENUM('pending','processing','ready','failed',name='docstatus').create(op.get_bind(), checkfirst=True)
    op.create_table('documents', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('doc_name', sa.String, nullable=False), sa.Column('doc_type', doc_type_enum, nullable=False), sa.Column('status', doc_status_enum, nullable=False, server_default='pending'), sa.Column('file_path', sa.String, nullable=False), sa.Column('num_chunks', sa.Integer, server_default='0'), sa.Column('error_message', sa.Text), sa.Column('created_at', sa.DateTime, server_default=sa.func.now()))
    op.create_table('chunk_metadata', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=False), sa.Column('qdrant_point_id', sa.String, nullable=False), sa.Column('chunk_index', sa.Integer, nullable=False), sa.Column('section_label', sa.String), sa.Column('page_number', sa.Integer), sa.Column('text_preview', sa.Text))
    op.create_table('query_logs', sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True), sa.Column('query_text', sa.Text, nullable=False), sa.Column('answer_text', sa.Text), sa.Column('top_rerank_score', sa.Float), sa.Column('abstained', sa.Integer, server_default='0'), sa.Column('created_at', sa.DateTime, server_default=sa.func.now()))
def downgrade():
    op.drop_table('query_logs'); op.drop_table('chunk_metadata'); op.drop_table('documents')
