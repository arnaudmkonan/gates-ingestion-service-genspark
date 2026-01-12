"""
SQLAlchemy models for G.A.T.E.S. Ingestion Service (Postgres)
Implements Medallion Architecture: Bronze (Raw), Silver (Normalized), Gold (Vectors/Features)
"""
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, Float, ForeignKey, JSON, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid
import enum


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


# Enums
class DocumentStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class JobStage(str, enum.Enum):
    UPLOAD = "upload"
    EXTRACT = "extract"
    NORMALIZE = "normalize"
    VECTORIZE = "vectorize"


class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ============================================================================
# BRONZE LAYER - Raw Ingestion
# ============================================================================

class Tenant(Base):
    """Multi-tenancy support"""
    __tablename__ = "tenants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    documents = relationship("Document", back_populates="tenant")


class Document(Base):
    """Bronze layer: raw document metadata"""
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    collection = Column(String(255), nullable=True)  # client, project, audit case
    
    # File info
    original_filename = Column(String(512), nullable=False)
    storage_path = Column(String(1024), nullable=False)
    mime_type = Column(String(255), nullable=True)
    extension = Column(String(50), nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    
    # Document classification
    declared_doc_type = Column(String(100), nullable=True)  # user-provided
    inferred_doc_type = Column(String(100), nullable=True)  # LLM-inferred
    
    # Processing status
    status = Column(SQLEnum(DocumentStatus, native_enum=True, values_callable=lambda x: [e.value for e in x]), default=DocumentStatus.UPLOADED)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    tenant = relationship("Tenant", back_populates="documents")
    jobs = relationship("IngestionJob", back_populates="document")
    raw_chunks = relationship("RawDocumentChunk", back_populates="document")
    
    __table_args__ = (
        Index("idx_documents_tenant_status", "tenant_id", "status"),
        Index("idx_documents_collection", "collection"),
    )


class IngestionJob(Base):
    """Job tracking for ingestion pipeline"""
    __tablename__ = "ingestion_jobs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    stage = Column(SQLEnum(JobStage, native_enum=True, values_callable=lambda x: [e.value for e in x]), nullable=False)
    status = Column(SQLEnum(JobStatus, native_enum=True, values_callable=lambda x: [e.value for e in x]), default=JobStatus.QUEUED)
    
    error_message = Column(Text, nullable=True)
    meta_data = Column(JSONB, nullable=True)  # stage-specific metadata
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="jobs")
    
    __table_args__ = (
        Index("idx_jobs_document_stage", "document_id", "stage"),
        Index("idx_jobs_status", "status"),
    )


class RawDocumentChunk(Base):
    """Bronze layer: raw extracted content chunks"""
    __tablename__ = "raw_document_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    sequence_index = Column(Integer, nullable=False)
    page_number = Column(Integer, nullable=True)
    chunk_type = Column(String(50), nullable=True)  # text, table, slide, sheet
    
    content = Column(Text, nullable=False)
    meta_data = Column(JSONB, nullable=True)  # coordinates, cell refs, etc.
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="raw_chunks")
    
    __table_args__ = (
        Index("idx_raw_chunks_document", "document_id", "sequence_index"),
    )


# ============================================================================
# SILVER LAYER - Normalized Customs Entities
# ============================================================================

class ImportEntry(Base):
    """Normalized import entry (e.g., CBP 7501 equivalent)"""
    __tablename__ = "import_entries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    entry_reference = Column(String(255), nullable=True)
    country_of_import = Column(String(3), nullable=True)  # ISO 3166-1 alpha-3
    port_of_entry = Column(String(255), nullable=True)
    
    importer = Column(String(512), nullable=True)
    broker = Column(String(512), nullable=True)
    declarant = Column(String(512), nullable=True)
    
    entry_date = Column(DateTime(timezone=True), nullable=True)
    total_invoice_value = Column(Float, nullable=True)
    currency = Column(String(3), nullable=True)  # ISO 4217
    
    meta_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("idx_import_entries_tenant", "tenant_id"),
        Index("idx_import_entries_reference", "entry_reference"),
    )


