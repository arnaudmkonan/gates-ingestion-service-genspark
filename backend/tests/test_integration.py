"""
Integration tests for full ingestion pipeline
"""
import pytest
from uuid import uuid4
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, patch

from app.models.postgres import Tenant, Document, IngestionJob, JobStage, JobStatus, DocumentStatus


@pytest.mark.asyncio
async def test_end_to_end_upload_and_processing(client: AsyncClient, db_session: AsyncSession):
    """Test complete workflow: upload -> extract -> normalize -> vectorize"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name LIKE 'test-tenant-%' LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    tenant_id = tenant_row[0] if tenant_row else uuid4()
    
    # Step 1: Upload document
    file_content = b"""
    COMMERCIAL INVOICE
    Invoice Number: INT-TEST-001
    Date: 2024-01-15
    Seller: Test Seller
    Buyer: Test Buyer
    Total Amount: 1000.00 USD
    """
    
    upload_response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test_invoice.txt", file_content, "text/plain")},
        data={
            "tenant_id": str(tenant_id),
            "collection": "integration-test"
        }
    )
    
    assert upload_response.status_code == 200
    doc_data = upload_response.json()
    document_id = doc_data["id"]
    
    assert doc_data["status"] == "uploaded"
    assert doc_data["collection"] == "integration-test"
    
    # Step 2: Verify job was created
    jobs_response = await client.get(
        f"/api/v1/jobs?document_id={document_id}"
    )
    
    assert jobs_response.status_code == 200
    jobs_data = jobs_response.json()
    
    assert jobs_data["total"] > 0
    extract_jobs = [j for j in jobs_data["jobs"] if j["stage"] == "extract"]
    assert len(extract_jobs) > 0
    assert extract_jobs[0]["status"] in ["queued", "running", "completed"]


@pytest.mark.asyncio
async def test_multiple_documents_upload(client: AsyncClient, db_session: AsyncSession):
    """Test uploading multiple documents"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name LIKE 'test-tenant-%' LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    tenant_id = tenant_row[0] if tenant_row else uuid4()
    
    # Upload multiple documents
    documents = []
    for i in range(3):
        file_content = f"Test document {i}".encode()
        response = await client.post(
            "/api/v1/documents/upload",
            files={"file": (f"test_{i}.txt", file_content, "text/plain")},
            data={
                "tenant_id": str(tenant_id),
                "collection": "multi-upload-test"
            }
        )
        
        assert response.status_code == 200
        doc_data = response.json()
        documents.append(doc_data)
    
    # Verify all documents uploaded
    list_response = await client.get(
        f"/api/v1/documents?tenant_id={tenant_id}&collection=multi-upload-test"
    )
    
    assert list_response.status_code == 200
    list_data = list_response.json()
    
    assert list_data["total"] >= 3
    assert len(list_data["documents"]) >= 3


@pytest.mark.asyncio
async def test_document_filtering_by_collection(client: AsyncClient, db_session: AsyncSession):
    """Test filtering documents by collection"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name LIKE 'test-tenant-%' LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    tenant_id = tenant_row[0] if tenant_row else uuid4()
    
    # Upload documents to different collections
    collections = ["collection-a", "collection-b"]
    
    for collection in collections:
        file_content = f"Document for {collection}".encode()
        await client.post(
            "/api/v1/documents/upload",
            files={"file": (f"test_{collection}.txt", file_content, "text/plain")},
            data={
                "tenant_id": str(tenant_id),
                "collection": collection
            }
        )
    
    # Filter by collection-a
    response = await client.get(
        f"/api/v1/documents?tenant_id={tenant_id}&collection=collection-a"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert all(doc["collection"] == "collection-a" for doc in data["documents"])


@pytest.mark.asyncio
async def test_document_status_progression(client: AsyncClient, db_session: AsyncSession):
    """Test document status changes through processing"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name LIKE 'test-tenant-%' LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    tenant_id = tenant_row[0] if tenant_row else uuid4()
    
    # Upload document
    file_content = b"Test document"
    upload_response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", file_content, "text/plain")},
        data={"tenant_id": str(tenant_id)}
    )
    
    assert upload_response.status_code == 200
    doc_data = upload_response.json()
    document_id = doc_data["id"]
    
    # Initial status should be uploaded
    assert doc_data["status"] == "uploaded"
    
    # Get document again to check status
    get_response = await client.get(f"/api/v1/documents/{document_id}")
    assert get_response.status_code == 200
    
    # Status may have changed to processing if worker picked it up
    updated_doc = get_response.json()
    assert updated_doc["status"] in ["uploaded", "processing", "completed"]


@pytest.mark.asyncio
async def test_job_creation_for_document(client: AsyncClient, db_session: AsyncSession):
    """Test that jobs are created when document is uploaded"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants WHERE name LIKE 'test-tenant-%' LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    tenant_id = tenant_row[0] if tenant_row else uuid4()
    
    # Upload document
    file_content = b"Test document"
    upload_response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", file_content, "text/plain")},
        data={"tenant_id": str(tenant_id)}
    )
    
    assert upload_response.status_code == 200
    doc_data = upload_response.json()
    document_id = doc_data["id"]
    
    # Check jobs were created
    jobs_response = await client.get(
        f"/api/v1/jobs?document_id={document_id}"
    )
    
    assert jobs_response.status_code == 200
    jobs_data = jobs_response.json()
    
    # Should have at least one extract job
    assert jobs_data["total"] > 0
    extract_jobs = [j for j in jobs_data["jobs"] if j["stage"] == "extract"]
    assert len(extract_jobs) > 0


@pytest.mark.asyncio
async def test_error_handling_invalid_upload(client: AsyncClient):
    """Test error handling for invalid uploads"""
    # Missing tenant_id
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", b"content", "text/plain")},
        data={}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_error_handling_nonexistent_document(client: AsyncClient):
    """Test error handling for non-existent document"""
    fake_id = uuid4()
    
    # Try to get non-existent document
    response = await client.get(f"/api/v1/documents/{fake_id}")
    assert response.status_code == 404
    
    # Try to get normalized data for non-existent document
    response = await client.get(f"/api/v1/documents/{fake_id}/normalized")
    # Should return empty structure or 404
    assert response.status_code in [200, 404]
