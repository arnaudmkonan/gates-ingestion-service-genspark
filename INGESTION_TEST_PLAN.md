# 🧪 G.A.T.E.S. Ingestion Service - Comprehensive Test Plan

This document provides a step-by-step testing plan to validate all ingestion functionalities using the test documents in `gates-test-documents/`.

---

## 📋 Test Overview

**Test Documents Available**: 7 documents
- 2 Commercial Invoices (TXT)
- 1 Packing List (CSV)
- 2 Transport Documents (TXT)
- 1 Certificate of Origin (TXT)
- 1 Import Entry Summary (XLSX)

**Test Methods**: Web UI, CLI, API (cURL)

---

## 🎯 Phase 1: Pre-Flight Checks

### Task 1.1: Verify Infrastructure Services
**Objective**: Ensure all required services are running

**Steps**:
```bash
# Check Docker services status
docker-compose -f infra/docker-compose.yml ps

# Expected: All services should be "Up"
# - db (PostgreSQL)
# - redis
# - backend
# - worker
# - frontend
```

**Verification**:
- [ ] All 5 services show "Up" status
- [ ] No services show "Restarting" or "Exited"

---

### Task 1.2: Verify Service Health Endpoints
**Objective**: Confirm services are responding correctly

**Steps**:
```bash
# Backend health check
curl http://localhost:8001/health

# Frontend accessibility
curl -I http://localhost:3001

# Database connectivity (via backend)
curl http://localhost:8001/api/v1/documents?tenant_id=default&page_size=1
```

**Verification**:
- [ ] Backend returns 200 OK
- [ ] Frontend returns 200 OK
- [ ] API endpoint returns valid JSON (even if empty list)

---

### Task 1.3: Verify Environment Configuration
**Objective**: Ensure OpenAI API key and other configs are set

**Steps**:
```bash
# Check .env file exists
cat .env | grep OPENAI_API_KEY

# Verify Redis is accessible
docker-compose -f infra/docker-compose.yml exec redis redis-cli ping
# Should return: PONG
```

**Verification**:
- [ ] OPENAI_API_KEY is set (not empty)
- [ ] Redis responds with PONG
- [ ] DATABASE_URL is configured

---

## 📤 Phase 2: Upload Testing

### Task 2.1: Single File Upload via Web UI
**Objective**: Test basic file upload through the web interface

**Steps**:
1. Open browser: http://localhost:3001
2. Navigate to upload section
3. Upload: `gates-test-documents/invoices/commercial_invoice_electronics_001.txt`
4. Set collection: `test-batch-1`
5. Click upload/submit

**Verification**:
- [ ] File appears in document list
- [ ] Document status shows "uploaded" or "processing"
- [ ] Document ID is displayed
- [ ] Collection name is set correctly

---

### Task 2.2: Single File Upload via CLI
**Objective**: Test CLI upload functionality

**Steps**:
```bash
# Install CLI if not already installed
cd cli
pip install -e .

# Upload single file
gates-ingest ingest ../gates-test-documents/invoices/commercial_invoice_pharmaceutical_089.txt \
  --collection "test-batch-1"
```

**Verification**:
- [ ] CLI command executes without errors
- [ ] Output shows: "✅ Uploaded: <document-id>"
- [ ] Status shows: "uploaded"
- [ ] Document appears in web UI

---

### Task 2.3: Single File Upload via API (cURL)
**Objective**: Test direct API upload endpoint

**Steps**:
```bash
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@gates-test-documents/transport/bill_of_lading_furniture_MAEU234567890.txt" \
  -F "tenant_id=default" \
  -F "collection=test-batch-1"
```

**Verification**:
- [ ] API returns 200 OK
- [ ] Response JSON contains document ID
- [ ] Response shows status: "uploaded"
- [ ] Document appears in web UI and CLI list

---

### Task 2.4: Directory Upload via CLI
**Objective**: Test recursive directory upload

