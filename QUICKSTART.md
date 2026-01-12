# 🚀 Quick Start Guide - G.A.T.E.S. Ingestion Service

Get up and running in **5 minutes**!

---

## Step 1: Get Your OpenAI API Key

1. Go to https://platform.openai.com
2. Sign up or log in
3. Navigate to **API Keys**
4. Click **Create new secret key**
5. Copy the key (starts with `sk-...`)

---

## Step 2: Setup Environment

```bash
cd ingestion_service

# Copy environment template
cp infra/env.example infra/.env

# Edit and add your OpenAI key
nano infra/.env
# Change: OPENAI_API_KEY=your-openai-api-key-here
# To:     OPENAI_API_KEY=sk-proj-xxx...
```

---

## Step 3: Start Services

```bash
# Start all services with Docker Compose
docker-compose -f infra/docker-compose.yml up -d

# Wait ~30 seconds for services to initialize

# Check status
docker-compose -f infra/docker-compose.yml ps
```

You should see:
- ✅ `db` (PostgreSQL)
- ✅ `redis` (Queue)
- ✅ `backend` (API)
- ✅ `worker` (Background processor)
- ✅ `frontend` (Web UI)

---

## Step 4: Open Web Interface

**Open your browser:** http://localhost:3001

You should see the **G.A.T.E.S. Ingestion Hub** interface with:
- Upload dropzone
- Collection field (optional)
- Recent documents table

---

## Step 5: Upload Your First Document

### Option A: Web UI

1. Drag and drop a PDF, invoice, or CSV file
2. Watch it process through stages:
   - ⏳ **Extract** (a few seconds)
   - ⏳ **Normalize** (10-30 seconds with GPT-4)
   - ⏳ **Vectorize** (10-20 seconds)
   - ✅ **Completed**
3. Click the document to view extracted data

### Option B: CLI

```bash
# Install CLI
cd cli
pip install -e .

# Upload document
gates-ingest ingest invoice.pdf --collection "test-case"

# Check status
gates-ingest documents list

# Show details
gates-ingest documents show <document-id>
```

### Option C: API

```bash
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@invoice.pdf" \
  -F "tenant_id=default" \
  -F "collection=test-case"
```

---

## Step 6: Explore Features

### View API Documentation
http://localhost:8001/docs

### Try Semantic Search

```bash
# Via CLI
gates-ingest search "pharmaceutical products from India" --semantic

# Via API
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "pharmaceutical products",
    "tenant_id": "default",
    "limit": 5
  }'
```

### Monitor Jobs

```bash
# Via CLI
gates-ingest status

# Via API
curl http://localhost:8001/api/v1/jobs?tenant_id=default
```

---

## Troubleshooting

### Services won't start?

```bash
# Check logs
docker-compose -f infra/docker-compose.yml logs backend
docker-compose -f infra/docker-compose.yml logs worker

# Restart services
docker-compose -f infra/docker-compose.yml restart
```

### Database connection error?

```bash
# Wait for PostgreSQL to be ready
docker-compose -f infra/docker-compose.yml logs db

# Should see: "database system is ready to accept connections"
```

### OpenAI API errors?

Check that your API key is valid and has credits:
- https://platform.openai.com/usage

### Port already in use?

Change ports in `docker-compose.yml`:
```yaml
ports:
  - "8002:8000"  # Backend (if 8001 is also taken)
  - "3002:3000"  # Frontend (if 3001 is also taken)
```

---

## Next Steps

1. **Test with different document types**:
   - Commercial invoices
   - Packing lists
   - Bills of lading
   - CSV files

2. **Explore the data**:
   - View normalized invoices and line items
   - Check vector embeddings
   - Query the database directly

3. **Customize for your needs**:
   - Add new document types in `customs_normalizer.py`
   - Modify extraction agents
   - Extend the data model

4. **Deploy to production**:
   - Use managed PostgreSQL (Supabase, AWS RDS)
   - Use managed Redis (Upstash, ElastiCache)
   - Deploy to Railway, Render, or AWS

---

## Sample Test Data

Create a test invoice:

```bash
cat > test_invoice.txt <<'EOF'
COMMERCIAL INVOICE

Invoice Number: INV-2024-TEST-001
Date: January 15, 2024

Seller: ABC Manufacturing Co., Ltd
       123 Factory Road
       Shanghai 200001, China

Buyer: XYZ Imports Inc.
      456 Trade Avenue
      Los Angeles, CA 90001, USA

Terms: FOB Shanghai

LINE ITEMS:
1. Stainless Steel Bolts M8x50mm
   Quantity: 10,000 pieces
   Unit Price: USD 0.25
   Total: USD 2,500.00

2. Hex Nuts M8
   Quantity: 15,000 pieces
   Unit Price: USD 0.10
   Total: USD 1,500.00

3. Washers M8
   Quantity: 20,000 pieces
   Unit Price: USD 0.05
   Total: USD 1,000.00

TOTAL: USD 5,000.00
EOF

# Upload it
gates-ingest ingest test_invoice.txt --doc-type commercial_invoice
```

---

## Stopping Services

```bash
# Stop all services
docker-compose -f infra/docker-compose.yml down

# Stop and remove data (clean slate)
docker-compose -f infra/docker-compose.yml down -v
```

---

## Need Help?

- 📖 **Full Documentation**: See `README.md`
- 🏗️ **Architecture Details**: See `IMPLEMENTATION_SUMMARY.md`
- 🐛 **Issues**: Check logs with `docker-compose logs`
- 💬 **Questions**: Open an issue on GitHub

---

**Happy Ingesting! 🎉**
