"""
Unit tests for Documents API endpoints
"""
import pytest
from uuid import uuid4
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.models.postgres import Document, DocumentStatus, Tenant


@pytest.mark.asyncio
async def test_upload_document(client: AsyncClient, db_session: AsyncSession):
    """Test document upload endpoint"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = str(tenant_row[0])
    else:
        tenant_id = str(uuid4())
        tenant = Tenant(id=uuid4(), name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
        tenant_id = str(tenant.id)
    
    # Create test file content
    file_content = b"Test document content"
    
    # Upload document
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", file_content, "text/plain")},
        data={
            "tenant_id": tenant_id,
            "collection": "test-collection"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "id" in data
    assert data["tenant_id"] == tenant_id
    assert data["original_filename"] == "test.txt"
    assert data["collection"] == "test-collection"
    assert data["status"] == "uploaded"
    assert data["file_size_bytes"] == len(file_content)


@pytest.mark.asyncio
async def test_upload_document_missing_tenant(client: AsyncClient):
    """Test document upload without tenant_id"""
    file_content = b"Test document content"
    
    response = await client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", file_content, "text/plain")},
        data={}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_list_documents(client: AsyncClient, db_session: AsyncSession):
    """Test listing documents"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = tenant_row[0]
    else:
        tenant_id = uuid4()
        tenant = Tenant(id=tenant_id, name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        collection="test-collection",
        status=DocumentStatus.COMPLETED
    )
    db_session.add(doc)
    await db_session.commit()
    
    # List documents
    response = await client.get(
        f"/api/v1/documents?tenant_id={tenant_id}&collection=test-collection"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "documents" in data
    assert "total" in data
    assert len(data["documents"]) > 0
    assert data["documents"][0]["collection"] == "test-collection"


@pytest.mark.asyncio
async def test_get_document(client: AsyncClient, db_session: AsyncSession):
    """Test getting a single document"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = tenant_row[0]
    else:
        tenant_id = uuid4()
        tenant = Tenant(id=tenant_id, name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.COMPLETED
    )
    db_session.add(doc)
    await db_session.commit()
    await db_session.refresh(doc)
    
    # Get document
    response = await client.get(f"/api/v1/documents/{doc.id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["id"] == str(doc.id)
    assert data["original_filename"] == "test.txt"


@pytest.mark.asyncio
async def test_get_document_not_found(client: AsyncClient):
    """Test getting non-existent document"""
    fake_id = uuid4()
    response = await client.get(f"/api/v1/documents/{fake_id}")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_normalized_data(client: AsyncClient, db_session: AsyncSession):
    """Test getting normalized data for a document"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = tenant_row[0]
    else:
        tenant_id = uuid4()
        tenant = Tenant(id=tenant_id, name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
    
    doc = Document(
        tenant_id=tenant_id,
        original_filename="test.txt",
        storage_path="/test/path",
        status=DocumentStatus.COMPLETED
    )
    db_session.add(doc)
    await db_session.commit()
    await db_session.refresh(doc)
    
    # Get normalized data (should return empty structure if no normalized data)
    response = await client.get(f"/api/v1/documents/{doc.id}/normalized")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "invoices" in data
    assert "line_items" in data
    assert "transport_documents" in data
    assert "import_entries" in data


@pytest.mark.asyncio
async def test_list_documents_filter_by_status(client: AsyncClient, db_session: AsyncSession):
    """Test filtering documents by status"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = tenant_row[0]
    else:
        tenant_id = uuid4()
        tenant = Tenant(id=tenant_id, name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
    
    # Create documents with different statuses
    doc1 = Document(
        tenant_id=tenant_id,
        original_filename="completed.txt",
        storage_path="/test/path1",
        status=DocumentStatus.COMPLETED
    )
    doc2 = Document(
        tenant_id=tenant_id,
        original_filename="processing.txt",
        storage_path="/test/path2",
        status=DocumentStatus.PROCESSING
    )
    db_session.add_all([doc1, doc2])
    await db_session.commit()
    
    # Filter by completed status
    response = await client.get(
        f"/api/v1/documents?tenant_id={tenant_id}&status=completed"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert all(doc["status"] == "completed" for doc in data["documents"])


@pytest.mark.asyncio
async def test_list_documents_pagination(client: AsyncClient, db_session: AsyncSession):
    """Test document list pagination"""
    # Get or create tenant
    tenant_result = await db_session.execute(
        text("SELECT id FROM tenants LIMIT 1")
    )
    tenant_row = tenant_result.fetchone()
    if tenant_row:
        tenant_id = tenant_row[0]
    else:
        tenant_id = uuid4()
        tenant = Tenant(id=tenant_id, name=f"test-tenant-{uuid4()}")
        db_session.add(tenant)
        await db_session.commit()
    
    # Create multiple documents
    for i in range(5):
        doc = Document(
            tenant_id=tenant_id,
            original_filename=f"test_{i}.txt",
            storage_path=f"/test/path_{i}",
            status=DocumentStatus.COMPLETED
        )
        db_session.add(doc)
    await db_session.commit()
    
    # Get first page
    response = await client.get(
        f"/api/v1/documents?tenant_id={tenant_id}&page=1&page_size=2"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert len(data["documents"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert data["total"] >= 5  # At least 5, might be more if other tests created docs
