#!/usr/bin/env python
"""
Run Alembic migrations
"""
import asyncio
import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from alembic.config import Config
from alembic import command
from app.config import settings


def run_migrations():
    """Run Alembic migrations"""
    # Ensure we're in the backend directory (where alembic.ini is located)
    alembic_ini_path = backend_dir / "alembic.ini"
    
    if not alembic_ini_path.exists():
        print(f"❌ alembic.ini not found at {alembic_ini_path}")
        sys.exit(1)
    
    alembic_cfg = Config(str(alembic_ini_path))
    # Alembic env.py will use settings.DATABASE_URL directly for async operations
    # This is just for offline mode compatibility
    alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace("+asyncpg", ""))
    
    print("🔄 Running database migrations...")
    print(f"   Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'configured'}")
    try:
        command.upgrade(alembic_cfg, "head")
        print("✅ Migrations completed successfully")
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_type = type(e).__name__
        
        # Always print the full error first
        print(f"\n❌ Migration error ({error_type}): {error_msg}")
        print("\nFull traceback:")
        traceback.print_exc()
        print()
        
        # Don't auto-stamp on errors - let the user see what went wrong
        print(f"\n❌ Migration failed")
        print("   Please check the error above and fix the migration")
        print("   Do NOT stamp the database - the migration did not complete")
        sys.exit(1)


if __name__ == "__main__":
    run_migrations()