**Steps**:
```bash
# Upload entire invoices folder
gates-ingest ingest gates-test-documents/invoices \
  --collection "test-batch-1"

# Upload entire transport folder
gates-ingest ingest gates-test-documents/transport \
  --collection "test-batch-1"
```

**Verification**:
- [ ] CLI processes all files in directory
- [ ] Each file gets uploaded successfully
- [ ] All files assigned to same collection
- [ ] Total count matches expected (3 files from invoices, 2 from transport)

---

### Task 2.5: Multiple File Types Upload
**Objective**: Test different file formats (TXT, CSV, XLSX)

**Steps**:
```bash
# Upload CSV file
gates-ingest ingest gates-test-documents/invoices/packing_list_auto_parts_PL-2024-AUTO-0425.csv \
  --collection "test-batch-1"

# Upload XLSX file
gates-ingest ingest gates-test-documents/spreadsheets/import_entry_summary_123-4567890-5.xlsx \
  --collection "test-batch-1"

# Upload certificate
gates-ingest ingest gates-test-documents/certificates/certificate_of_origin_textile_BD-2024-015678.txt \
  --collection "test-batch-1"
```

**Verification**:
- [ ] CSV file uploads successfully
- [ ] XLSX file uploads successfully
- [ ] TXT certificate uploads successfully
- [ ] Each file type is recognized correctly (check mime_type/extension)

---

### Task 2.6: Bulk Upload All Documents
**Objective**: Upload all 7 test documents at once

**Steps**:
```bash
# Upload entire test documents folder
gates-ingest ingest gates-test-documents \
  --collection "test-batch-complete"
```

**Verification**:
- [ ] All 7 documents upload successfully
- [ ] Each document gets unique ID
- [ ] All assigned to collection "test-batch-complete"
- [ ] No upload errors or timeouts

---

## ⚙️ Phase 3: Processing Verification

### Task 3.1: Monitor Job Creation
**Objective**: Verify jobs are created for each uploaded document

**Steps**:
```bash
# List recent jobs
gates-ingest status --limit 10

# Or via API
curl http://localhost:8001/api/v1/jobs?tenant_id=default&page_size=10
```

**Verification**:
- [ ] Each uploaded document has at least one job
- [ ] Job stage is "extract"
- [ ] Job status is "queued" or "running"
- [ ] Job document_id matches uploaded document

---

### Task 3.2: Monitor Extract Stage
**Objective**: Verify documents progress through EXTRACT stage

**Steps**:
```bash
# Watch worker logs
docker-compose -f infra/docker-compose.yml logs worker --tail 50 -f

# In another terminal, check job status
watch -n 2 'gates-ingest status --limit 5'
```

**Verification**:
- [ ] Jobs transition from "queued" → "running" → "completed"
- [ ] Worker logs show extraction activity
- [ ] Documents get "inferred_doc_type" set (e.g., "commercial_invoice", "bill_of_lading")
- [ ] Raw chunks are created (check via API)

---

### Task 3.3: Verify Raw Chunk Creation
**Objective**: Confirm text extraction creates raw chunks

**Steps**:
```bash
# Get a document ID from previous uploads
DOC_ID="<document-id-from-upload>"

# Get document details
curl http://localhost:8001/api/v1/documents/$DOC_ID

# Get raw chunks (if endpoint exists)
curl http://localhost:8001/api/v1/documents/$DOC_ID/chunks
```

**Verification**:
- [ ] Document shows status "processing" or "completed"
- [ ] Raw chunks exist for the document
- [ ] Chunk text contains extracted content
- [ ] Chunks are properly linked to document

---

### Task 3.4: Monitor Normalize Stage
**Objective**: Verify NORMALIZE stage processes documents

**Steps**:
```bash
# Check for normalize jobs
curl "http://localhost:8001/api/v1/jobs?tenant_id=default&stage=normalize&status=running"

# Watch worker logs for normalization
docker-compose -f infra/docker-compose.yml logs worker --tail 100 | grep -i normalize
```

**Verification**:
- [ ] Normalize jobs are created after extract completes
- [ ] Normalize jobs progress: queued → running → completed
- [ ] Worker logs show normalization activity
- [ ] No normalization errors in logs

