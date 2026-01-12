"""
Pytest configuration and shared fixtures
"""
import pytest
import os
from uuid import uuid4
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from typing import AsyncGenerator

from app.main import app
from app.core.database import get_db
from app.models.postgres import Base


# Test database URL - use a separate test database
# In Docker, use 'db' hostname; locally use 'localhost'
DB_HOST = os.getenv("DB_HOST", "db")
TEST_DATABASE_URL = f"postgresql+asyncpg://postgres:postgres@{DB_HOST}:5432/gates_ingestion_test"


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a database session for testing"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
    )
    
    # Create tables if needed
    async with engine.begin() as conn:
        try:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        except Exception:
            pass
        await conn.run_sync(Base.metadata.create_all)
    
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session_maker() as session:
        yield session
        await session.rollback()
    
    await engine.dispose()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Test client fixture with database override"""
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_tenant_id():
    """Default test tenant ID"""
    return str(uuid4())


@pytest.fixture
def sample_invoice_text():
    """Sample invoice text for testing"""
    return """
COMMERCIAL INVOICE

Invoice Number: TEST-INV-001
Date: 2024-01-15
Seller: Test Seller Company
Buyer: Test Buyer Company
Currency: USD
Total Amount: 1000.00

Line Items:
1. Product A - Quantity: 10 - Unit Price: 50.00 - Total: 500.00
2. Product B - Quantity: 5 - Unit Price: 100.00 - Total: 500.00
"""


@pytest.fixture
def sample_transport_doc_text():
    """Sample transport document text for testing"""
    return """
BILL OF LADING

B/L Number: TEST-BOL-001
Carrier: Test Carrier Line
Shipper: Test Shipper Company
Consignee: Test Consignee Company
POL: Los Angeles
POD: Shanghai
"""
