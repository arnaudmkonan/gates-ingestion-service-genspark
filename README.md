# G.A.T.E.S. Ingestion & Document Hub

**Agentic Post-Import Audit Platform - Ingestion Service**

An AI-powered document ingestion system for customs brokers, importers, and trade professionals. Automatically extracts, normalizes, and indexes customs & trade documents using OpenAI-powered agents.

---

## 🎯 Overview

The G.A.T.E.S. Ingestion Service is the **front door** to the G.A.T.E.S. platform. It:

- **Ingests** all major customs & trade document types (invoices, bills of lading, entries, etc.)
- **Routes** documents to specialized extraction agents using AI
- **Normalizes** raw data into structured customs entities (Silver layer)
- **Vectorizes** content for semantic search and downstream agent workflows
- **Integrates** with other G.A.T.E.S. services (HTS classifier, sanctions screening, drawback, etc.)

### Architecture: Medallion Pattern

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   BRONZE    │  →   │    SILVER    │  →   │    GOLD     │
│  Raw Files  │      │  Normalized  │      │  Vectors &  │
│  & Chunks   │      │   Entities   │      │  Analytics  │
└─────────────┘      └──────────────┘      └─────────────┘
```

---

## 🚀 Quick Start (Docker Compose)

### Prerequisites

- Docker & Docker Compose
- OpenAI API key ([get one here](https://platform.openai.com))

### 1. Clone & Configure

```bash
cd gates-pia-platform/ingestion_service

# Copy environment template
cp infra/env.example infra/.env

# Edit .env and add your OpenAI API key
nano infra/.env
# Set: OPENAI_API_KEY=sk-your-key-here
```

### 2. Start Services

```bash
docker-compose -f infra/docker-compose.yml up -d
```

This starts:
- **PostgreSQL** (with pgvector) on port 5433
- **Redis** (for job queue) on port 6380
- **Backend API** on port 8001
- **Worker** (background processing)
- **Frontend** on port 3001

### 3. Access the Application

- **Web UI**: http://localhost:3001
- **API Docs**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/health

---

## 📚 Usage

### Web UI

1. Open http://localhost:3001
2. Drag & drop files or click to upload
3. Optionally specify a **collection** (e.g., "client-abc", "case-2024-001")
4. Watch documents process through stages:
   - **Extract** → Raw content extraction
   - **Normalize** → Convert to structured entities
   - **Vectorize** → Create embeddings for search
5. Click any document to view:
   - Raw extracted content
   - Normalized customs data (invoices, line items, etc.)
   - Processing status

### CLI

Install CLI:

```bash
cd cli
pip install -e .
```

Configure:

```bash
mkdir -p ~/.gates_ingest
cat > ~/.gates_ingest/config.toml <<EOF
api_url = "http://localhost:8001"
default_tenant = "default"
EOF
```

Commands:

```bash
# Upload single file
gates-ingest ingest invoice.pdf --collection case-123

# Upload directory
gates-ingest ingest ./documents --collection imports-2024

# Check job status
gates-ingest status <job-id>

# List documents
gates-ingest documents list --tenant default

# Show document details
gates-ingest documents show <document-id>

# Semantic search
gates-ingest search "pharmaceutical imports from India" --semantic
```

### API

Upload document:

```bash
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@invoice.pdf" \
  -F "tenant_id=default" \
  -F "collection=case-123"
```

List documents:

```bash
curl http://localhost:8001/api/v1/documents?tenant_id=default
```

Semantic search:

```bash
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "pharmaceutical imports from India",
    "tenant_id": "default",
    "limit": 10
  }'
```

---

## 🎯 Supported Document Types

### Customs & Trade Documents

- **Commercial invoices**
- **Packing lists**
- **Bills of lading** (ocean)
- **Air waybills**
- **Import entry summaries** (e.g., CBP 7501)
- **Certificates of origin**
- **Purchase orders**
- **Pro forma invoices**
- **Inspection certificates**

### File Formats

- **PDF** (text-based, with pdfplumber extraction)
- **Office**: doc, docx, xls, xlsx, ppt, pptx
- **Tabular**: csv, tsv
- **Text/Markup**: txt, md, html, json, yaml, xml

---

## 🏗️ Architecture

### Pipeline Flow

```
1. UPLOAD
   ↓
   User uploads file → Stored in storage backend → Document record created
   
2. EXTRACT (Bronze Layer)
   ↓
   Orchestrator selects agent → Agent extracts content → Raw chunks saved
   
3. NORMALIZE (Silver Layer)
   ↓
   Customs normalizer → Structured entities (invoices, line items) → Events emitted
   
4. VECTORIZE (Gold Layer)
   ↓
   Embeddings agent → Chunk text → Generate vectors → Save to pgvector