---

### Task 3.5: Monitor Vectorize Stage
**Objective**: Verify VECTORIZE stage creates embeddings

**Steps**:
```bash
# Check for vectorize jobs
curl "http://localhost:8001/api/v1/jobs?tenant_id=default&stage=vectorize&status=running"

# Watch worker logs
docker-compose -f infra/docker-compose.yml logs worker --tail 100 | grep -i vector
```

**Verification**:
- [ ] Vectorize jobs are created after normalize completes
- [ ] Vectorize jobs complete successfully
- [ ] Worker logs show embedding generation
- [ ] Document status becomes "completed"

---

### Task 3.6: Verify Complete Processing Pipeline
**Objective**: Confirm a document completes all stages

**Steps**:
```bash
# Get a document ID
DOC_ID="<document-id>"

# Check document status
gates-ingest documents show $DOC_ID

# Check all jobs for this document
curl "http://localhost:8001/api/v1/jobs?document_id=$DOC_ID"
```

**Verification**:
- [ ] Document status is "completed"
- [ ] Three jobs exist: EXTRACT, NORMALIZE, VECTORIZE
- [ ] All three jobs have status "completed"
- [ ] No failed jobs
- [ ] Processing time is reasonable (< 5 minutes per document)

---

## 📊 Phase 4: Data Extraction Validation

### Task 4.1: Verify Commercial Invoice Extraction
**Objective**: Validate commercial invoice data is extracted correctly

**Steps**:
```bash
# Find an invoice document
DOC_ID="<invoice-document-id>"

# Get normalized data
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized

# Or via CLI
gates-ingest documents show $DOC_ID
```

**Verification**:
- [ ] Commercial invoice record exists in normalized data
- [ ] Invoice number is extracted (e.g., "001", "089")
- [ ] Invoice date is extracted
- [ ] Total amount is extracted (e.g., "$149,325.00", "$419,190.69")
- [ ] Currency is extracted (e.g., "USD")
- [ ] Exporter/importer names are extracted

---

### Task 4.2: Verify Invoice Line Items Extraction
**Objective**: Validate line items are extracted from invoices

**Steps**:
```bash
# Get normalized data for invoice
DOC_ID="<invoice-document-id>"
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.invoices[0].line_items'
```

**Verification**:
- [ ] Line items array exists
- [ ] Correct number of line items (6 for electronics, 5 for pharmaceutical)
- [ ] Each line item has: description, quantity, unit_price, total
- [ ] HS codes are extracted (if present)
- [ ] Product descriptions are accurate

---

### Task 4.3: Verify Transport Document Extraction
**Objective**: Validate bill of lading and air waybill data

**Steps**:
```bash
# Find transport document
DOC_ID="<transport-document-id>"

# Get normalized data
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.transport_documents'
```

**Verification**:
- [ ] Transport document record exists
- [ ] B/L or AWB number is extracted (e.g., "MAEU234567890", "160-12345678")
- [ ] Carrier name is extracted (e.g., "Maersk Line", "Thai Cargo")
- [ ] Container numbers are extracted (if applicable)
- [ ] Weight/volume data is extracted
- [ ] Origin/destination ports are extracted

---

### Task 4.4: Verify Party Extraction
**Objective**: Validate parties (importers, exporters, carriers) are extracted

**Steps**:
```bash
# Get normalized data
DOC_ID="<document-id>"
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.parties'
```

**Verification**:
- [ ] Parties array exists
- [ ] Exporter/shipper party is extracted
- [ ] Importer/consignee party is extracted
- [ ] Carrier party is extracted (for transport docs)
- [ ] Party names are accurate
- [ ] Addresses are extracted (if present)

---

### Task 4.5: Verify CSV Packing List Extraction
**Objective**: Validate CSV file parsing and extraction

**Steps**:
```bash
# Find packing list document
DOC_ID="<packing-list-document-id>"

# Get normalized data
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized
```

