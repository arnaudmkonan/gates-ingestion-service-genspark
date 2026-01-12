# 📤 How to Ingest Test Documents

This guide shows you how to upload and process the test documents from the `gates-test-documents` folder.

---

## 🎯 Quick Start (Choose One Method)

### Method 1: Web UI (Easiest) ⭐

1. **Open the web interface:**
   ```
   http://localhost:3001
   ```

2. **Upload documents:**
   - Drag and drop files or folders from `gates-test-documents/`
   - Or click "Upload" and select files
   - Optionally set a collection name (e.g., "test-batch-1")

3. **Monitor progress:**
   - Watch documents process through stages:
     - ⏳ **Extract** → extracts text from documents
     - ⏳ **Normalize** → structures data using AI
     - ⏳ **Vectorize** → creates embeddings for search
     - ✅ **Completed** → ready for search

4. **View results:**
   - Click on any document to see extracted data
   - Use the search bar for semantic search

---

### Method 2: CLI (Command Line)

#### Install the CLI:

```bash
cd cli
pip install -e .
```

Or if you have Poetry:
```bash
cd cli
poetry install
poetry run gates-ingest --help
```

#### Upload Documents:

```bash
# Upload a single file
gates-ingest ingest gates-test-documents/invoices/commercial_invoice_electronics_001.txt \
  --collection "test-batch-1"

# Upload an entire folder (all files recursively)
gates-ingest ingest gates-test-documents/invoices \
  --collection "test-batch-1"

# Upload all test documents
gates-ingest ingest gates-test-documents \
  --collection "test-batch-1"
```

#### Check Status:

```bash
# List recent jobs
gates-ingest status

# List all documents
gates-ingest documents list --collection test-batch-1

# Show specific document details
gates-ingest documents show <document-id>

# Search documents semantically
gates-ingest search "pharmaceutical products from India" --semantic
```

---

### Method 3: API (cURL)

#### Upload a single file:

```bash
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@gates-test-documents/invoices/commercial_invoice_electronics_001.txt" \
  -F "tenant_id=default" \
  -F "collection=test-batch-1"
```

#### Upload multiple files:

```bash
# Upload all invoices
for file in gates-test-documents/invoices/*; do
  curl -X POST http://localhost:8001/api/v1/documents/upload \
    -F "file=@$file" \
    -F "tenant_id=default" \
    -F "collection=test-batch-1"
done
```

#### Check status:

```bash
# List documents
curl http://localhost:8001/api/v1/documents?tenant_id=default

# Get specific document
curl http://localhost:8001/api/v1/documents/<document-id>

# Semantic search
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "pharmaceutical products from India",
    "tenant_id": "default",
    "limit": 10
  }'
```

---

## 📋 Test Document Inventory

Your `gates-test-documents` folder contains:

### Invoices (3 files)
- `invoices/commercial_invoice_electronics_001.txt` - Electronics from China
- `invoices/commercial_invoice_pharmaceutical_089.txt` - Pharmaceuticals from India
- `invoices/packing_list_auto_parts_PL-2024-AUTO-0425.csv` - Auto parts from Mexico (CSV)

### Transport Documents (2 files)
- `transport/bill_of_lading_furniture_MAEU234567890.txt` - Furniture from Vietnam
- `transport/air_waybill_fresh_produce_160-12345678.txt` - Fresh produce from Thailand

### Certificates (1 file)
- `certificates/certificate_of_origin_textile_BD-2024-015678.txt` - Textiles from Bangladesh

### Spreadsheets (1 file)
- `spreadsheets/import_entry_summary_123-4567890-5.xlsx` - Entry summary (Excel)

**Total: 7 documents**

---

## 🚀 Recommended Test Flow

### Step 1: Upload All Documents

```bash
# Using CLI (recommended)
gates-ingest ingest gates-test-documents --collection "test-batch-1"

# Or use Web UI - just drag the entire folder!
```

### Step 2: Monitor Processing

```bash
# Watch job status
watch -n 5 'gates-ingest status'

# Or check in Web UI - refresh the page
```

### Step 3: Test Semantic Search

Try these queries:

```bash
# Find pharmaceutical products
gates-ingest search "pharmaceutical API from India" --semantic

# Find furniture shipments
gates-ingest search "wooden furniture Vietnam" --semantic

# Find automotive parts
gates-ingest search "brake disc suspension parts Mexico" --semantic

# Find textiles with GSP
gates-ingest search "cotton garments Bangladesh GSP" --semantic

# Find temperature-controlled cargo
gates-ingest search "temperature controlled perishable cargo" --semantic
```

### Step 4: View Extracted Data

```bash
# List all documents
gates-ingest documents list --collection test-batch-1

# View specific document details
gates-ingest documents show <document-id>
```

---

## 🔍 What Happens During Processing?

1. **Upload** → Document is stored and metadata extracted
2. **Extract** → Text is extracted from PDF/CSV/Excel/TXT files
3. **Normalize** → AI structures the data into:
   - Commercial invoices → `commercial_invoices` table
   - Line items → `invoice_line_items` table
   - Transport docs → `transport_documents` table
   - Parties → `parties` table
   - Import entries → `import_entries` table
4. **Vectorize** → Creates embeddings for semantic search
5. **Completed** → Document is ready for search and analysis

---

## 🐛 Troubleshooting

### Services not running?

```bash
# Check if services are up
docker-compose -f infra/docker-compose.yml ps

# Start services if needed
docker-compose -f infra/docker-compose.yml up -d

# Check logs
docker-compose -f infra/docker-compose.yml logs worker
docker-compose -f infra/docker-compose.yml logs backend
```

### Documents stuck in "processing"?

- Check worker logs: `docker-compose -f infra/docker-compose.yml logs worker`
- Ensure OpenAI API key is set in `.env` file
- Check Redis is running: `docker-compose -f infra/docker-compose.yml ps redis`

### CLI not found?

```bash
# Install CLI
cd cli
pip install -e .

# Or with Poetry
cd cli
poetry install
```

### API connection errors?

- Verify backend is running: `curl http://localhost:8001/health`
- Check port 8001 is not blocked
- Ensure `.env` file has correct `DATABASE_URL`

---

## 📊 Expected Results

After processing, you should see:

- **7 documents** in "completed" status
- **2 commercial invoices** extracted
- **2 transport documents** extracted
- **1 certificate** extracted
- **1 import entry** extracted
- **Multiple line items** from invoices
- **Multiple parties** (importers, exporters, carriers)

---

## 🎉 Next Steps

1. **Explore the Web UI** at http://localhost:3001
2. **Try semantic search** with natural language queries
3. **View extracted data** for each document
4. **Test filtering** by collection, status, or document type
5. **Upload your own documents** to test with real data

---

**Happy Ingesting! 🚀**
