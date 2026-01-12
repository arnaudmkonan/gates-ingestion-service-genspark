"""
Orchestration Agent - Routes documents to specialized ingestion agents
Uses OpenAI to classify document types and select appropriate agents
"""
from openai import AsyncOpenAI
from typing import Optional
import json

from app.config import settings
from app.agents.base import IngestionContext


class OrchestrationAgent:
    """
    Main orchestrator for document ingestion pipeline
    Determines document type and routes to appropriate specialized agent
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def classify_doc_type(
        self,
        snippet: str,
        filename: str,
        extension: str | None,
        declared_type: str | None
    ) -> tuple[str, float]:
        """
        Classify document type using LLM
        Returns (doc_type, confidence_score)
        """
        # If already declared and confidence is high, use it
        if declared_type:
            return declared_type, 0.9
        
        # Build classification prompt
        prompt = f"""You are a customs and trade document classifier.

Analyze the following document and classify it into ONE of these categories:
- commercial_invoice
- packing_list
- bill_of_lading
- air_waybill
- certificate_of_origin
- import_entry
- purchase_order
- proforma_invoice
- inspection_certificate
- generic

Filename: {filename}
Extension: {extension or 'unknown'}

Document snippet:
{snippet[:1500]}

Respond with a JSON object:
{{
  "doc_type": "<category>",
  "confidence": <0.0 to 1.0>,
  "reasoning": "<brief explanation>"
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a document classification expert specializing in customs and trade documents."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            doc_type = result.get("doc_type", "generic")
            confidence = result.get("confidence", 0.5)
            
            return doc_type, confidence
            
        except Exception as e:
            print(f"Error classifying document: {e}")
            return "generic", 0.0
    
    async def route_document(
        self,
        context: IngestionContext,
        text_snippet: str
    ) -> str:
        """
        Route document to appropriate ingestion agent
        Returns agent name to use
        """
        extension = context.extension or ""
        
        # Route by extension first (deterministic)
        routing_map = {
            # Text/Markup
            "txt": "text_agent",
            "md": "text_agent",
            "html": "text_agent",
            "json": "text_agent",
            "yaml": "text_agent",
            "yml": "text_agent",
            "xml": "text_agent",
            
            # Office documents
            "doc": "office_agent",
            "docx": "office_agent",
            "ppt": "office_agent",
            "pptx": "office_agent",
            
            # Tabular
            "csv": "tabular_agent",
            "tsv": "tabular_agent",
            "xls": "tabular_agent",
            "xlsx": "tabular_agent",
            
            # PDF
            "pdf": "pdf_agent",
        }
        
        agent_name = routing_map.get(extension.lower().lstrip("."), "text_agent")
        
        return agent_name
    
    async def infer_doc_type_from_snippet(
        self,
        snippet: str,
        filename: str,
        extension: str | None
    ) -> str:
        """
        Quick inference of document type from small snippet
        """
        doc_type, confidence = await self.classify_doc_type(
            snippet,
            filename,
            extension,
            None
        )
        
        if confidence > 0.7:
            return doc_type
        
        return "generic"


# Singleton instance
orchestrator = OrchestrationAgent()
