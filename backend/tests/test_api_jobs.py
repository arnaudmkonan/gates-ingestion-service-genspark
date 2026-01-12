"""
Unit tests for Jobs API endpoints
"""
import pytest
from uuid import uuid4
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.postgres import Tenant, Document, IngestionJob, JobStage, JobStatus, DocumentStatus


@pytest.mark.asyncio
async def test_list_jobs(client: AsyncClient, db_session: AsyncSession):
    """Test listing jobs"""
    # Get or create tenant
    tenant_id = uuid4()
    tenant_name = f"test-tenant-{tenant_id}"
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name = :name"),
        {"name": tenant_name}
    )
    tenant_row = tenant_result.fetchone()
    if not tenant_row:
        tenant = Tenant(id=tenant_id, name=tenant_name)
        db_session.add(tenant)
        await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.PROCESSING
    )
    db_session.add(doc)
    await db_session.flush()
    
    job = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.EXTRACT,
        status=JobStatus.QUEUED
    )
    db_session.add(job)
    await db_session.commit()
    
    # List jobs
    response = await client.get(f"/api/v1/jobs?tenant_id={tenant_id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "jobs" in data
    assert "total" in data
    assert len(data["jobs"]) > 0
    assert data["jobs"][0]["stage"] == "extract"
    assert data["jobs"][0]["status"] == "queued"


@pytest.mark.asyncio
async def test_get_job(client: AsyncClient, db_session: AsyncSession):
    """Test getting a single job"""
    # Create test data with unique tenant name
    tenant_id = uuid4()
    tenant = Tenant(id=tenant_id, name=f"test-tenant-{tenant_id}")
    db_session.add(tenant)
    await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.PROCESSING
    )
    db_session.add(doc)
    await db_session.flush()
    
    job = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.NORMALIZE,
        status=JobStatus.RUNNING
    )
    db_session.add(job)
    await db_session.commit()
    await db_session.refresh(job)
    
    # Get job
    response = await client.get(f"/api/v1/jobs/{job.id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == str(job.id)
    assert data["stage"] == "normalize"
    assert data["status"] == "running"


@pytest.mark.asyncio
async def test_get_job_not_found(client: AsyncClient):
    """Test getting non-existent job"""
    fake_id = uuid4()
    response = await client.get(f"/api/v1/jobs/{fake_id}")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_jobs_filter_by_stage(client: AsyncClient, db_session: AsyncSession):
    """Test filtering jobs by stage"""
    # Create test data with unique tenant name
    tenant_id = uuid4()
    tenant = Tenant(id=tenant_id, name=f"test-tenant-{tenant_id}")
    db_session.add(tenant)
    await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.PROCESSING
    )
    db_session.add(doc)
    await db_session.flush()
    
    # Create jobs with different stages
    job1 = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.EXTRACT,
        status=JobStatus.COMPLETED
    )
    job2 = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.NORMALIZE,
        status=JobStatus.QUEUED
    )
    db_session.add_all([job1, job2])
    await db_session.commit()
    
    # Filter by extract stage
    response = await client.get(
        f"/api/v1/jobs?tenant_id={tenant_id}&stage=extract"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert all(job["stage"] == "extract" for job in data["jobs"])


@pytest.mark.asyncio
async def test_list_jobs_filter_by_status(client: AsyncClient, db_session: AsyncSession):
    """Test filtering jobs by status"""
    # Create test data with unique tenant name
    tenant_id = uuid4()
    tenant = Tenant(id=tenant_id, name=f"test-tenant-{tenant_id}")
    db_session.add(tenant)
    await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.PROCESSING
    )
    db_session.add(doc)
    await db_session.flush()
    
    # Create jobs with different statuses
    job1 = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.EXTRACT,
        status=JobStatus.COMPLETED
    )
    job2 = IngestionJob(
        tenant_id=tenant_id,
        document_id=doc.id,
        stage=JobStage.NORMALIZE,
        status=JobStatus.FAILED
    )
    db_session.add_all([job1, job2])
    await db_session.commit()
    
    # Filter by completed status
    response = await client.get(
        f"/api/v1/jobs?tenant_id={tenant_id}&status=completed"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert all(job["status"] == "completed" for job in data["jobs"])
