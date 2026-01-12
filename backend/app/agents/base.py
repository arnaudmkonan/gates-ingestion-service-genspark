"""
Base protocol and interfaces for ingestion agents
"""
from typing import Protocol, Any
from dataclasses import dataclass
from uuid import UUID


@dataclass
class IngestionContext:
    """Context passed to ingestion agents"""
    tenant_id: UUID
    document_id: UUID
    job_id: UUID
    file_path: str
    filename: str
    mime_type: str | None
    extension: str | None
    declared_doc_type: str | None


@dataclass
class ExtractionResult:
    """Result from extraction agent"""
    chunks: list[dict[str, Any]]
    inferred_doc_type: str | None
    metadata: dict[str, Any]


class BaseIngestionAgent(Protocol):
    """Protocol for ingestion agents"""
    
    name: str
    supported_extensions: set[str]
    
    async def can_handle(self, context: IngestionContext) -> bool:
        """Check if this agent can handle the document"""
        ...
    
    async def extract(self, context: IngestionContext) -> ExtractionResult:
        """
        Extract content from document
        Returns list of raw chunks with metadata
        """
        ...


class BaseNormalizationAgent(Protocol):
    """Protocol for normalization agents"""
    
    name: str
    supported_doc_types: set[str]
    
    async def can_handle(self, doc_type: str) -> bool:
        """Check if this agent can handle the document type"""
        ...
    
    async def normalize(
        self,
        tenant_id: UUID,
        document_id: UUID,
        doc_type: str,
        raw_chunks: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """
        Normalize raw chunks into structured entities
        Returns dict with entity types and data
        """
        ...
