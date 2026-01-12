"""
PDF Ingestion Agent - Extracts content from PDF documents
"""
from typing import Any
import io

from app.agents.base import IngestionContext, ExtractionResult


class PdfIngestionAgent:
    """
    Specialized agent for PDF document extraction
    Uses pdfplumber for text and table extraction
    """
    
    name = "pdf_agent"
    supported_extensions = {"pdf"}
    
    async def can_handle(self, context: IngestionContext) -> bool:
        """Check if this agent can handle the document"""
        return context.extension and context.extension.lower().lstrip(".") == "pdf"
    
    async def extract(self, context: IngestionContext) -> ExtractionResult:
        """Extract content from PDF"""
        try:
            import pdfplumber
        except ImportError:
            raise ImportError("pdfplumber package required for PDF extraction")
        
        from app.core.storage import storage
        
        # Download file from storage
        file_data = await storage.download(context.file_path)
        
        chunks = []
        
        with pdfplumber.open(io.BytesIO(file_data)) as pdf:
            # Extract text and tables from each page
            for page_num, page in enumerate(pdf.pages, start=1):
                # Extract text
                text = page.extract_text()
                if text and text.strip():
                    chunks.append({
                        "sequence_index": len(chunks),
                        "page_number": page_num,
                        "chunk_type": "text",
                        "content": text.strip(),
                        "metadata": {
                            "page": page_num,
                            "width": page.width,
                            "height": page.height
                        }
                    })
                
                # Extract tables
                tables = page.extract_tables()
                for table_idx, table in enumerate(tables):
                    if table:
                        # Convert table to text representation
                        table_text = self._table_to_text(table)
                        chunks.append({
                            "sequence_index": len(chunks),
                            "page_number": page_num,
                            "chunk_type": "table",
                            "content": table_text,
                            "metadata": {
                                "page": page_num,
                                "table_index": table_idx,
                                "rows": len(table),
                                "cols": len(table[0]) if table else 0
                            }
                        })
        
        # Infer doc type from first page text
        inferred_doc_type = None
        if chunks and chunks[0]["chunk_type"] == "text":
            from app.agents.orchestrator import orchestrator
            snippet = chunks[0]["content"][:1500]
            inferred_doc_type = await orchestrator.infer_doc_type_from_snippet(
                snippet,
                context.filename,
                "pdf"
            )
        
        return ExtractionResult(
            chunks=chunks,
            inferred_doc_type=inferred_doc_type or context.declared_doc_type or "generic",
            metadata={
                "total_pages": len(chunks),
                "extractor": "pdfplumber"
            }
        )
    
    def _table_to_text(self, table: list[list[str]]) -> str:
        """Convert table to text format"""
        lines = []
        for row in table:
            # Clean and join cells
            cleaned_row = [str(cell).strip() if cell else "" for cell in row]
            lines.append(" | ".join(cleaned_row))
        return "\n".join(lines)


# Singleton instance
pdf_agent = PdfIngestionAgent()
