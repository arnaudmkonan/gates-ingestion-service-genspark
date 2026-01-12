"""
Queue management for background job processing
Supports: Redis (RQ/ARQ) and Postgres-backed queue
"""
from abc import ABC, abstractmethod
from typing import Any, Callable, Optional
import json
import asyncio
from enum import Enum

from app.config import settings


class QueueBackend(ABC):
    """Abstract queue backend"""
    
    @abstractmethod
    async def enqueue(self, func_name: str, *args, **kwargs) -> str:
        """Enqueue a job and return job ID"""
        pass
    
    @abstractmethod
    async def get_job_status(self, job_id: str) -> dict:
        """Get job status"""
        pass


class RedisQueueBackend(QueueBackend):
    """Redis-based queue using ARQ"""
    
    def __init__(self):
        try:
            import arq
            self.redis_url = settings.REDIS_URL
        except ImportError:
            raise ImportError("arq package required for Redis queue backend")
    
    async def enqueue(self, func_name: str, *args, **kwargs) -> str:
        """Enqueue job to Redis"""
        # This is a simplified version - in production, use ARQ properly
        import aioredis
        redis = await aioredis.create_redis_pool(self.redis_url)
        
        job_id = f"job:{func_name}:{id(args)}"
        job_data = {
            "func": func_name,
            "args": args,
            "kwargs": kwargs
        }
        
        await redis.lpush("gates:queue", json.dumps(job_data))
        redis.close()
        await redis.wait_closed()
        
        return job_id
    
    async def get_job_status(self, job_id: str) -> dict:
        """Get job status from Redis"""
        return {"status": "queued", "job_id": job_id}


class PostgresQueueBackend(QueueBackend):
    """Postgres-based simple queue using the ingestion_jobs table"""
    
    async def enqueue(self, func_name: str, *args, **kwargs) -> str:
        """
        For Postgres backend, we use the ingestion_jobs table directly
        This method is more of a placeholder - actual queueing happens
        in the job creation logic
        """
        # Job is already created in the database
        # Worker will poll for QUEUED jobs
        return kwargs.get("job_id", "")
    
    async def get_job_status(self, job_id: str) -> dict:
        """Get job status from database"""
        # Query would happen in the API layer
        return {"status": "queued", "job_id": job_id}


def get_queue_backend() -> QueueBackend:
    """Get configured queue backend"""
    if settings.QUEUE_BACKEND == "redis":
        return RedisQueueBackend()
    else:
        return PostgresQueueBackend()


queue = get_queue_backend()
