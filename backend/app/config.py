"""
Configuration module for G.A.T.E.S. Ingestion Service
"""
import os
from pydantic_settings import BaseSettings
from typing import Literal
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Application
    APP_NAME: str = "G.A.T.E.S. Ingestion Service"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:3001", "http://localhost:3000"]
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/gates_ingestion"
    GATES_INGEST_DB_BACKEND: Literal["postgres", "mongo"] = "postgres"
    
    # MongoDB (alternative)
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "gates_ingestion"
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = "gpt-5.2"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Supabase Storage
    SUPABASE_PROJECT_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_STORAGE_BUCKET: str = "gates-ingestion"
    
    # Alternative: Local/S3 storage
    STORAGE_BACKEND: Literal["supabase", "local", "s3"] = "local"
    LOCAL_STORAGE_PATH: str = "/tmp/gates_storage"
    S3_BUCKET: str = ""
    S3_REGION: str = "us-east-1"
    
    # Queue/Worker
    QUEUE_BACKEND: Literal["redis", "postgres"] = "redis"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Tenant
    TENANT_DEFAULT_ID: str = "default"
    
    # Processing
    MAX_FILE_SIZE_MB: int = 100
    CHUNK_SIZE_TOKENS: int = 512
    CHUNK_OVERLAP_TOKENS: int = 50
    
    # Vector search
    VECTOR_DIMENSIONS: int = 1536  # text-embedding-3-small
    SIMILARITY_THRESHOLD: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance"""
    return Settings()


settings = get_settings()
