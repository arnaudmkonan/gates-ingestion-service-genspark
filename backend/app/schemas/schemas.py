"""
Pydantic schemas for API request/response models
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


# Enums
class DocumentStatusEnum(str, Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class JobStageEnum(str, Enum):
    UPLOAD = "upload"
    EXTRACT = "extract"
    NORMALIZE = "normalize"
    VECTORIZE = "vectorize"


class JobStatusEnum(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ============================================================================
# Document Schemas
# ============================================================================

class DocumentCreate(BaseModel):
    """Request schema for document upload"""
    tenant_id: str
    collection: Optional[str] = None
    declared_doc_type: Optional[str] = None


class DocumentResponse(BaseModel):
    """Response schema for document"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    collection: Optional[str]
    original_filename: str
    storage_path: str
    mime_type: Optional[str]
    extension: Optional[str]
    file_size_bytes: Optional[int]
    declared_doc_type: Optional[str]
    inferred_doc_type: Optional[str]
    status: DocumentStatusEnum
    created_at: datetime
    updated_at: Optional[datetime]


class DocumentListResponse(BaseModel):
    """Paginated list of documents"""
    documents: list[DocumentResponse]
    total: int
    page: int
    page_size: int


# ============================================================================
# Job Schemas
# ============================================================================

class JobResponse(BaseModel):
    """Response schema for ingestion job"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    document_id: UUID
    stage: JobStageEnum
    status: JobStatusEnum
    error_message: Optional[str]
    metadata: Optional[dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime]


class JobListResponse(BaseModel):
    """Paginated list of jobs"""
    jobs: list[JobResponse]
    total: int
    page: int
    page_size: int


# ============================================================================
# Raw Chunk Schemas
# ============================================================================

class RawChunkResponse(BaseModel):
    """Response schema for raw document chunk"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    document_id: UUID
    sequence_index: int
    page_number: Optional[int]
    chunk_type: Optional[str]
    content: str
    metadata: Optional[dict[str, Any]]


# ============================================================================
# Silver Layer Schemas
# ============================================================================

class CommercialInvoiceResponse(BaseModel):
    """Response schema for commercial invoice"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    document_id: Optional[UUID]
    invoice_number: Optional[str]
    invoice_date: Optional[datetime]
    seller: Optional[str]
    buyer: Optional[str]
    ship_to: Optional[str]
    terms: Optional[str]
    currency: Optional[str]
    total_amount: Optional[float]
    metadata: Optional[dict[str, Any]]
    created_at: datetime


class InvoiceLineItemResponse(BaseModel):
    """Response schema for invoice line item"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    invoice_id: UUID
    line_number: Optional[int]
    description: Optional[str]
    quantity: Optional[float]
    uom: Optional[str]
    unit_price: Optional[float]
    total_price: Optional[float]
    hts_code: Optional[str]
    country_of_origin: Optional[str]
    metadata: Optional[dict[str, Any]]


class TransportDocumentResponse(BaseModel):
    """Response schema for transport document"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    document_id: Optional[UUID]
    transport_doc_type: Optional[str]
    number: Optional[str]
    carrier: Optional[str]
    vessel_or_flight: Optional[str]
    pol: Optional[str]
    pod: Optional[str]
    place_of_delivery: Optional[str]
    shipper: Optional[str]
    consignee: Optional[str]
    metadata: Optional[dict[str, Any]]


class ImportEntryResponse(BaseModel):
    """Response schema for import entry"""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    tenant_id: UUID
    document_id: Optional[UUID]
    entry_reference: Optional[str]
    country_of_import: Optional[str]
    port_of_entry: Optional[str]
    importer: Optional[str]
    broker: Optional[str]
    declarant: Optional[str]
    entry_date: Optional[datetime]
    total_invoice_value: Optional[float]
    currency: Optional[str]
    metadata: Optional[dict[str, Any]]


class NormalizedDataResponse(BaseModel):
    """Combined normalized data for a document"""
    invoices: list[CommercialInvoiceResponse] = []
    line_items: list[InvoiceLineItemResponse] = []
    transport_documents: list[TransportDocumentResponse] = []
    import_entries: list[ImportEntryResponse] = []


# ============================================================================
# Search Schemas
# ============================================================================

class SearchRequest(BaseModel):
    """Request schema for semantic search"""
    query: str
    tenant_id: str
    limit: int = Field(default=10, ge=1, le=100)
    doc_type: Optional[str] = None
    collection: Optional[str] = None


class SearchResult(BaseModel):
    """Single search result"""
    document_id: UUID
    chunk_id: UUID
    chunk_text: str
    similarity_score: float
    metadata: Optional[dict[str, Any]]
    document_filename: str
    document_type: Optional[str]


class SearchResponse(BaseModel):
    """Response schema for search"""
    results: list[SearchResult]
    query: str
    total_results: int


# ============================================================================
# Internal Agent Schemas (for normalization)
# ============================================================================

class InvoiceExtraction(BaseModel):
    """Structured extraction for commercial invoice"""
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None  # will be parsed to datetime
    seller: Optional[str] = None
    buyer: Optional[str] = None
    ship_to: Optional[str] = None
    terms: Optional[str] = None
    currency: Optional[str] = None
    total_amount: Optional[float] = None
    line_items: list[dict[str, Any]] = []


class TransportExtraction(BaseModel):
    """Structured extraction for transport document"""
    transport_doc_type: Optional[str] = None
    number: Optional[str] = None
    carrier: Optional[str] = None
    vessel_or_flight: Optional[str] = None
    pol: Optional[str] = None
    pod: Optional[str] = None
    place_of_delivery: Optional[str] = None
    shipper: Optional[str] = None
    consignee: Optional[str] = None
