"""
Documents API endpoints
"""
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.core.storage import storage
from app.models.postgres import Document, IngestionJob, RawDocumentChunk, JobStage, JobStatus, DocumentStatus
from app.schemas.schemas import (
    DocumentResponse, DocumentListResponse,
    RawChunkResponse, NormalizedDataResponse,
    CommercialInvoiceResponse, InvoiceLineItemResponse,
    TransportDocumentResponse, ImportEntryResponse
)
from app.models.postgres import CommercialInvoice, InvoiceLineItem, TransportDocument, ImportEntry


router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    tenant_id: str = Form(...),
    collection: Optional[str] = Form(None),
    declared_doc_type: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a new document for ingestion
    """
    # Read file data
    file_data = await file.read()
    
    # Get file metadata
    filename = file.filename or "unknown"
    mime_type = file.content_type
    extension = filename.split(".")[-1] if "." in filename else None
    
    # Upload to storage
    storage_path = await storage.upload(file_data, filename, tenant_id)
    
    # Create document record
    document = Document(
        tenant_id=UUID(tenant_id),
        collection=collection,
        original_filename=filename,
        storage_path=storage_path,
        mime_type=mime_type,
        extension=extension,
        file_size_bytes=len(file_data),
        declared_doc_type=declared_doc_type,
        status=DocumentStatus.UPLOADED
    )
    
    db.add(document)
    await db.flush()
    
    # Create initial extract job
    extract_job = IngestionJob(
        tenant_id=document.tenant_id,
        document_id=document.id,
        stage=JobStage.EXTRACT,
        status=JobStatus.QUEUED
    )
    
    db.add(extract_job)
    await db.commit()
    await db.refresh(document)
    
    return document


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    tenant_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    doc_type: Optional[str] = Query(None),
    collection: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    List documents with filtering and pagination
    """
    query = select(Document)
    
    if tenant_id:
        query = query.where(Document.tenant_id == UUID(tenant_id))
    if status:
        query = query.where(Document.status == status)
    if doc_type:
        query = query.where(Document.inferred_doc_type == doc_type)
    if collection:
        query = query.where(Document.collection == collection)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(Document.created_at.desc())
    
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return DocumentListResponse(
        documents=documents,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get document by ID
    """
    result = await db.execute(
        select(Document).where(Document.id == UUID(document_id))
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.get("/{document_id}/raw", response_model=list[RawChunkResponse])
async def get_raw_chunks(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get raw extracted chunks for a document
    """
    result = await db.execute(
        select(RawDocumentChunk)
        .where(RawDocumentChunk.document_id == UUID(document_id))
        .order_by(RawDocumentChunk.sequence_index)
    )
    chunks_raw = result.scalars().all()
    
    # Convert chunks to proper format with metadata handling
    chunks = []
    for chunk in chunks_raw:
        chunk_dict = {
            "id": chunk.id,
            "document_id": chunk.document_id,
            "sequence_index": chunk.sequence_index,
            "page_number": chunk.page_number,
            "chunk_type": chunk.chunk_type,
            "content": chunk.content,
            "metadata": dict(chunk.meta_data) if chunk.meta_data else None,
        }
        chunks.append(RawChunkResponse(**chunk_dict))
    
    return chunks


@router.get("/{document_id}/normalized", response_model=NormalizedDataResponse)
async def get_normalized_data(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get normalized customs entities for a document
    """
    doc_uuid = UUID(document_id)
    
    # Get invoices
    result = await db.execute(
        select(CommercialInvoice).where(CommercialInvoice.document_id == doc_uuid)
    )
    invoices_raw = result.scalars().all()
    
    # Convert invoices to dict format with metadata mapping
    invoices = []
    for inv in invoices_raw:
        inv_dict = {
            "id": inv.id,
            "tenant_id": inv.tenant_id,
            "document_id": inv.document_id,
            "invoice_number": inv.invoice_number,
            "invoice_date": inv.invoice_date,
            "seller": inv.seller,
            "buyer": inv.buyer,
            "ship_to": inv.ship_to,
            "terms": inv.terms,
            "currency": inv.currency,
            "total_amount": inv.total_amount,
            "metadata": dict(inv.meta_data) if inv.meta_data else None,
            "created_at": inv.created_at,
        }
        invoices.append(CommercialInvoiceResponse(**inv_dict))
    
    # Get line items
    invoice_ids = [inv.id for inv in invoices_raw]
    line_items = []
    if invoice_ids:
        result = await db.execute(
            select(InvoiceLineItem).where(InvoiceLineItem.invoice_id.in_(invoice_ids))
        )
        line_items_raw = result.scalars().all()
        
        # Convert line items to dict format
        for item in line_items_raw:
            item_dict = {
                "id": item.id,
                "tenant_id": item.tenant_id,
                "invoice_id": item.invoice_id,
                "line_number": item.line_number,
                "description": item.description,
                "quantity": item.quantity,
                "uom": item.uom,
                "unit_price": item.unit_price,
                "total_price": item.total_price,
                "hts_code": item.hts_code,
                "country_of_origin": item.country_of_origin,
                "metadata": dict(item.meta_data) if item.meta_data else None,
            }
            line_items.append(InvoiceLineItemResponse(**item_dict))
    
    # Get transport documents
    result = await db.execute(
        select(TransportDocument).where(TransportDocument.document_id == doc_uuid)
    )
    transport_docs_raw = result.scalars().all()
    
    # Convert transport docs to dict format
    transport_docs = []
    for td in transport_docs_raw:
        td_dict = {
            "id": td.id,
            "tenant_id": td.tenant_id,
            "document_id": td.document_id,
            "transport_doc_type": td.transport_doc_type,
            "number": td.number,
            "carrier": td.carrier,
            "vessel_or_flight": td.vessel_or_flight,
            "pol": td.pol,
            "pod": td.pod,
            "place_of_delivery": td.place_of_delivery,
            "shipper": td.shipper,
            "consignee": td.consignee,
            "metadata": dict(td.meta_data) if td.meta_data else None,
        }
        transport_docs.append(TransportDocumentResponse(**td_dict))
    
    # Get import entries
    result = await db.execute(
        select(ImportEntry).where(ImportEntry.document_id == doc_uuid)
    )
    import_entries_raw = result.scalars().all()
    
    # Convert import entries to dict format
    import_entries = []
    for ie in import_entries_raw:
        ie_dict = {
            "id": ie.id,
            "tenant_id": ie.tenant_id,
            "document_id": ie.document_id,
            "entry_reference": ie.entry_reference,
            "country_of_import": ie.country_of_import,
            "port_of_entry": ie.port_of_entry,
            "importer": ie.importer,
            "broker": ie.broker,
            "declarant": ie.declarant,
            "entry_date": ie.entry_date,
            "total_invoice_value": ie.total_invoice_value,
            "currency": ie.currency,
            "metadata": dict(ie.meta_data) if ie.meta_data else None,
        }
        import_entries.append(ImportEntryResponse(**ie_dict))
    
    return NormalizedDataResponse(
        invoices=invoices,
        line_items=line_items,
        transport_documents=transport_docs,
        import_entries=import_entries
    )


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a document and all related data
    """
    result = await db.execute(
        select(Document).where(Document.id == UUID(document_id))
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete from storage
    await storage.delete(document.storage_path)
    
    # Delete from database (cascades to jobs, chunks, etc.)
    await db.delete(document)
    await db.commit()
    
    return {"status": "deleted", "document_id": document_id}