**Verification**:
- [ ] Document type is inferred as "packing_list" or similar
- [ ] CSV data is parsed correctly
- [ ] Line items are extracted (should have ~50 items)
- [ ] Product descriptions are accurate
- [ ] Quantities and weights are extracted

---

### Task 4.6: Verify Excel Entry Summary Extraction
**Objective**: Validate XLSX file parsing

**Steps**:
```bash
# Find entry summary document
DOC_ID="<entry-summary-document-id>"

# Get normalized data
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.import_entries'
```

**Verification**:
- [ ] Document type is inferred correctly
- [ ] Excel data is parsed
- [ ] Entry number is extracted (e.g., "123-4567890-5")
- [ ] Line items are extracted
- [ ] Duty calculations are extracted (if present)
- [ ] HTS codes are extracted

---

### Task 4.7: Verify Certificate of Origin Extraction
**Objective**: Validate certificate data extraction

**Steps**:
```bash
# Find certificate document
DOC_ID="<certificate-document-id>"

# Get normalized data
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized
```

**Verification**:
- [ ] Certificate data is extracted
- [ ] Certificate number is extracted (e.g., "BD/2024/COO/015678")
- [ ] Issuing country is extracted
- [ ] GSP/preferential treatment info is extracted
- [ ] Product descriptions are extracted

---

## 🔍 Phase 5: Search Functionality Testing

### Task 5.1: Basic Semantic Search
**Objective**: Test semantic search with simple query

**Steps**:
```bash
# Search for pharmaceutical products
gates-ingest search "pharmaceutical products from India" --semantic

# Or via API
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "pharmaceutical products from India",
    "tenant_id": "default",
    "limit": 10
  }'
```

**Verification**:
- [ ] Search returns results
- [ ] Results include pharmaceutical invoice document
- [ ] Similarity scores are between 0 and 1
- [ ] Results are ordered by similarity (highest first)
- [ ] Chunk text snippets are returned

---

### Task 5.2: Search for Transport Documents
**Objective**: Test semantic search for shipping documents

**Steps**:
```bash
# Search for furniture shipments
gates-ingest search "wooden furniture Vietnam" --semantic

# Search for temperature controlled cargo
gates-ingest search "temperature controlled perishable cargo" --semantic
```

**Verification**:
- [ ] Furniture BOL appears in results
- [ ] Air waybill for fresh produce appears in results
- [ ] Results are relevant to query
- [ ] Similarity scores are reasonable (> 0.5)

---

### Task 5.3: Search for Automotive Parts
**Objective**: Test search for specific product categories

**Steps**:
```bash
# Search for automotive parts
gates-ingest search "brake disc suspension parts Mexico" --semantic
```

**Verification**:
- [ ] Packing list document appears in results
- [ ] Results mention automotive parts
- [ ] Mexico/USMCA references are found

---

### Task 5.4: Search with Collection Filter
**Objective**: Test search filtering by collection

**Steps**:
```bash
# Search within specific collection
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "electronics",
    "tenant_id": "default",
    "collection": "test-batch-1",
    "limit": 10
  }'
```

**Verification**:
- [ ] Results only include documents from specified collection
- [ ] Documents from other collections are excluded
- [ ] Filtering works correctly

---

### Task 5.5: Search with Document Type Filter
**Objective**: Test search filtering by document type

**Steps**:
```bash
# Search only invoices
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "commercial invoice",
    "tenant_id": "default",
    "doc_type": "commercial_invoice",
    "limit": 10
  }'
```

**Verification**:
- [ ] Results only include specified document type
- [ ] Other document types are excluded
- [ ] Filtering works correctly

---

### Task 5.6: Search Result Quality Check
**Objective**: Verify search results are relevant and accurate

**Steps**:
```bash
# Test multiple queries
gates-ingest search "cotton garments Bangladesh GSP" --semantic
gates-ingest search "HS code 8473" --semantic
gates-ingest search "container shipment" --semantic
```

**Verification**:
- [ ] Top results are highly relevant to query
- [ ] Similarity scores decrease appropriately
- [ ] Chunk text snippets contain query-relevant content
- [ ] Results include correct document metadata

