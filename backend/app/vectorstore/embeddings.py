"""
Embeddings generation and vector store operations
"""
from openai import AsyncOpenAI
from typing import Any
from uuid import UUID
import tiktoken

from app.config import settings


class EmbeddingsAgent:
    """
    Generate embeddings and manage vector store operations
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.encoding = tiktoken.encoding_for_model("gpt-4")
    
    async def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding vector for text"""
        try:
            response = await self.client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            # Return zero vector as fallback
            return [0.0] * settings.VECTOR_DIMENSIONS
    
    def chunk_text(self, text: str) -> list[str]:
        """
        Chunk text into passages suitable for embedding
        Uses token-based chunking with overlap
        """
        tokens = self.encoding.encode(text)
        chunks = []
        
        chunk_size = settings.CHUNK_SIZE_TOKENS
        overlap = settings.CHUNK_OVERLAP_TOKENS
        
        for i in range(0, len(tokens), chunk_size - overlap):
            chunk_tokens = tokens[i:i + chunk_size]
            chunk_text = self.encoding.decode(chunk_tokens)
            if chunk_text.strip():
                chunks.append(chunk_text)
        
        return chunks
    
    async def process_document_chunks(
        self,
        tenant_id: UUID,
        document_id: UUID,
        doc_type: str,
        raw_chunks: list[dict[str, Any]],
        entity_refs: dict[str, Any] = None
    ) -> list[dict[str, Any]]:
        """
        Process raw chunks into vectorized chunks
        Returns list of chunk data ready for insertion
        """
        vectorized_chunks = []
        
        for raw_chunk in raw_chunks:
            content = raw_chunk.get("content", "")
            if not content.strip():
                continue
            
            # Split into sub-chunks if needed
            text_chunks = self.chunk_text(content)
            
            for chunk_idx, chunk_text in enumerate(text_chunks):
                # Generate embedding
                embedding = await self.generate_embedding(chunk_text)
                
                # Build metadata
                metadata = {
                    "doc_type": doc_type,
                    "page_number": raw_chunk.get("page_number"),
                    "chunk_type": raw_chunk.get("chunk_type"),
                    "sequence_index": raw_chunk.get("sequence_index"),
                    "sub_chunk_index": chunk_idx,
                }
                
                # Add entity references if available
                if entity_refs:
                    metadata.update(entity_refs)
                
                vectorized_chunks.append({
                    "tenant_id": tenant_id,
                    "document_id": document_id,
                    "chunk_text": chunk_text,
                    "embedding": embedding,
                    "metadata": metadata
                })
        
        return vectorized_chunks
    
    async def search_similar(
        self,
        query: str,
        tenant_id: UUID,
        limit: int = 10,
        filters: dict[str, Any] = None
    ) -> list[dict[str, Any]]:
        """
        Search for similar chunks using vector similarity
        This is a placeholder - actual implementation in API layer
        """
        query_embedding = await self.generate_embedding(query)
        
        # Return embedding for use in database query
        return {
            "query_embedding": query_embedding,
            "filters": filters or {}
        }


# Singleton instance
embeddings_agent = EmbeddingsAgent()
