"""
Jobs API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from app.core.database import get_db
from app.models.postgres import IngestionJob, JobStatus
from app.schemas.schemas import JobResponse, JobListResponse


router = APIRouter()


@router.get("", response_model=JobListResponse)
async def list_jobs(
    tenant_id: Optional[str] = Query(None),
    document_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    stage: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    List ingestion jobs with filtering
    """
    query = select(IngestionJob)
    
    if tenant_id:
        query = query.where(IngestionJob.tenant_id == UUID(tenant_id))
    if document_id:
        query = query.where(IngestionJob.document_id == UUID(document_id))
    if status:
        query = query.where(IngestionJob.status == status)
    if stage:
        query = query.where(IngestionJob.stage == stage)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.order_by(IngestionJob.created_at.desc())
    
    result = await db.execute(query)
    jobs_raw = result.scalars().all()
    
    # Convert jobs to proper format with metadata handling
    jobs = []
    for job in jobs_raw:
        job_dict = {
            "id": job.id,
            "tenant_id": job.tenant_id,
            "document_id": job.document_id,
            "stage": job.stage.value if hasattr(job.stage, 'value') else str(job.stage),
            "status": job.status.value if hasattr(job.status, 'value') else str(job.status),
            "error_message": job.error_message,
            "metadata": dict(job.meta_data) if job.meta_data else None,
            "created_at": job.created_at,
            "updated_at": job.updated_at,
        }
        jobs.append(JobResponse(**job_dict))
    
    return JobListResponse(
        jobs=jobs,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get job by ID
    """
    result = await db.execute(
        select(IngestionJob).where(IngestionJob.id == UUID(job_id))
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Convert to proper format with metadata handling
    job_dict = {
        "id": job.id,
        "tenant_id": job.tenant_id,
        "document_id": job.document_id,
        "stage": job.stage.value if hasattr(job.stage, 'value') else str(job.stage),
        "status": job.status.value if hasattr(job.status, 'value') else str(job.status),
        "error_message": job.error_message,
        "metadata": dict(job.meta_data) if job.meta_data else None,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }
    
    return JobResponse(**job_dict)


@router.post("/{job_id}/reprocess")
async def reprocess_job(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Reprocess a job (reset to QUEUED status)
    """
    result = await db.execute(
        select(IngestionJob).where(IngestionJob.id == UUID(job_id))
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Reset to queued
    job.status = JobStatus.QUEUED
    job.error_message = None
    
    await db.commit()
    await db.refresh(job)
    
    return job