class CommercialInvoice(Base):
    """Normalized commercial invoice"""
    __tablename__ = "commercial_invoices"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    invoice_number = Column(String(255), nullable=True)
    invoice_date = Column(DateTime(timezone=True), nullable=True)
    
    seller = Column(String(512), nullable=True)
    buyer = Column(String(512), nullable=True)
    ship_to = Column(String(512), nullable=True)
    
    terms = Column(String(255), nullable=True)  # Incoterms
    currency = Column(String(3), nullable=True)
    total_amount = Column(Float, nullable=True)
    
    meta_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    line_items = relationship("InvoiceLineItem", back_populates="invoice")
    
    __table_args__ = (
        Index("idx_invoices_tenant", "tenant_id"),
        Index("idx_invoices_number", "invoice_number"),
    )


class InvoiceLineItem(Base):
    """Invoice line items"""
    __tablename__ = "invoice_line_items"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("commercial_invoices.id"), nullable=False)
    
    line_number = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    
    quantity = Column(Float, nullable=True)
    uom = Column(String(50), nullable=True)  # unit of measure
    unit_price = Column(Float, nullable=True)
    total_price = Column(Float, nullable=True)
    
    hts_code = Column(String(50), nullable=True)  # filled by HTS classifier agent
    country_of_origin = Column(String(10), nullable=True)  # ISO country codes or country names
    
    meta_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    invoice = relationship("CommercialInvoice", back_populates="line_items")
    
    __table_args__ = (
        Index("idx_line_items_invoice", "invoice_id"),
    )


class TransportDocument(Base):
    """Transport documents (bill of lading, air waybill, etc.)"""
    __tablename__ = "transport_documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True)
    
    transport_doc_type = Column(String(100), nullable=True)  # bill_of_lading, airway_bill
    number = Column(String(255), nullable=True)
    
    carrier = Column(String(512), nullable=True)
    vessel_or_flight = Column(String(255), nullable=True)
    
    pol = Column(String(255), nullable=True)  # port of loading
    pod = Column(String(255), nullable=True)  # port of discharge
    place_of_delivery = Column(String(255), nullable=True)
    
    shipper = Column(String(512), nullable=True)
    consignee = Column(String(512), nullable=True)
    
    meta_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("idx_transport_docs_tenant", "tenant_id"),
        Index("idx_transport_docs_number", "number"),
    )


class Party(Base):
    """Generic party entity (importer, exporter, broker, carrier, etc.)"""
    __tablename__ = "parties"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String(512), nullable=False)
    role = Column(String(100), nullable=True)  # importer, exporter, broker, carrier, notify_party
    address = Column(Text, nullable=True)
    country = Column(String(3), nullable=True)
    
    meta_data = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("idx_parties_tenant_role", "tenant_id", "role"),
    )


# ============================================================================
# GOLD LAYER - Vector Store & Events
# ============================================================================

class DocumentChunk(Base):
    """Gold layer: vectorized document chunks for semantic search"""
    __tablename__ = "document_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    
    chunk_text = Column(Text, nullable=False)
    embedding = Column(Vector(1536), nullable=False)  # pgvector
    
    meta_data = Column(JSONB, nullable=True)  # doc_type, section, page, invoice_id, line_item_id
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("idx_chunks_document", "document_id"),
        # Vector index for similarity search
        Index(
            "idx_chunks_embedding",
            "embedding",
            postgresql_using="ivfflat",
            postgresql_with={"lists": 100},
            postgresql_ops={"embedding": "vector_cosine_ops"}
        ),
    )


class Event(Base):
    """Event log for downstream agent integration"""
    __tablename__ = "events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    event_type = Column(String(100), nullable=False)  # INVOICE_CREATED, ENTRY_CREATED, etc.
    entity_type = Column(String(100), nullable=True)  # commercial_invoice, import_entry
    entity_id = Column(UUID(as_uuid=True), nullable=True)
    
    payload = Column(JSONB, nullable=True)
    processed = Column(Integer, default=0)  # for simple event queue
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index("idx_events_type_processed", "event_type", "processed"),
        Index("idx_events_created", "created_at"),
    )
