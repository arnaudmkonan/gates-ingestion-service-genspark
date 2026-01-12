"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2026-01-10

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension (already idempotent)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    
    # Create enum types (idempotent - only create if they don't exist)
    # This handles the case where init_db() was run previously
    # Note: We create them manually here, but SQLAlchemy will also try to create them
    # when processing table definitions. The create_type=False parameter should prevent
    # SQLAlchemy from creating them, but if it does, the DO blocks make it idempotent.
    op.execute("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'documentstatus') THEN
                CREATE TYPE documentstatus AS ENUM ('uploaded', 'queued', 'processing', 'completed', 'error');
            END IF;
        END $$;
    """)
    op.execute("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'jobstage') THEN
                CREATE TYPE jobstage AS ENUM ('upload', 'extract', 'normalize', 'vectorize');
            END IF;
        END $$;
    """)
    op.execute("""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'jobstatus') THEN
                CREATE TYPE jobstatus AS ENUM ('queued', 'running', 'completed', 'failed');
            END IF;
        END $$;
    """)
    
    # Create tenants table
    op.create_table(
        'tenants',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    
    # Create documents table
    op.create_table(
        'documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('collection', sa.String(255), nullable=True),
        sa.Column('original_filename', sa.String(512), nullable=False),
        sa.Column('storage_path', sa.String(1024), nullable=False),
        sa.Column('mime_type', sa.String(255), nullable=True),
        sa.Column('extension', sa.String(50), nullable=True),
        sa.Column('file_size_bytes', sa.Integer(), nullable=True),
        sa.Column('declared_doc_type', sa.String(100), nullable=True),
        sa.Column('inferred_doc_type', sa.String(100), nullable=True),
        sa.Column('status', postgresql.ENUM('uploaded', 'queued', 'processing', 'completed', 'error', name='documentstatus', create_type=False), nullable=False, server_default='uploaded'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )
    
    op.create_index('idx_documents_tenant_status', 'documents', ['tenant_id', 'status'])
    op.create_index('idx_documents_collection', 'documents', ['collection'])
    
    # Create ingestion_jobs table
    op.create_table(
        'ingestion_jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=False),
        sa.Column('stage', postgresql.ENUM('upload', 'extract', 'normalize', 'vectorize', name='jobstage', create_type=False), nullable=False),
        sa.Column('status', postgresql.ENUM('queued', 'running', 'completed', 'failed', name='jobstatus', create_type=False), nullable=False, server_default='queued'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
    )
    
    op.create_index('idx_jobs_document_stage', 'ingestion_jobs', ['document_id', 'stage'])
    op.create_index('idx_jobs_status', 'ingestion_jobs', ['status'])
    
    # Create raw_document_chunks table
    op.create_table(
        'raw_document_chunks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=False),
        sa.Column('sequence_index', sa.Integer(), nullable=False),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('chunk_type', sa.String(50), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_raw_chunks_document', 'raw_document_chunks', ['document_id', 'sequence_index'])
    
    # Create import_entries table
    op.create_table(
        'import_entries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=True),
        sa.Column('entry_reference', sa.String(255), nullable=True),
        sa.Column('country_of_import', sa.String(3), nullable=True),
        sa.Column('port_of_entry', sa.String(255), nullable=True),
        sa.Column('importer', sa.String(512), nullable=True),
        sa.Column('broker', sa.String(512), nullable=True),
        sa.Column('declarant', sa.String(512), nullable=True),
        sa.Column('entry_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('total_invoice_value', sa.Float(), nullable=True),
        sa.Column('currency', sa.String(3), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_import_entries_tenant', 'import_entries', ['tenant_id'])
    op.create_index('idx_import_entries_reference', 'import_entries', ['entry_reference'])
    
    # Create commercial_invoices table
    op.create_table(
        'commercial_invoices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=True),
        sa.Column('invoice_number', sa.String(255), nullable=True),
        sa.Column('invoice_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('seller', sa.String(512), nullable=True),
        sa.Column('buyer', sa.String(512), nullable=True),
        sa.Column('ship_to', sa.String(512), nullable=True),
        sa.Column('terms', sa.String(255), nullable=True),
        sa.Column('currency', sa.String(3), nullable=True),
        sa.Column('total_amount', sa.Float(), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_invoices_tenant', 'commercial_invoices', ['tenant_id'])
    op.create_index('idx_invoices_number', 'commercial_invoices', ['invoice_number'])
    
    # Create invoice_line_items table
    op.create_table(
        'invoice_line_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('invoice_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('commercial_invoices.id'), nullable=False),
        sa.Column('line_number', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('quantity', sa.Float(), nullable=True),
        sa.Column('uom', sa.String(50), nullable=True),
        sa.Column('unit_price', sa.Float(), nullable=True),
        sa.Column('total_price', sa.Float(), nullable=True),
        sa.Column('hts_code', sa.String(50), nullable=True),
        sa.Column('country_of_origin', sa.String(10), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_line_items_invoice', 'invoice_line_items', ['invoice_id'])
    
    # Create transport_documents table
    op.create_table(
        'transport_documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=True),
        sa.Column('transport_doc_type', sa.String(100), nullable=True),
        sa.Column('number', sa.String(255), nullable=True),
        sa.Column('carrier', sa.String(512), nullable=True),
        sa.Column('vessel_or_flight', sa.String(255), nullable=True),
        sa.Column('pol', sa.String(255), nullable=True),
        sa.Column('pod', sa.String(255), nullable=True),
        sa.Column('place_of_delivery', sa.String(255), nullable=True),
        sa.Column('shipper', sa.String(512), nullable=True),
        sa.Column('consignee', sa.String(512), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_transport_docs_tenant', 'transport_documents', ['tenant_id'])
    op.create_index('idx_transport_docs_number', 'transport_documents', ['number'])
    
    # Create parties table
    op.create_table(
        'parties',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('name', sa.String(512), nullable=False),
        sa.Column('role', sa.String(100), nullable=True),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('country', sa.String(3), nullable=True),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_parties_tenant_role', 'parties', ['tenant_id', 'role'])
    
    # Create document_chunks table (with vector)
    op.create_table(
        'document_chunks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('documents.id'), nullable=False),
        sa.Column('chunk_text', sa.Text(), nullable=False),
        sa.Column('embedding', Vector(1536), nullable=False),
        sa.Column('meta_data', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_chunks_document', 'document_chunks', ['document_id'])
    # Create vector index (idempotent - check if exists first)
    op.execute("""
        DO $$ BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_indexes 
                WHERE indexname = 'idx_chunks_embedding'
            ) THEN
                CREATE INDEX idx_chunks_embedding ON document_chunks 
                USING ivfflat (embedding vector_cosine_ops) 
                WITH (lists = 100);
            END IF;
        END $$;
    """)
    
    # Create events table
    op.create_table(
        'events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.id'), nullable=False),
        sa.Column('event_type', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(100), nullable=True),
        sa.Column('entity_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('payload', postgresql.JSONB(), nullable=True),
        sa.Column('processed', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index('idx_events_type_processed', 'events', ['event_type', 'processed'])
    op.create_index('idx_events_created', 'events', ['created_at'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('events')
    op.drop_table('document_chunks')
    op.drop_table('parties')
    op.drop_table('transport_documents')
    op.drop_table('invoice_line_items')
    op.drop_table('commercial_invoices')
    op.drop_table('import_entries')
    op.drop_table('raw_document_chunks')
    op.drop_table('ingestion_jobs')
    op.drop_table('documents')
    op.drop_table('tenants')
    
    # Drop enum types
    op.execute("DROP TYPE IF EXISTS jobstatus")
    op.execute("DROP TYPE IF EXISTS jobstage")
    op.execute("DROP TYPE IF EXISTS documentstatus")
    
    # Note: We don't drop the vector extension as it might be used by other databases