---

## 🎯 Phase 6: Document Listing and Filtering

### Task 6.1: List All Documents
**Objective**: Test document listing endpoint

**Steps**:
```bash
# List all documents
gates-ingest documents list

# Or via API
curl "http://localhost:8001/api/v1/documents?tenant_id=default&page_size=20"
```

**Verification**:
- [ ] All uploaded documents appear in list
- [ ] Pagination works (if more than page_size documents)
- [ ] Document metadata is displayed correctly
- [ ] Total count matches expected number

---

### Task 6.2: Filter Documents by Status
**Objective**: Test status filtering

**Steps**:
```bash
# List completed documents
curl "http://localhost:8001/api/v1/documents?tenant_id=default&status=completed"

# List processing documents
curl "http://localhost:8001/api/v1/documents?tenant_id=default&status=processing"
```

**Verification**:
- [ ] Only documents with specified status are returned
- [ ] Filtering works correctly
- [ ] Status values match expected (uploaded, processing, completed, error)

---

### Task 6.3: Filter Documents by Collection
**Objective**: Test collection filtering

**Steps**:
```bash
# List documents in collection
gates-ingest documents list --collection test-batch-1

# Or via API
curl "http://localhost:8001/api/v1/documents?tenant_id=default&collection=test-batch-1"
```

**Verification**:
- [ ] Only documents from specified collection are returned
- [ ] Collection filter works correctly
- [ ] Documents from other collections are excluded

---

### Task 6.4: Filter Documents by Type
**Objective**: Test document type filtering

**Steps**:
```bash
# List only invoices
curl "http://localhost:8001/api/v1/documents?tenant_id=default&doc_type=commercial_invoice"

# List only transport documents
curl "http://localhost:8001/api/v1/documents?tenant_id=default&doc_type=bill_of_lading"
```

**Verification**:
- [ ] Only documents of specified type are returned
- [ ] Type filter works correctly
- [ ] Inferred document types are accurate

---

## 🐛 Phase 7: Error Handling and Edge Cases

### Task 7.1: Test Invalid File Upload
**Objective**: Verify error handling for invalid files

**Steps**:
```bash
# Try uploading a corrupted file
echo "corrupted data" > /tmp/corrupted.pdf
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@/tmp/corrupted.pdf" \
  -F "tenant_id=default"
```

**Verification**:
- [ ] Upload fails gracefully
- [ ] Error message is returned
- [ ] No partial data is stored
- [ ] System remains stable

---

### Task 7.2: Test Missing Required Fields
**Objective**: Verify validation for required fields

**Steps**:
```bash
# Upload without tenant_id
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -F "file=@gates-test-documents/invoices/commercial_invoice_electronics_001.txt"
```

**Verification**:
- [ ] API returns 422 validation error
- [ ] Error message indicates missing field
- [ ] No document is created

---

### Task 7.3: Test Very Large File
**Objective**: Verify handling of large files (if applicable)

**Steps**:
```bash
# Create a large file (if you want to test)
# Note: Skip if not relevant for your use case
```

**Verification**:
- [ ] Large files are handled appropriately
- [ ] Timeout or size limits are enforced
- [ ] Error messages are clear

---

### Task 7.4: Test Duplicate Upload
**Objective**: Verify behavior when same file is uploaded twice

**Steps**:
```bash
# Upload same file twice
gates-ingest ingest gates-test-documents/invoices/commercial_invoice_electronics_001.txt \
  --collection "test-duplicate"

# Upload again
gates-ingest ingest gates-test-documents/invoices/commercial_invoice_electronics_001.txt \
  --collection "test-duplicate"
```

**Verification**:
- [ ] Both uploads succeed
- [ ] Two separate document records are created
- [ ] Each has unique document ID
- [ ] Both can be processed independently

---

### Task 7.5: Test Empty Search Query
**Objective**: Verify search handles empty queries

