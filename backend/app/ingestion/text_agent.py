"""
Text and Markup Ingestion Agent
Handles: txt, md, html, json, yaml, xml
"""
from typing import Any
from app.agents.base import IngestionContext, ExtractionResult


class TextMarkupAgent:
    """
    Specialized agent for text and markup documents
    """
    
    name = "text_agent"
    supported_extensions = {"txt", "md", "html", "json", "yaml", "yml", "xml", "log"}
    
    async def can_handle(self, context: IngestionContext) -> bool:
        """Check if this agent can handle the document"""
        ext = context.extension.lower().lstrip(".") if context.extension else ""
        return ext in self.supported_extensions
    
    async def extract(self, context: IngestionContext) -> ExtractionResult:
        """Extract content from text/markup file"""
        from app.core.storage import storage
        
        # Download file
        file_data = await storage.download(context.file_path)
        
        # Decode text
        try:
            text = file_data.decode("utf-8")
        except UnicodeDecodeError:
            # Try other encodings
            for encoding in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    text = file_data.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                # Fallback to ignore errors
                text = file_data.decode("utf-8", errors="ignore")
        
        # Create single chunk (or split if very large)
        max_chunk_size = 10000  # characters
        chunks = []
        
        if len(text) <= max_chunk_size:
            chunks.append({
                "sequence_index": 0,
                "page_number": None,
                "chunk_type": "text",
                "content": text,
                "metadata": {
                    "extension": context.extension,
                    "size_bytes": len(file_data)
                }
            })
        else:
            # Split into chunks
            for i in range(0, len(text), max_chunk_size):
                chunk_text = text[i:i + max_chunk_size]
                chunks.append({
                    "sequence_index": len(chunks),
                    "page_number": None,
                    "chunk_type": "text",
                    "content": chunk_text,
                    "metadata": {
                        "extension": context.extension,
                        "chunk_start": i,
                        "chunk_end": i + len(chunk_text)
                    }
                })
        
        # Infer doc type
        from app.agents.orchestrator import orchestrator
        snippet = text[:1500]
        inferred_doc_type = await orchestrator.infer_doc_type_from_snippet(
            snippet,
            context.filename,
            context.extension
        )
        
        return ExtractionResult(
            chunks=chunks,
            inferred_doc_type=inferred_doc_type or context.declared_doc_type or "generic",
            metadata={
                "total_chars": len(text),
                "extractor": "text_agent"
            }
        )


# Singleton instance
text_agent = TextMarkupAgent()
