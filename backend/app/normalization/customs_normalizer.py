"""
Customs Normalization Agent
Converts raw document chunks into structured customs entities (Silver layer)
"""
from openai import AsyncOpenAI
import json
from typing import Any
from uuid import UUID
from datetime import datetime

from app.config import settings
from app.schemas.schemas import InvoiceExtraction, TransportExtraction


class CustomsNormalizationAgent:
    """
    Normalizes raw document chunks into structured customs entities
    Uses LLM to extract structured data following customs domain schemas
    """
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def can_handle(self, doc_type: str) -> bool:
        """Check if this agent can handle the document type"""
        supported = {
            "commercial_invoice",
            "packing_list",
            "bill_of_lading",
            "air_waybill",
            "import_entry",
            "purchase_order",
            "proforma_invoice"
        }
        return doc_type in supported
    
    async def normalize(
        self,
        tenant_id: UUID,
        document_id: UUID,
        doc_type: str,
        raw_chunks: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """
        Normalize raw chunks into structured entities
        """
        # Combine chunks into context
        combined_text = "\n\n".join([
            f"[Page {chunk.get('page_number', 'N/A')}]\n{chunk['content']}"
            for chunk in raw_chunks[:10]  # Limit to first 10 chunks
        ])
        
        # Route to specific normalization method
        if doc_type in ["commercial_invoice", "proforma_invoice"]:
            return await self._normalize_invoice(tenant_id, document_id, combined_text)
        elif doc_type in ["bill_of_lading", "air_waybill"]:
            return await self._normalize_transport_doc(tenant_id, document_id, doc_type, combined_text)
        elif doc_type == "packing_list":
            return await self._normalize_packing_list(tenant_id, document_id, combined_text)
        else:
            return {"entities": []}
    
    async def _normalize_invoice(
        self,
        tenant_id: UUID,
        document_id: UUID,
        text: str
    ) -> dict[str, Any]:
        """Normalize commercial invoice"""
        
        prompt = f"""You are a customs data extraction expert. Extract structured information from this commercial invoice.

Extract the following fields:
- invoice_number: string
- invoice_date: string (ISO 8601 format if possible)
- seller: string (company name and address)
- buyer: string (company name and address)
- ship_to: string (if different from buyer)
- terms: string (Incoterms like FOB, CIF, etc.)
- currency: string (3-letter code like USD, EUR)
- total_amount: float
- line_items: array of objects with:
  - line_number: int
  - description: string
  - quantity: float
  - uom: string (unit of measure)
  - unit_price: float
  - total_price: float
  - country_of_origin: string (if available)

Invoice text:
{text[:4000]}

Respond with a JSON object following this structure. Use null for missing fields.
"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert in customs and trade document data extraction."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            extracted = json.loads(response.choices[0].message.content)
            
            # Build normalized entities
            invoice_data = {
                "tenant_id": tenant_id,
                "document_id": document_id,
                "invoice_number": extracted.get("invoice_number"),
                "invoice_date": self._parse_date(extracted.get("invoice_date")),
                "seller": extracted.get("seller"),
                "buyer": extracted.get("buyer"),
                "ship_to": extracted.get("ship_to"),
                "terms": extracted.get("terms"),
                "currency": extracted.get("currency"),
                "total_amount": extracted.get("total_amount"),
                "metadata": {"extraction_confidence": "llm"}
            }
            
            line_items = []
            for item in extracted.get("line_items", []):
                line_items.append({
                    "tenant_id": tenant_id,
                    "line_number": item.get("line_number"),
                    "description": item.get("description"),
                    "quantity": item.get("quantity"),
                    "uom": item.get("uom"),
                    "unit_price": item.get("unit_price"),
                    "total_price": item.get("total_price"),
                    "country_of_origin": item.get("country_of_origin"),
                    "metadata": {}
                })
            
            return {
                "invoice": invoice_data,
                "line_items": line_items
            }
            
        except Exception as e:
            print(f"Error normalizing invoice: {e}")
            return {"entities": []}
    
    async def _normalize_transport_doc(
        self,
        tenant_id: UUID,
        document_id: UUID,
        doc_type: str,
        text: str
    ) -> dict[str, Any]:
        """Normalize transport document (BOL/AWB)"""
        
        prompt = f"""You are a logistics document extraction expert. Extract structured information from this {doc_type}.

Extract the following fields:
- transport_doc_type: string (bill_of_lading or air_waybill)
- number: string (BOL/AWB number)
- carrier: string (carrier company name)
- vessel_or_flight: string (vessel name or flight number)
- pol: string (port of loading)
- pod: string (port of discharge)
- place_of_delivery: string (final delivery location)
- shipper: string (shipper name and address)
- consignee: string (consignee name and address)

Document text:
{text[:4000]}

Respond with a JSON object. Use null for missing fields.
"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert in logistics and transport document extraction."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            extracted = json.loads(response.choices[0].message.content)
            
            transport_data = {
                "tenant_id": tenant_id,
                "document_id": document_id,
                "transport_doc_type": extracted.get("transport_doc_type", doc_type),
                "number": extracted.get("number"),
                "carrier": extracted.get("carrier"),
                "vessel_or_flight": extracted.get("vessel_or_flight"),
                "pol": extracted.get("pol"),
                "pod": extracted.get("pod"),
                "place_of_delivery": extracted.get("place_of_delivery"),
                "shipper": extracted.get("shipper"),
                "consignee": extracted.get("consignee"),
                "metadata": {"extraction_confidence": "llm"}
            }
            
            return {"transport_document": transport_data}
            
        except Exception as e:
            print(f"Error normalizing transport document: {e}")
            return {"entities": []}
    
    async def _normalize_packing_list(
        self,
        tenant_id: UUID,
        document_id: UUID,
        text: str
    ) -> dict[str, Any]:
        """Normalize packing list (simplified - similar structure to invoice line items)"""
        # Similar to invoice normalization but focused on cargo details
        return {"entities": [], "note": "packing_list normalization not yet fully implemented"}
    
    def _parse_date(self, date_str: str | None) -> datetime | None:
        """Parse date string to datetime"""
        if not date_str:
            return None
        
        from dateutil import parser
        try:
            return parser.parse(date_str)
        except Exception:
            return None


# Singleton instance
customs_normalizer = CustomsNormalizationAgent()
