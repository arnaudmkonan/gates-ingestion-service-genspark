# Changelog

All notable changes to the G.A.T.E.S. Ingestion Service will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-01-12

### Added - Initial Release

#### Core Features
- **Document Upload**: Support for uploading documents via Web UI, CLI, and REST API
- **Multi-Format Support**: Processing for TXT, PDF, CSV, and XLSX files
- **Document Classification**: Automatic document type detection (commercial invoices, bills of lading, packing lists, etc.)
- **Three-Stage Pipeline**: Extract → Normalize → Vectorize workflow
- **Semantic Search**: Vector-based semantic search using OpenAI embeddings
- **Normalized Data Extraction**: Structured extraction of customs entities (invoices, line items, transport documents, parties)

#### Backend (FastAPI)
- RESTful API with OpenAPI documentation
- Async PostgreSQL database with pgvector extension
- Redis-based job queue
- Background worker for processing pipeline stages
- Alembic database migrations
- Comprehensive error handling and validation

#### Frontend (Next.js)
- Modern React-based web interface
- Drag-and-drop file upload
- Document listing and filtering
- Real-time status updates
- Responsive design with Tailwind CSS

#### CLI Tool
- Command-line interface for document ingestion
- Batch upload support
- Progress tracking

#### Testing
- Comprehensive test suite (26 tests, 100% passing)
- Unit tests for API endpoints
- Integration tests for full workflows
- Worker function tests
- 60% code coverage

#### Infrastructure
- Docker Compose setup for local development
- Separate services for database, Redis, backend, worker, and frontend
- Database initialization with Alembic migrations
- Health check endpoints

#### Documentation
- README with project overview
- QUICKSTART guide
- HOW_TO_INGEST guide
- Migration guide
- Test documentation
- API documentation (OpenAPI/Swagger)

### Technical Details

#### Database Schema
- Multi-tenant architecture
- Bronze layer: Raw document chunks
- Silver layer: Normalized customs entities
- Gold layer: Vector embeddings for semantic search
- Event tracking system

#### API Endpoints
- `POST /api/v1/documents/upload` - Upload documents
- `GET /api/v1/documents` - List documents with filtering
- `GET /api/v1/documents/{id}` - Get document details
- `GET /api/v1/documents/{id}/normalized` - Get normalized data
- `GET /api/v1/documents/{id}/raw` - Get raw chunks
- `GET /api/v1/jobs` - List ingestion jobs
- `GET /api/v1/jobs/{id}` - Get job details
- `POST /api/v1/search` - Semantic search

#### Configuration
- Environment-based configuration
- Support for local storage, Supabase, or S3
- Configurable OpenAI models
- Customizable chunk sizes and overlap

### Fixed
- Database initialization issues
- Port conflicts (updated to use ports 5433, 6380, 8001, 3001)
- API serialization for JSONB metadata fields
- Vector search parameter binding
- Database migration idempotency
- Tenant name uniqueness in tests

### Changed
- Updated default ports to avoid conflicts
- Refactored database initialization to use Alembic migrations
- Improved error handling and validation
- Enhanced UI/UX with modern styling

### Security
- Environment variable management
- Input validation on all endpoints
- SQL injection prevention via SQLAlchemy ORM
- CORS configuration

### Performance
- Async/await throughout for better concurrency
- Database connection pooling
- Efficient vector similarity search with pgvector
- Optimized chunk processing

---

## [Unreleased]

### Planned Features
- Additional document type support
- Enhanced normalization rules
- Advanced search filters
- Export functionality
- Webhook support
- Rate limiting
- Authentication and authorization
