# Database Migrations

This project uses [Alembic](https://alembic.sqlalchemy.org/) for database migrations, following production best practices.

## Architecture

- **db-init service**: Runs migrations automatically on startup (via docker-compose)
- **Backend & Worker**: Depend on db-init completing successfully before starting
- **Migrations**: Version-controlled schema changes in `alembic/versions/`

## Running Migrations

### Automatic (Production)
Migrations run automatically via the `db-init` service in docker-compose:
```bash
docker-compose -f infra/docker-compose.yml up
```

### Manual (Development)
```bash
# From backend directory
alembic upgrade head
```

### Create New Migration
```bash
# Auto-generate from model changes
alembic revision --autogenerate -m "description of changes"

# Or create empty migration
alembic revision -m "description of changes"
```

## Migration Files

- `alembic/versions/001_initial_schema.py` - Initial database schema
- Future migrations will be numbered sequentially

## Best Practices

1. **Never edit existing migrations** - Create new ones instead
2. **Test migrations** - Always test both upgrade and downgrade
3. **Review autogenerate** - Always review auto-generated migrations
4. **Version control** - All migrations are committed to git
5. **Production safety** - Migrations run before services start

## Troubleshooting

If migrations fail:
1. Check database connection in `.env`
2. Ensure pgvector extension is available
3. Review migration logs in docker-compose output
4. Manually run: `python scripts/run_migrations.py`
