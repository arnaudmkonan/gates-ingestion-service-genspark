"""
Tabular Data Ingestion Agent
Handles: CSV, TSV, Excel files
"""
from typing import Any
import csv
import io

from app.agents.base import IngestionContext, ExtractionResult


class TabularAgent:
    """
    Specialized agent for tabular data (CSV, Excel)
    """
    
    name = "tabular_agent"
    supported_extensions = {"csv", "tsv", "xls", "xlsx"}
    
    async def can_handle(self, context: IngestionContext) -> bool:
        """Check if this agent can handle the document"""
        ext = context.extension.lower().lstrip(".") if context.extension else ""
        return ext in self.supported_extensions
    
    async def extract(self, context: IngestionContext) -> ExtractionResult:
        """Extract content from tabular file"""
        from app.core.storage import storage
        
        ext = context.extension.lower().lstrip(".") if context.extension else ""
        
        # Download file
        file_data = await storage.download(context.file_path)
        
        chunks = []
        
        if ext in ["csv", "tsv"]:
            chunks = await self._extract_csv(file_data, ext)
        elif ext in ["xls", "xlsx"]:
            chunks = await self._extract_excel(file_data)
        
        # Infer doc type
        from app.agents.orchestrator import orchestrator
        snippet = chunks[0]["content"] if chunks else ""
        inferred_doc_type = await orchestrator.infer_doc_type_from_snippet(
            snippet[:1500],
            context.filename,
            context.extension
        )
        
        return ExtractionResult(
            chunks=chunks,
            inferred_doc_type=inferred_doc_type or context.declared_doc_type or "generic",
            metadata={
                "total_rows": len(chunks),
                "extractor": "tabular_agent"
            }
        )
    
    async def _extract_csv(self, file_data: bytes, ext: str) -> list[dict[str, Any]]:
        """Extract from CSV/TSV"""
        text = file_data.decode("utf-8", errors="ignore")
        delimiter = "\t" if ext == "tsv" else ","
        
        reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
        
        chunks = []
        headers = reader.fieldnames or []
        
        # Add header as first chunk
        if headers:
            chunks.append({
                "sequence_index": 0,
                "page_number": None,
                "chunk_type": "table_header",
                "content": " | ".join(headers),
                "metadata": {
                    "headers": headers,
                    "row_type": "header"
                }
            })
        
        # Add rows
        for row_idx, row in enumerate(reader, start=1):
            row_text = " | ".join([str(v) for v in row.values()])
            chunks.append({
                "sequence_index": len(chunks),
                "page_number": None,
                "chunk_type": "table_row",
                "content": row_text,
                "metadata": {
                    "row_number": row_idx,
                    "row_data": row
                }
            })
        
        return chunks
    
    async def _extract_excel(self, file_data: bytes) -> list[dict[str, Any]]:
        """Extract from Excel"""
        try:
            import openpyxl
        except ImportError:
            raise ImportError("openpyxl package required for Excel extraction")
        
        wb = openpyxl.load_workbook(io.BytesIO(file_data), data_only=True)
        
        chunks = []
        
        for sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            
            # Add sheet header chunk
            chunks.append({
                "sequence_index": len(chunks),
                "page_number": None,
                "chunk_type": "sheet",
                "content": f"Sheet: {sheet_name}",
                "metadata": {
                    "sheet_name": sheet_name,
                    "max_row": sheet.max_row,
                    "max_col": sheet.max_column
                }
            })
            
            # Extract rows
            for row_idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
                row_text = " | ".join([str(cell) if cell is not None else "" for cell in row])
                if row_text.strip():
                    chunks.append({
                        "sequence_index": len(chunks),
                        "page_number": None,
                        "chunk_type": "table_row",
                        "content": row_text,
                        "metadata": {
                            "sheet": sheet_name,
                            "row_number": row_idx
                        }
                    })
        
        return chunks


# Singleton instance
tabular_agent = TabularAgent()