```

### Agentic Design

1. **Orchestration Agent** - Routes documents to specialized agents
2. **PDF Agent** - Extracts from PDFs using pdfplumber
3. **Text Agent** - Handles text/markup files
4. **Tabular Agent** - Processes CSV/Excel files
5. **Customs Normalizer** - LLM-powered extraction to Silver entities
6. **Embeddings Agent** - Generates vectors for semantic search

### Data Model

**Bronze (Raw)**:
- `tenants` - Multi-tenancy
- `documents` - File metadata
- `ingestion_jobs` - Pipeline stage tracking
- `raw_document_chunks` - Extracted content

**Silver (Normalized)**:
- `commercial_invoices` - Invoices with metadata
- `invoice_line_items` - Line-level product data
- `transport_documents` - BOL, AWB, etc.
- `import_entries` - Entry summaries
- `parties` - Importers, exporters, brokers

**Gold (Vectors)**:
- `document_chunks` - Vectorized text with embeddings
- `events` - Integration events for downstream agents

---

## 🔌 Integration with G.A.T.E.S. Platform

### Event Emission

When documents are normalized, the service emits events:

```python
# Example events
{
  "event_type": "INVOICE_CREATED",
  "entity_type": "commercial_invoice",
  "entity_id": "uuid",
  "payload": {
    "document_id": "uuid",
    "invoice_id": "uuid",
    "total_amount": 50000.00,
    "currency": "USD"
  }
}
```

### Downstream Agents

Other G.A.T.E.S. agents subscribe to events:

- **HTS Classifier**: Classifies product descriptions → HS codes
- **NAICS Classifier**: Maps businesses to NAICS codes
- **Sanctions Screening**: Checks parties against OFAC/SDN lists
- **Drawback Agent**: Identifies duty drawback opportunities
- **Risk Scoring**: Flags high-risk transactions

### Vector Search Integration

Agents can query the vector store:

```python
# Example: Find similar product descriptions
results = search_api.semantic(
    query="stainless steel bolts M8x50",
    tenant_id="default",
    limit=5
)
```

---

## ⚙️ Configuration

### Environment Variables

Key settings in `infra/.env`:

```bash
# OpenAI (REQUIRED)
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/gates_ingestion

# Storage (local or Supabase)
STORAGE_BACKEND=local
LOCAL_STORAGE_PATH=/tmp/gates_storage

# Queue
QUEUE_BACKEND=redis
REDIS_URL=redis://redis:6379/0

# Tenancy
TENANT_DEFAULT_ID=default

# Processing
CHUNK_SIZE_TOKENS=512
CHUNK_OVERLAP_TOKENS=50
```

### Storage Backends

**Local** (default):
- Files stored in `LOCAL_STORAGE_PATH`
- Good for development/testing

**Supabase Storage**:
```bash
STORAGE_BACKEND=supabase
SUPABASE_PROJECT_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=eyJ...
SUPABASE_STORAGE_BUCKET=gates-ingestion
```

---

## 🧪 Testing

### Sample Documents

Create test files:

```bash
# Sample commercial invoice (text)
cat > test_invoice.txt <<EOF
COMMERCIAL INVOICE

Invoice No: INV-2024-001
Date: 2024-01-15

Seller: ABC Manufacturing Ltd, 123 Factory St, Shanghai, China
Buyer: XYZ Imports Inc, 456 Trade Ave, Los Angeles, CA 90001

LINE ITEMS:
1. Widget Type A, 1000 pcs @ $5.00 = $5,000.00
2. Widget Type B, 500 pcs @ $8.00 = $4,000.00

Total: $9,000.00 USD
Terms: FOB Shanghai
EOF
```

Test ingestion:

```bash
# Via CLI
gates-ingest ingest test_invoice.txt --collection test-case --doc-type commercial_invoice

# Via API
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@test_invoice.txt" \
  -F "tenant_id=default" \
  -F "declared_doc_type=commercial_invoice"
```

Check results:

```bash
# List documents
gates-ingest documents list

# Show normalized data
gates-ingest documents show <document-id>
```

### Unit Tests

```bash
cd backend
pytest tests/
```

---

## 📦 Deployment

### Production Considerations

1. **Database**:
   - Use managed PostgreSQL (e.g., Supabase, AWS RDS)
   - Enable pgvector extension
   - Configure backups

2. **Storage**:
   - Use Supabase Storage or S3
   - Configure CORS for web uploads

3. **Queue**:
   - Use managed Redis (e.g., Upstash, AWS ElastiCache)
   - Consider scaling workers

4. **Scaling**:
   - Run multiple worker processes
   - Add load balancer for API
   - Use connection pooling for database

5. **Monitoring**:
   - Track job failures
   - Monitor OpenAI API costs
   - Set up alerts for error rates

### Example: Deploy to Railway

```bash
# 1. Create Railway project
railway init

# 2. Add PostgreSQL
railway add postgres

# 3. Add Redis
railway add redis

# 4. Set environment variables
railway variables set OPENAI_API_KEY=sk-xxx

# 5. Deploy
railway up
```

---

## 🔧 Development

### Local Setup (Without Docker)

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start PostgreSQL & Redis locally
# Then run migrations
python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"

# Start API
uvicorn app.main:app --reload

# Start worker (separate terminal)
python -m app.core.worker

# Frontend
cd frontend
npm install
npm run dev
```

### Adding New Document Types

1. Create agent in `backend/app/ingestion/`
2. Register in orchestrator
3. Add normalization logic in `customs_normalizer.py`
4. Update database models if needed

---

## 📄 API Documentation

Full OpenAPI documentation: http://localhost:8001/docs

Key endpoints:

- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document details
- `GET /api/v1/documents/{id}/raw` - Get raw chunks
- `GET /api/v1/documents/{id}/normalized` - Get structured data
- `GET /api/v1/jobs` - List jobs
- `POST /api/v1/search/semantic` - Semantic search

---

## 🤝 Contributing

This service is part of the G.A.T.E.S. platform. For contribution guidelines, see main platform repository.

---

## 📜 License

Copyright © 2024 G.A.T.E.S. Platform

---

## 💡 Support

For issues or questions:
- Open an issue in the main G.A.T.E.S. repository
- Email: support@gates-platform.com

---

**Built with ❤️ for customs brokers and trade professionals**