**Steps**:
```bash
# Search with empty query
curl -X POST http://localhost:8001/api/v1/search/semantic \
  -H "Content-Type: application/json" \
  -d '{
    "query": "",
    "tenant_id": "default",
    "limit": 10
  }'
```

**Verification**:
- [ ] API returns appropriate error or empty results
- [ ] Error message is clear
- [ ] System doesn't crash

---

### Task 7.6: Test Non-Existent Document Access
**Objective**: Verify error handling for invalid document IDs

**Steps**:
```bash
# Try to access non-existent document
curl http://localhost:8001/api/v1/documents/00000000-0000-0000-0000-000000000000
```

**Verification**:
- [ ] API returns 404 Not Found
- [ ] Error message is clear
- [ ] No system errors

---

## 🔗 Phase 8: Integration Tests

### Task 8.1: End-to-End Workflow Test
**Objective**: Complete workflow from upload to search

**Steps**:
1. Upload a new document via Web UI
2. Monitor processing via CLI: `gates-ingest status`
3. Wait for completion
4. Verify normalized data via API
5. Test semantic search for the document

**Verification**:
- [ ] All stages complete successfully
- [ ] Data is extracted correctly
- [ ] Document is searchable
- [ ] No errors in any stage

---

### Task 8.2: Cross-Document Reference Test
**Objective**: Verify related documents can be found together

**Steps**:
```bash
# Upload certificate and entry summary (related documents)
gates-ingest ingest gates-test-documents/certificates/certificate_of_origin_textile_BD-2024-015678.txt \
  --collection "test-related"

gates-ingest ingest gates-test-documents/spreadsheets/import_entry_summary_123-4567890-5.xlsx \
  --collection "test-related"

# Search for common terms
gates-ingest search "Fashion Forward Retail Corporation" --semantic
```

**Verification**:
- [ ] Both documents are found in search
- [ ] Related documents appear together
- [ ] Collection grouping works

---

### Task 8.3: Concurrent Upload Test
**Objective**: Test multiple simultaneous uploads

**Steps**:
```bash
# Upload multiple files simultaneously (in parallel)
for file in gates-test-documents/invoices/*; do
  gates-ingest ingest "$file" --collection "test-concurrent" &
done
wait

# Check all uploads succeeded
gates-ingest documents list --collection test-concurrent
```

**Verification**:
- [ ] All uploads succeed
- [ ] No race conditions
- [ ] All documents are processed
- [ ] System remains stable

---

### Task 8.4: Worker Recovery Test
**Objective**: Verify worker handles interruptions gracefully

**Steps**:
1. Upload a document
2. While processing, restart worker: `docker-compose -f infra/docker-compose.yml restart worker`
3. Wait for worker to resume
4. Check if document completes processing

**Verification**:
- [ ] Worker resumes processing
- [ ] Document eventually completes
- [ ] No data loss
- [ ] Jobs are retried if needed

---

## 📊 Phase 9: Data Validation and Quality Checks

### Task 9.1: Verify Data Completeness
**Objective**: Ensure all expected fields are extracted

**Steps**:
```bash
# Get normalized data for each document type
# Check invoices
DOC_ID="<invoice-id>"
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.'

# Check transport docs
DOC_ID="<transport-doc-id>"
curl http://localhost:8001/api/v1/documents/$DOC_ID/normalized | jq '.'
```

**Verification**:
- [ ] All key fields are present
- [ ] No critical data is missing
- [ ] Data types are correct (dates, numbers, strings)

---

### Task 9.2: Verify Data Accuracy
**Objective**: Compare extracted data with source documents

**Steps**:
1. Open source document: `gates-test-documents/invoices/commercial_invoice_electronics_001.txt`
2. Get extracted data via API
3. Compare key values:
   - Invoice number
   - Total amount
   - Exporter/importer names
   - Line item counts

**Verification**:
- [ ] Extracted values match source document
- [ ] No data corruption
- [ ] Numbers are accurate
- [ ] Text is preserved correctly

---

### Task 9.3: Verify Vector Embeddings Quality
**Objective**: Ensure embeddings enable good search results

