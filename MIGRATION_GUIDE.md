# Production-Ready Database Migration Setup

## ✅ What Was Implemented

This project now follows **production best practices** for database schema management:

### 1. **Alembic Migrations**
- ✅ Version-controlled database schema changes
- ✅ Initial migration includes all tables and pgvector extension
- ✅ Support for upgrade/downgrade operations
- ✅ Async SQLAlchemy support

### 2. **Dedicated Migration Service**
- ✅ `db-init` service runs migrations before other services start
- ✅ Backend and Worker depend on `db-init` completing successfully
- ✅ Prevents race conditions and ensures schema consistency

### 3. **Separation of Concerns**
- ✅ Backend no longer initializes database on startup
- ✅ Worker waits for tables (safety net) but doesn't create them
- ✅ Single source of truth for schema: migrations

## Architecture

```
┌─────────────┐
│     DB      │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   db-init   │ ← Runs migrations first
└──────┬──────┘
       │
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐
│ Backend  │   │ Worker   │   │ Frontend │
└──────────┘   └──────────┘   └──────────┘
```

## Key Files

- `backend/alembic.ini` - Alembic configuration
- `backend/alembic/env.py` - Migration environment (async support)
- `backend/alembic/versions/001_initial_schema.py` - Initial migration
- `backend/scripts/run_migrations.py` - Migration runner script
- `infra/docker-compose.yml` - Includes `db-init` service

## Usage

### Start Services (Automatic Migrations)
```bash
docker-compose -f infra/docker-compose.yml up
```

The `db-init` service will:
1. Wait for database to be healthy
2. Run all pending migrations
3. Exit successfully
4. Backend and Worker start after migrations complete

### Manual Migration Commands

```bash
# Create new migration
cd backend
alembic revision --autogenerate -m "add new table"

# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1

# Show current revision
alembic current

# Show migration history
alembic history
```

## Benefits

1. **No Race Conditions** - Migrations run before services start
2. **Version Control** - All schema changes tracked in git
3. **Rollback Support** - Can downgrade if needed
4. **Team Collaboration** - Multiple developers can work on schema changes
5. **Production Ready** - Follows industry best practices
6. **Idempotent** - Safe to run multiple times

## Migration Workflow

1. **Make model changes** in `app/models/postgres.py`
2. **Generate migration**: `alembic revision --autogenerate -m "description"`
3. **Review migration file** in `alembic/versions/`
4. **Test locally**: `alembic upgrade head`
5. **Commit to git**: Migration files are version controlled
6. **Deploy**: `db-init` service runs migrations automatically

## Troubleshooting

### Migrations fail on startup
- Check database connection string in `.env`
- Ensure pgvector extension is available
- Review migration logs: `docker-compose logs db-init`

### Need to reset database
```bash
# WARNING: This deletes all data!
docker-compose down -v
docker-compose up
```

### Manual migration run
```bash
docker-compose exec backend python scripts/run_migrations.py
```

## Next Steps

For production deployment:
1. Set up CI/CD to run migrations before deployment
2. Add migration testing to your test suite
3. Consider using migration locks for multi-instance deployments
4. Set up database backups before running migrations
