# 📦 G.A.T.E.S. Test Documents Collection

This folder contains **realistic test documents** for testing the G.A.T.E.S. Ingestion Service. These documents represent common customs and trade documentation used in international shipping.

---

## 📁 Document Inventory

### 📄 Commercial Invoices (2 documents)

**1. Electronics Invoice - China to USA**
- **File**: `invoices/commercial_invoice_electronics_001.txt`
- **Exporter**: TechParts Manufacturing (Shenzhen), China
- **Importer**: American Electronics Distribution Inc., USA
- **Products**: Computer components (motherboards, GPUs, power supplies, cases, fans, cables)
- **Value**: USD $149,325.00
- **Format**: Text/Plain
- **Key Features**: 
  - 6 line items with HS codes
  - FOB Shenzhen terms
  - Container details (40' HQ)
  - RoHS and FCC compliance

**2. Pharmaceutical Invoice - India to USA**
- **File**: `invoices/commercial_invoice_pharmaceutical_089.txt`
- **Exporter**: BioPharm Industries Pvt. Ltd., India
- **Importer**: MedSupply Wholesale Corporation, USA
- **Products**: Active Pharmaceutical Ingredients (APIs) and excipients
- **Value**: USD $419,190.69 (CIF)
- **Format**: Text/Plain
- **Key Features**:
  - 5 line items (Metformin, Atorvastatin, Losartan, Amoxicillin, MCC)
  - Temperature-controlled shipping (reefer container)
  - WHO GMP certification
  - FDA Drug Master File references
  - Regulatory compliance details

---

### 🚢 Transport Documents (2 documents)

**3. Bill of Lading - Vietnam to USA**
- **File**: `transport/bill_of_lading_furniture_MAEU234567890.txt`
- **Carrier**: Maersk Line
- **B/L Number**: MAEU234567890
- **Shipper**: Vietnam Furniture Export Company
- **Consignee**: TO ORDER OF Bank of America
- **Notify**: HomeStyle Furniture Imports LLC, Seattle
- **Cargo**: Wooden furniture (dining sets, wardrobes, coffee tables, bookshelves)
- **Containers**: 3 x 40' HC
- **Weight**: 28,450 kg
- **Format**: Text/Plain
- **Key Features**:
  - Complete container details with seal numbers
  - Fumigation certificate (ISPM-15 compliance)
  - Phytosanitary certificate
  - Freight COLLECT terms

**4. Air Waybill - Thailand to USA**
- **File**: `transport/air_waybill_fresh_produce_160-12345678.txt`
- **Carrier**: Thai Cargo International
- **AWB Number**: 160-12345678
- **Shipper**: Bangkok Fresh Produce Exporters
- **Consignee**: Asian Specialty Foods Distributors, Los Angeles
- **Cargo**: Fresh tropical fruits and vegetables (perishable)
- **Weight**: 2,250 kg (120 pieces)
- **Format**: Text/Plain
- **Key Features**:
  - Temperature-controlled cargo (2-8°C)
  - FDA Prior Notice submitted
  - 6 different fruit/vegetable types
  - Phytosanitary certification
  - Priority handling instructions

---

### 📋 Packing List (1 document)

**5. Automotive Parts Packing List - Mexico to USA**
- **File**: `invoices/packing_list_auto_parts_PL-2024-AUTO-0425.csv`
- **Exporter**: Automotriz Industrial Mexicana, Mexico
- **Importer**: Detroit Auto Parts Supply, USA
- **Products**: Automotive parts and components
- **Format**: CSV (Comma-Separated Values)
- **Key Features**:
  - 50 line items (carton-level detail)
  - Brake parts, suspension components, steering parts, CV axles, wheel bearings, exhaust parts
  - Total: 425 cartons, 18,500 kg
  - USMCA certification
  - OEM specifications compliance

---

### 🎫 Certificates (1 document)

**6. Certificate of Origin - Bangladesh to USA**
- **File**: `certificates/certificate_of_origin_textile_BD-2024-015678.txt`
- **Issuing Country**: Bangladesh
- **Certificate Type**: Form A (GSP - Generalized System of Preferences)
- **Certificate Number**: BD/2024/COO/015678
- **Exporter**: Bengal Textiles & Garments Ltd.
- **Consignee**: Fashion Forward Retail Corporation, Houston, USA
- **Products**: Textile products (T-shirts, trousers, sweaters, dress shirts)
- **Value**: USD $285,600.00
- **Format**: Text/Plain
- **Key Features**:
  - GSP preferential treatment eligibility
  - 4 line items with origin criteria
  - Local value addition percentages
  - Issued by Bangladesh Export Promotion Bureau
  - Valid for 6 months

---

### 📊 Spreadsheets (1 document)

**7. Import Entry Summary - CBP Form 7501 Equivalent**
- **File**: `spreadsheets/import_entry_summary_123-4567890-5.xlsx`
- **Entry Number**: 123-4567890-5
- **Format**: Microsoft Excel (.xlsx)
- **Importer**: Fashion Forward Retail Corporation
- **Port of Entry**: Houston, TX (4601)
- **Entry Date**: April 15, 2024
- **Products**: Men's cotton garments from Bangladesh
- **Total Value**: USD $285,600.00
- **Key Features**:
  - 4 line items with HTS codes
  - Duty calculations (16.5-19.7%)
  - MPF (Merchandise Processing Fee)
  - Formatted spreadsheet with formulas
  - Matches Certificate of Origin data

---

## 🎯 Test Scenarios

### Scenario 1: Electronics Import
**Documents**: Invoice #1 + Create your own BOL
- Test PDF extraction with tabular data
- HS code classification (8473.30, 8504.40, 8544.42)
- FOB terms handling
- Container tracking

### Scenario 2: Pharmaceutical Import (Complex Regulatory)
**Documents**: Invoice #2 + Air Waybill #4 (different cargo)
- Temperature-controlled shipment
- Regulatory compliance extraction
- API batch numbers and expiry dates
- Multiple certifications (WHO GMP, FDA DMF)

### Scenario 3: Furniture Import (Full Documentation Set)
**Documents**: Bill of Lading #3 + Create matching invoice
- Multi-container shipment
- Fumigation and phytosanitary requirements
- Freight collect terms
- Negotiable BOL (bank consignee)

### Scenario 4: Fresh Produce Import (Perishable)
**Documents**: Air Waybill #4
- Time-sensitive cargo
- Temperature monitoring
- FDA Prior Notice
- Multiple product types in one shipment

### Scenario 5: Automotive Parts (USMCA)
**Documents**: Packing List #5
- CSV format ingestion
- High line item count (50 items)
- USMCA certificate requirements
- Detailed carton-level packing data

### Scenario 6: Textile Import with GSP (Preferential Treatment)
**Documents**: Certificate of Origin #6 + Entry Summary #7
- GSP preferential duty rates
- Origin criteria verification
- Spreadsheet data extraction
- Duty calculation validation

### Scenario 7: Complete Entry Package
**Documents**: Entry Summary #7 + Certificate of Origin #6
- Excel file processing
- Cross-reference validation between documents
- Duty and fee calculations
- Entry-level summary data

---

## 🧪 Testing Checklist

### Document Ingestion Tests

- [ ] Upload each document via Web UI
- [ ] Verify document classification (commercial_invoice, bill_of_lading, etc.)
- [ ] Check extraction of key fields (invoice number, dates, parties)
- [ ] Validate line item extraction
- [ ] Test CSV parsing with packing list
- [ ] Test Excel file parsing with entry summary

### Normalization Tests

- [ ] Verify commercial_invoices table populated
- [ ] Check invoice_line_items created with proper linkage
- [ ] Validate transport_documents extraction
- [ ] Test parties extraction (importers, exporters, carriers)
- [ ] Verify HS code extraction
- [ ] Check monetary value parsing (different currencies)

### Search Tests

- [ ] Semantic search: "pharmaceutical products from India"
- [ ] Semantic search: "furniture shipments"
- [ ] Semantic search: "electronics with HS code 8473"
- [ ] Semantic search: "temperature controlled cargo"
- [ ] Filter by document type
- [ ] Filter by collection

### Integration Tests

- [ ] Multiple documents for same shipment
- [ ] Cross-reference invoice and BOL data
- [ ] Verify event emission (INVOICE_CREATED, etc.)
- [ ] Test downstream agent triggers

---

## 📝 Document Characteristics

| Document | Format | Size | Line Items | Special Features |
|----------|--------|------|------------|-----------------|
| Electronics Invoice | TXT | 7.2 KB | 6 | Tables, HS codes, container info |
| Pharma Invoice | TXT | 10 KB | 5 | Regulatory data, batch numbers, temp control |
| Furniture BOL | TXT | 9.5 KB | 5 | Multi-container, fumigation cert, negotiable |
| Fresh Produce AWB | TXT | 11.5 KB | 6 | Perishable, FDA notice, temp monitoring |
| Auto Parts Packing | CSV | 5.5 KB | 50 | High volume, USMCA, carton detail |
| Textile COO | TXT | 11.3 KB | 4 | GSP, origin criteria, certifications |
| Entry Summary | XLSX | 8 KB | 4 | Spreadsheet, formulas, duty calculations |

---

## 🚀 Quick Start Testing

### Upload All Documents

```bash
# From ingestion_service directory
cd test-documents

# Upload all at once
gates-ingest ingest ./invoices --collection "test-batch-1"
gates-ingest ingest ./transport --collection "test-batch-1"
gates-ingest ingest ./certificates --collection "test-batch-1"
gates-ingest ingest ./spreadsheets --collection "test-batch-1"

# Or via Web UI
# Just drag and drop the entire test-documents folder!
```

### Monitor Processing

```bash
# Watch job progress
watch -n 5 'gates-ingest status'

# View documents
gates-ingest documents list --collection test-batch-1

# Check normalized data
gates-ingest documents show <document-id>
```

### Test Semantic Search

```bash
# Find pharmaceutical products
gates-ingest search "pharmaceutical API from India" --semantic

# Find furniture shipments
gates-ingest search "wooden furniture Vietnam" --semantic

# Find automotive parts
gates-ingest search "brake disc suspension parts Mexico" --semantic

# Find textiles with GSP
gates-ingest search "cotton garments Bangladesh GSP" --semantic
```

---

## 🎨 Document Generation Details

All documents are **hand-crafted realistic examples** based on:
- Actual customs documentation formats
- Real HS codes for product categories
- Authentic port codes and country codes
- Industry-standard terminology
- Regulatory compliance requirements

**Countries Represented**:
- 🇨🇳 China (Electronics)
- 🇮🇳 India (Pharmaceuticals)
- 🇻🇳 Vietnam (Furniture)
- 🇹🇭 Thailand (Fresh Produce)
- 🇲🇽 Mexico (Automotive)
- 🇧🇩 Bangladesh (Textiles)
- 🇺🇸 USA (All as importer)

**Industries Covered**:
- Electronics & Technology
- Pharmaceuticals & Healthcare
- Furniture & Home Goods
- Food & Agriculture (Perishable)
- Automotive Parts
- Textiles & Apparel

---

## 💡 Tips for Testing

1. **Start Simple**: Begin with text invoices, then move to CSV and Excel
2. **Test Variations**: Try uploading same document multiple times
3. **Collections**: Use collections to group related documents
4. **Semantic Search**: Test with natural language queries
5. **Cross-Reference**: Upload matching invoice and BOL, verify linkages
6. **Error Cases**: Try corrupted files to test error handling
7. **Volume**: Upload all 7 documents simultaneously to test concurrency

---

## 🐛 Known Test Data Quirks

- **AWB #4**: Crosses International Date Line (arrives "before" departure in local time)
- **BOL #3**: Negotiable BOL (TO ORDER OF bank) - special handling
- **Pharma Invoice #2**: CIF pricing includes freight and insurance
- **Packing List #5**: CSV format with metadata at top and bottom
- **Entry Summary #7**: References COO #6 (same shipment)

---

## 📧 Need More Test Data?

Create your own variations:
- Change countries and ports
- Modify product descriptions
- Adjust quantities and values
- Add new line items
- Create matching document sets (invoice + BOL + COO)

---

**Happy Testing! 🎉**

Built for G.A.T.E.S. Platform - Customs & Trade Document Processing