**Steps**:
```bash
# Perform multiple semantic searches
gates-ingest search "computer components" --semantic
gates-ingest search "pharmaceutical API" --semantic
gates-ingest search "furniture shipment" --semantic
```

**Verification**:
- [ ] Search results are semantically relevant
- [ ] Similarity scores are meaningful
- [ ] Top results match query intent
- [ ] Embeddings capture document meaning

---

## ✅ Phase 10: Final Validation

### Task 10.1: Complete Test Document Set Validation
**Objective**: Verify all 7 test documents processed successfully

**Steps**:
```bash
# List all documents
gates-ingest documents list --limit 100

# Count by status
curl "http://localhost:8001/api/v1/documents?tenant_id=default&page_size=100" | \
  jq '.documents | group_by(.status) | map({status: .[0].status, count: length})'
```

**Verification**:
- [ ] All 7 documents are uploaded
- [ ] All documents show status "completed"
- [ ] No documents stuck in "processing" or "error"
- [ ] Total count matches expected

---

### Task 10.2: Database State Verification
**Objective**: Verify database contains expected normalized data

**Steps**:
```bash
# Connect to database (if you have psql access)
docker-compose -f infra/docker-compose.yml exec db psql -U postgres -d gates_ingestion -c "
  SELECT 
    (SELECT COUNT(*) FROM documents) as total_documents,
    (SELECT COUNT(*) FROM commercial_invoices) as total_invoices,
    (SELECT COUNT(*) FROM invoice_line_items) as total_line_items,
    (SELECT COUNT(*) FROM transport_documents) as total_transport_docs,
    (SELECT COUNT(*) FROM document_chunks) as total_chunks;
"
```

**Verification**:
- [ ] Document count matches uploaded documents
- [ ] Commercial invoices exist (at least 2)
- [ ] Line items exist (at least 11 total: 6+5)
- [ ] Transport documents exist (at least 2)
- [ ] Document chunks exist (for vector search)

---

### Task 10.3: Performance Metrics
**Objective**: Measure processing performance

**Steps**:
```bash
# Check job processing times
curl "http://localhost:8001/api/v1/jobs?tenant_id=default&page_size=50" | \
  jq '.jobs[] | {stage: .stage, status: .status, created_at: .created_at, updated_at: .updated_at}'
```

**Verification**:
- [ ] Average processing time per document < 5 minutes
- [ ] Extract stage completes quickly (< 1 minute)
- [ ] Normalize stage completes (< 2 minutes)
- [ ] Vectorize stage completes (< 2 minutes)

---

### Task 10.4: Generate Test Report
**Objective**: Create summary of test results

**Steps**:
1. Document all test results
2. Note any failures or issues
3. Record performance metrics
4. List any recommendations

**Verification**:
- [ ] Test report is complete
- [ ] All phases are documented
- [ ] Issues are clearly identified
- [ ] Recommendations are provided

---

## 📝 Test Execution Checklist

Use this checklist to track your progress:

### Phase 1: Pre-Flight Checks
- [ ] Task 1.1: Verify Infrastructure Services
- [ ] Task 1.2: Verify Service Health Endpoints
- [ ] Task 1.3: Verify Environment Configuration

### Phase 2: Upload Testing
- [ ] Task 2.1: Single File Upload via Web UI
- [ ] Task 2.2: Single File Upload via CLI
- [ ] Task 2.3: Single File Upload via API
- [ ] Task 2.4: Directory Upload via CLI
- [ ] Task 2.5: Multiple File Types Upload
- [ ] Task 2.6: Bulk Upload All Documents

### Phase 3: Processing Verification
- [ ] Task 3.1: Monitor Job Creation
- [ ] Task 3.2: Monitor Extract Stage
- [ ] Task 3.3: Verify Raw Chunk Creation
- [ ] Task 3.4: Monitor Normalize Stage
- [ ] Task 3.5: Monitor Vectorize Stage
- [ ] Task 3.6: Verify Complete Processing Pipeline

