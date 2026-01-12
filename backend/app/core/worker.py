"""
Pipeline worker for processing ingestion jobs
Handles: extract → normalize → vectorize stages
"""
import asyncio
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.postgres import (
    Document, IngestionJob, RawDocumentChunk,
    CommercialInvoice, InvoiceLineItem, TransportDocument,
    DocumentChunk, Event, JobStage, JobStatus, DocumentStatus
)
from app.core.database import AsyncSessionLocal
from sqlalchemy import text, inspect
from app.agents.base import IngestionContext
from app.ingestion.pdf_agent import pdf_agent
from app.ingestion.text_agent import text_agent
from app.ingestion.tabular_agent import tabular_agent
from app.normalization.customs_normalizer import customs_normalizer
from app.vectorstore.embeddings import embeddings_agent


class PipelineWorker:
    """
    Background worker that processes ingestion pipeline stages
    """
    
    def __init__(self):
        self.agents_map = {
            "pdf_agent": pdf_agent,
            "text_agent": text_agent,
            "tabular_agent": tabular_agent,
        }
    
    async def process_job(self, job_id: UUID):
        """Process a single job based on its stage"""
        async with AsyncSessionLocal() as session:
            # Get job
            result = await session.execute(
                select(IngestionJob).where(IngestionJob.id == job_id)
            )
            job = result.scalar_one_or_none()
            
            if not job:
                print(f"Job {job_id} not found")
                return
            
            # Mark as running
            job.status = JobStatus.RUNNING
            await session.commit()
            
            try:
                if job.stage == JobStage.EXTRACT:
                    await self._process_extract(session, job)
                elif job.stage == JobStage.NORMALIZE:
                    await self._process_normalize(session, job)
                elif job.stage == JobStage.VECTORIZE:
                    await self._process_vectorize(session, job)
                
                # Mark as completed
                job.status = JobStatus.COMPLETED
                await session.commit()
                
            except Exception as e:
                print(f"Error processing job {job_id}: {e}")
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                await session.commit()
    
    async def _process_extract(self, session: AsyncSession, job: IngestionJob):
        """Extract stage: raw content extraction"""
        # Get document
        result = await session.execute(
            select(Document).where(Document.id == job.document_id)
        )
        document = result.scalar_one()
        
        # Create context
        context = IngestionContext(
            tenant_id=document.tenant_id,
            document_id=document.id,
            job_id=job.id,
            file_path=document.storage_path,
            filename=document.original_filename,
            mime_type=document.mime_type,
            extension=document.extension,
            declared_doc_type=document.declared_doc_type
        )
        
        # Select agent
        from app.agents.orchestrator import orchestrator
        agent_name = await orchestrator.route_document(context, "")
        agent = self.agents_map.get(agent_name, text_agent)
        
        # Extract content
        result = await agent.extract(context)
        
        # Update document with inferred type
        document.inferred_doc_type = result.inferred_doc_type
        document.status = DocumentStatus.PROCESSING
        
        # Save raw chunks
        for chunk_data in result.chunks:
            chunk = RawDocumentChunk(
                tenant_id=context.tenant_id,
                document_id=context.document_id,
                **chunk_data
            )
            session.add(chunk)
        
        await session.commit()
        
        # Queue next stage
        normalize_job = IngestionJob(
            tenant_id=job.tenant_id,
            document_id=job.document_id,
            stage=JobStage.NORMALIZE,
            status=JobStatus.QUEUED
        )
        session.add(normalize_job)
        await session.commit()
        
        print(f"✅ Extract stage completed for document {document.id}")
    
    async def _process_normalize(self, session: AsyncSession, job: IngestionJob):
        """Normalize stage: convert to Silver entities"""
        # Get document and raw chunks
        result = await session.execute(
            select(Document).where(Document.id == job.document_id)
        )
        document = result.scalar_one()
        
        result = await session.execute(
            select(RawDocumentChunk)
            .where(RawDocumentChunk.document_id == job.document_id)
            .order_by(RawDocumentChunk.sequence_index)
        )
        raw_chunks = result.scalars().all()
        
        doc_type = document.inferred_doc_type or document.declared_doc_type or "generic"
        
        # Check if normalizer can handle
        if not await customs_normalizer.can_handle(doc_type):
            print(f"No normalization for doc type: {doc_type}")
            # Skip to vectorize
            await self._queue_vectorize(session, job)
            return
        
        # Normalize
        raw_chunks_data = [
            {
                "content": chunk.content,
                "page_number": chunk.page_number,
                "chunk_type": chunk.chunk_type,
                "metadata": chunk.meta_data
            }
            for chunk in raw_chunks
        ]
        
        normalized = await customs_normalizer.normalize(
            tenant_id=document.tenant_id,
            document_id=document.id,
            doc_type=doc_type,
            raw_chunks=raw_chunks_data
        )
        
        # Save normalized entities
        entity_refs = {}
        
        if "invoice" in normalized:
            invoice = CommercialInvoice(**normalized["invoice"])
            session.add(invoice)
            await session.flush()
            entity_refs["invoice_id"] = str(invoice.id)
            
            # Save line items
            for line_data in normalized.get("line_items", []):
                line = InvoiceLineItem(
                    invoice_id=invoice.id,
                    **line_data
                )
                session.add(line)
            
            # Emit event
            event = Event(
                tenant_id=document.tenant_id,
                event_type="INVOICE_CREATED",
                entity_type="commercial_invoice",
                entity_id=invoice.id,
                payload={"document_id": str(document.id), "invoice_id": str(invoice.id)}
            )
            session.add(event)
        
        if "transport_document" in normalized:
            transport = TransportDocument(**normalized["transport_document"])
            session.add(transport)
            await session.flush()
            
            # Emit event
            event = Event(
                tenant_id=document.tenant_id,
                event_type="TRANSPORT_DOC_CREATED",
                entity_type="transport_document",
                entity_id=transport.id,
                payload={"document_id": str(document.id), "transport_doc_id": str(transport.id)}
            )
            session.add(event)
        
        await session.commit()
        
        # Queue vectorize
        await self._queue_vectorize(session, job)
        
        print(f"✅ Normalize stage completed for document {document.id}")
    
    async def _process_vectorize(self, session: AsyncSession, job: IngestionJob):
        """Vectorize stage: create embeddings"""
        # Get document and raw chunks
        result = await session.execute(
            select(Document).where(Document.id == job.document_id)
        )
        document = result.scalar_one()
        
        result = await session.execute(
            select(RawDocumentChunk)
            .where(RawDocumentChunk.document_id == job.document_id)
            .order_by(RawDocumentChunk.sequence_index)
        )
        raw_chunks = result.scalars().all()
        
        doc_type = document.inferred_doc_type or document.declared_doc_type or "generic"
        
        # Convert to dict format
        raw_chunks_data = [
            {
                "content": chunk.content,
                "page_number": chunk.page_number,
                "chunk_type": chunk.chunk_type,
                "sequence_index": chunk.sequence_index,
                "metadata": chunk.meta_data
            }
            for chunk in raw_chunks
        ]
        
        # Generate vectorized chunks
        vectorized = await embeddings_agent.process_document_chunks(
            tenant_id=document.tenant_id,
            document_id=document.id,
            doc_type=doc_type,
            raw_chunks=raw_chunks_data
        )
        
        # Save to database
        for chunk_data in vectorized:
            chunk = DocumentChunk(**chunk_data)
            session.add(chunk)
        
        # Mark document as completed
        document.status = DocumentStatus.COMPLETED
        
        await session.commit()
        
        print(f"✅ Vectorize stage completed for document {document.id}")
    
    async def _queue_vectorize(self, session: AsyncSession, job: IngestionJob):
        """Queue vectorize job"""
        vectorize_job = IngestionJob(
            tenant_id=job.tenant_id,
            document_id=job.document_id,
            stage=JobStage.VECTORIZE,
            status=JobStatus.QUEUED
        )
        session.add(vectorize_job)
        await session.commit()
    
    async def wait_for_tables(self, max_retries: int = 30, delay: float = 2.0):
        """Wait for database tables to be created by migrations (safety net)"""
        from app.core.database import engine
        
        for attempt in range(max_retries):
            try:
                async with engine.begin() as conn:
                    # Check if ingestion_jobs table exists
                    result = await conn.execute(text("""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_schema = 'public' 
                            AND table_name = 'ingestion_jobs'
                        );
                    """))
                    exists = result.scalar()
                    
                    if exists:
                        print("✅ Database tables ready")
                        return True
                    
                    print(f"⏳ Waiting for database tables... (attempt {attempt + 1}/{max_retries})")
                    await asyncio.sleep(delay)
            except Exception as e:
                print(f"⚠️  Error checking tables: {e}, retrying...")
                await asyncio.sleep(delay)
        
        raise RuntimeError(f"Database tables not available after {max_retries} attempts")
    
    async def run_worker_loop(self):
        """Main worker loop - polls for queued jobs"""
        # Wait for database to be ready (tables created by backend or migrations)
        await self.wait_for_tables()
        print("🚀 Pipeline worker started")
        
        while True:
            async with AsyncSessionLocal() as session:
                # Get next queued job
                result = await session.execute(
                    select(IngestionJob)
                    .where(IngestionJob.status == JobStatus.QUEUED)
                    .order_by(IngestionJob.created_at)
                    .limit(1)
                )
                job = result.scalar_one_or_none()
                
                if job:
                    print(f"Processing job {job.id} - Stage: {job.stage}")
                    await self.process_job(job.id)
                else:
                    # No jobs, wait
                    await asyncio.sleep(2)


# Singleton worker
worker = PipelineWorker()


if __name__ == "__main__":
    """Run worker as standalone process"""
    asyncio.run(worker.run_worker_loop())
