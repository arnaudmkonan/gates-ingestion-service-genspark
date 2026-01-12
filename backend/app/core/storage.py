"""
Storage abstraction layer for file uploads
Supports: Local filesystem, Supabase Storage, S3
"""
from abc import ABC, abstractmethod
from pathlib import Path
import aiofiles
from typing import BinaryIO
import uuid

from app.config import settings


class StorageBackend(ABC):
    """Abstract storage backend"""
    
    @abstractmethod
    async def upload(self, file_data: bytes, filename: str, tenant_id: str) -> str:
        """Upload file and return storage path"""
        pass
    
    @abstractmethod
    async def download(self, storage_path: str) -> bytes:
        """Download file from storage"""
        pass
    
    @abstractmethod
    async def delete(self, storage_path: str) -> bool:
        """Delete file from storage"""
        pass
    
    @abstractmethod
    async def get_url(self, storage_path: str) -> str:
        """Get public/signed URL for file"""
        pass


class LocalStorageBackend(StorageBackend):
    """Local filesystem storage"""
    
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    async def upload(self, file_data: bytes, filename: str, tenant_id: str) -> str:
        """Upload file to local storage"""
        # Create tenant directory
        tenant_dir = self.base_path / tenant_id
        tenant_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        unique_id = uuid.uuid4().hex[:8]
        safe_filename = f"{unique_id}_{filename}"
        file_path = tenant_dir / safe_filename
        
        # Write file
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_data)
        
        # Return relative path
        return f"{tenant_id}/{safe_filename}"
    
    async def download(self, storage_path: str) -> bytes:
        """Download file from local storage"""
        file_path = self.base_path / storage_path
        async with aiofiles.open(file_path, "rb") as f:
            return await f.read()
    
    async def delete(self, storage_path: str) -> bool:
        """Delete file from local storage"""
        try:
            file_path = self.base_path / storage_path
            file_path.unlink()
            return True
        except Exception:
            return False
    
    async def get_url(self, storage_path: str) -> str:
        """Get file URL (for local, return path)"""
        return str(self.base_path / storage_path)


class SupabaseStorageBackend(StorageBackend):
    """Supabase Storage backend"""
    
    def __init__(self):
        try:
            from supabase import create_client, Client
            self.client: Client = create_client(
                settings.SUPABASE_PROJECT_URL,
                settings.SUPABASE_ANON_KEY
            )
            self.bucket = settings.SUPABASE_STORAGE_BUCKET
        except ImportError:
            raise ImportError("supabase package required for Supabase storage backend")
    
    async def upload(self, file_data: bytes, filename: str, tenant_id: str) -> str:
        """Upload file to Supabase Storage"""
        # Generate path
        unique_id = uuid.uuid4().hex[:8]
        storage_path = f"{tenant_id}/{unique_id}_{filename}"
        
        # Upload
        self.client.storage.from_(self.bucket).upload(
            storage_path,
            file_data,
        )
        
        return storage_path
    
    async def download(self, storage_path: str) -> bytes:
        """Download file from Supabase Storage"""
        res = self.client.storage.from_(self.bucket).download(storage_path)
        return res
    
    async def delete(self, storage_path: str) -> bool:
        """Delete file from Supabase Storage"""
        try:
            self.client.storage.from_(self.bucket).remove([storage_path])
            return True
        except Exception:
            return False
    
    async def get_url(self, storage_path: str) -> str:
        """Get signed URL from Supabase Storage"""
        res = self.client.storage.from_(self.bucket).create_signed_url(
            storage_path,
            expires_in=3600  # 1 hour
        )
        return res.get("signedURL", "")


# Factory function
def get_storage_backend() -> StorageBackend:
    """Get configured storage backend"""
    if settings.STORAGE_BACKEND == "supabase":
        return SupabaseStorageBackend()
    elif settings.STORAGE_BACKEND == "local":
        return LocalStorageBackend(settings.LOCAL_STORAGE_PATH)
    else:
        # Default to local
        return LocalStorageBackend(settings.LOCAL_STORAGE_PATH)


# Singleton instance
storage = get_storage_backend()