### Phase 4: Data Extraction Validation
- [ ] Task 4.1: Verify Commercial Invoice Extraction
- [ ] Task 4.2: Verify Invoice Line Items Extraction
- [ ] Task 4.3: Verify Transport Document Extraction
- [ ] Task 4.4: Verify Party Extraction
- [ ] Task 4.5: Verify CSV Packing List Extraction
- [ ] Task 4.6: Verify Excel Entry Summary Extraction
- [ ] Task 4.7: Verify Certificate of Origin Extraction

### Phase 5: Search Functionality Testing
- [ ] Task 5.1: Basic Semantic Search
- [ ] Task 5.2: Search for Transport Documents
- [ ] Task 5.3: Search for Automotive Parts
- [ ] Task 5.4: Search with Collection Filter
- [ ] Task 5.5: Search with Document Type Filter
- [ ] Task 5.6: Search Result Quality Check

### Phase 6: Document Listing and Filtering
- [ ] Task 6.1: List All Documents
- [ ] Task 6.2: Filter Documents by Status
- [ ] Task 6.3: Filter Documents by Collection
- [ ] Task 6.4: Filter Documents by Type

### Phase 7: Error Handling and Edge Cases
- [ ] Task 7.1: Test Invalid File Upload
- [ ] Task 7.2: Test Missing Required Fields
- [ ] Task 7.3: Test Very Large File (if applicable)
- [ ] Task 7.4: Test Duplicate Upload
- [ ] Task 7.5: Test Empty Search Query
- [ ] Task 7.6: Test Non-Existent Document Access

### Phase 8: Integration Tests
- [ ] Task 8.1: End-to-End Workflow Test
- [ ] Task 8.2: Cross-Document Reference Test
- [ ] Task 8.3: Concurrent Upload Test
- [ ] Task 8.4: Worker Recovery Test

### Phase 9: Data Validation and Quality Checks
- [ ] Task 9.1: Verify Data Completeness
- [ ] Task 9.2: Verify Data Accuracy
- [ ] Task 9.3: Verify Vector Embeddings Quality

### Phase 10: Final Validation
- [ ] Task 10.1: Complete Test Document Set Validation
- [ ] Task 10.2: Database State Verification
- [ ] Task 10.3: Performance Metrics
- [ ] Task 10.4: Generate Test Report

---

## 🎯 Expected Results Summary

After completing all tests, you should have:

- ✅ **7 documents** uploaded and processed
- ✅ **2 commercial invoices** with normalized data
- ✅ **11+ invoice line items** extracted
- ✅ **2 transport documents** extracted
- ✅ **1 packing list** (CSV) processed
- ✅ **1 entry summary** (XLSX) processed
- ✅ **1 certificate of origin** processed
- ✅ **All documents** searchable via semantic search
- ✅ **No processing errors** or stuck jobs
- ✅ **All API endpoints** functioning correctly
- ✅ **All three upload methods** (Web UI, CLI, API) working

---

## 🐛 Troubleshooting Guide

### Documents Not Processing?
1. Check worker logs: `docker-compose -f infra/docker-compose.yml logs worker`
2. Verify OpenAI API key is set
3. Check Redis is running: `docker-compose -f infra/docker-compose.yml ps redis`
4. Verify database is accessible

### Search Returns No Results?
1. Ensure documents completed vectorize stage
2. Check document_chunks table has data
3. Verify embeddings were generated (check worker logs)
4. Try broader search queries

### Upload Fails?
1. Check backend logs: `docker-compose -f infra/docker-compose.yml logs backend`
2. Verify file size limits
3. Check storage configuration
4. Verify tenant_id is valid UUID format

### Jobs Stuck in "Queued"?
1. Check worker is running: `docker-compose -f infra/docker-compose.yml ps worker`
2. Check Redis queue: `docker-compose -f infra/docker-compose.yml exec redis redis-cli LLEN rq:queue:default`
3. Restart worker if needed: `docker-compose -f infra/docker-compose.yml restart worker`

---

**Happy Testing! 🚀**

This test plan covers all major ingestion functionalities. Execute tasks systematically and document any issues you encounter.
