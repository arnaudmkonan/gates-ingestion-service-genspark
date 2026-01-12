"""
G.A.T.E.S. Ingestion CLI
Command-line interface for document ingestion
"""
import click
import httpx
import asyncio
from pathlib import Path
from typing import Optional
import json
import tomli
import os


class Config:
    """CLI configuration"""
    def __init__(self):
        self.config_path = Path.home() / ".gates_ingest" / "config.toml"
        self.config = self.load_config()
    
    def load_config(self) -> dict:
        """Load configuration from file"""
        if self.config_path.exists():
            with open(self.config_path, "rb") as f:
                return tomli.load(f)
        return {
            "api_url": os.getenv("GATES_API_URL", "http://localhost:8001"),
            "api_token": os.getenv("GATES_API_TOKEN", ""),
            "default_tenant": os.getenv("GATES_TENANT_ID", "default")
        }
    
    @property
    def api_url(self) -> str:
        return self.config.get("api_url", "http://localhost:8001")
    
    @property
    def tenant_id(self) -> str:
        return self.config.get("default_tenant", "default")


config = Config()


@click.group()
def cli():
    """G.A.T.E.S. Ingestion CLI - Ingest customs and trade documents"""
    pass


@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--collection", help="Collection name (e.g., client, case)")
@click.option("--doc-type", help="Document type (invoice, packing_list, etc.)")
@click.option("--tenant", default=config.tenant_id, help="Tenant ID")
def ingest(path: str, collection: Optional[str], doc_type: Optional[str], tenant: str):
    """
    Ingest document(s) from PATH
    
    If PATH is a file: upload that file
    If PATH is a directory: recursively upload all files
    """
    path_obj = Path(path)
    
    if path_obj.is_file():
        asyncio.run(_upload_file(path_obj, tenant, collection, doc_type))
    elif path_obj.is_dir():
        asyncio.run(_upload_directory(path_obj, tenant, collection, doc_type))


async def _upload_file(
    file_path: Path,
    tenant: str,
    collection: Optional[str],
    doc_type: Optional[str]
):
    """Upload a single file"""
    click.echo(f"📤 Uploading: {file_path.name}")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        with open(file_path, "rb") as f:
            files = {"file": (file_path.name, f, "application/octet-stream")}
            data = {"tenant_id": tenant}
            
            if collection:
                data["collection"] = collection
            if doc_type:
                data["declared_doc_type"] = doc_type
            
            response = await client.post(
                f"{config.api_url}/api/v1/documents/upload",
                files=files,
                data=data
            )
            
            if response.status_code == 200:
                result = response.json()
                click.echo(f"✅ Uploaded: {result['id']}")
                click.echo(f"   Status: {result['status']}")
                click.echo(f"   Type: {result.get('inferred_doc_type', 'pending')}")
            else:
                click.echo(f"❌ Error: {response.text}", err=True)


async def _upload_directory(
    dir_path: Path,
    tenant: str,
    collection: Optional[str],
    doc_type: Optional[str]
):
    """Upload all files in directory"""
    files = list(dir_path.rglob("*"))
    files = [f for f in files if f.is_file()]
    
    click.echo(f"📂 Found {len(files)} files in {dir_path}")
    
    for file_path in files:
        await _upload_file(file_path, tenant, collection, doc_type)


@cli.command()
@click.argument("job_id", required=False)
@click.option("--tenant", default=config.tenant_id, help="Tenant ID")
@click.option("--limit", default=10, help="Number of jobs to show")
def status(job_id: Optional[str], tenant: str, limit: int):
    """
    Show status of ingestion job(s)
    
    If JOB_ID is provided: show specific job
    Otherwise: show last N jobs
    """
    asyncio.run(_show_status(job_id, tenant, limit))


async def _show_status(job_id: Optional[str], tenant: str, limit: int):
    """Show job status"""
    async with httpx.AsyncClient() as client:
        if job_id:
            # Show specific job
            response = await client.get(f"{config.api_url}/api/v1/jobs/{job_id}")
            if response.status_code == 200:
                job = response.json()
                _print_job(job)
            else:
                click.echo(f"❌ Error: {response.text}", err=True)
        else:
            # Show last N jobs
            response = await client.get(
                f"{config.api_url}/api/v1/jobs",
                params={"tenant_id": tenant, "page_size": limit}
            )
            if response.status_code == 200:
                result = response.json()
                click.echo(f"📋 Last {len(result['jobs'])} jobs:\n")
                for job in result["jobs"]:
                    _print_job(job)
                    click.echo()
            else:
                click.echo(f"❌ Error: {response.text}", err=True)


def _print_job(job: dict):
    """Print job details"""
    status_emoji = {
        "queued": "⏳",
        "running": "🔄",
        "completed": "✅",
        "failed": "❌"
    }
    
    emoji = status_emoji.get(job["status"], "❓")
    click.echo(f"{emoji} Job {job['id']}")
    click.echo(f"   Stage: {job['stage']}")
    click.echo(f"   Status: {job['status']}")
    click.echo(f"   Document: {job['document_id']}")
    if job.get("error_message"):
        click.echo(f"   Error: {job['error_message']}")


@cli.group()
def documents():
    """Document management commands"""
    pass


@documents.command("list")
@click.option("--tenant", default=config.tenant_id, help="Tenant ID")
@click.option("--status", help="Filter by status")
@click.option("--collection", help="Filter by collection")
@click.option("--limit", default=20, help="Number of documents to show")
def list_documents(tenant: str, status: Optional[str], collection: Optional[str], limit: int):
    """List documents"""
    asyncio.run(_list_documents(tenant, status, collection, limit))


async def _list_documents(tenant: str, status: Optional[str], collection: Optional[str], limit: int):
    """List documents"""
    async with httpx.AsyncClient() as client:
        params = {"tenant_id": tenant, "page_size": limit}
        if status:
            params["status"] = status
        if collection:
            params["collection"] = collection
        
        response = await client.get(
            f"{config.api_url}/api/v1/documents",
            params=params
        )
        
        if response.status_code == 200:
            result = response.json()
            click.echo(f"📄 Documents ({result['total']} total):\n")
            
            for doc in result["documents"]:
                status_emoji = {
                    "uploaded": "📤",
                    "processing": "🔄",
                    "completed": "✅",
                    "error": "❌"
                }
                emoji = status_emoji.get(doc["status"], "❓")
                
                click.echo(f"{emoji} {doc['original_filename']}")
                click.echo(f"   ID: {doc['id']}")
                click.echo(f"   Type: {doc.get('inferred_doc_type', 'unknown')}")
                click.echo(f"   Status: {doc['status']}")
                if doc.get("collection"):
                    click.echo(f"   Collection: {doc['collection']}")
                click.echo()
        else:
            click.echo(f"❌ Error: {response.text}", err=True)


@documents.command("show")
@click.argument("document_id")
def show_document(document_id: str):
    """Show document details"""
    asyncio.run(_show_document(document_id))


async def _show_document(document_id: str):
    """Show document details"""
    async with httpx.AsyncClient() as client:
        # Get document
        response = await client.get(f"{config.api_url}/api/v1/documents/{document_id}")
        
        if response.status_code == 200:
            doc = response.json()
            
            click.echo(f"📄 Document: {doc['original_filename']}\n")
            click.echo(f"   ID: {doc['id']}")
            click.echo(f"   Status: {doc['status']}")
            click.echo(f"   Type: {doc.get('inferred_doc_type', 'unknown')}")
            click.echo(f"   Size: {doc.get('file_size_bytes', 0)} bytes")
            if doc.get("collection"):
                click.echo(f"   Collection: {doc['collection']}")
            
            # Get normalized data
            response = await client.get(f"{config.api_url}/api/v1/documents/{document_id}/normalized")
            if response.status_code == 200:
                normalized = response.json()
                
                if normalized.get("invoices"):
                    click.echo(f"\n📋 Invoices: {len(normalized['invoices'])}")
                    for inv in normalized["invoices"]:
                        click.echo(f"   - {inv.get('invoice_number', 'N/A')}: {inv.get('currency', '')} {inv.get('total_amount', 0)}")
                
                if normalized.get("transport_documents"):
                    click.echo(f"\n🚢 Transport Documents: {len(normalized['transport_documents'])}")
        else:
            click.echo(f"❌ Error: {response.text}", err=True)


@cli.command()
@click.argument("query")
@click.option("--tenant", default=config.tenant_id, help="Tenant ID")
@click.option("--limit", default=10, help="Number of results")
@click.option("--semantic", is_flag=True, help="Use semantic search")
def search(query: str, tenant: str, limit: int, semantic: bool):
    """Search documents"""
    asyncio.run(_search(query, tenant, limit, semantic))


async def _search(query: str, tenant: str, limit: int, semantic: bool):
    """Search documents"""
    async with httpx.AsyncClient() as client:
        if semantic:
            # Semantic search
            response = await client.post(
                f"{config.api_url}/api/v1/search/semantic",
                json={
                    "query": query,
                    "tenant_id": tenant,
                    "limit": limit
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                click.echo(f"🔍 Search results for '{query}':\n")
                
                for i, res in enumerate(result["results"], 1):
                    click.echo(f"{i}. {res['document_filename']}")
                    click.echo(f"   Score: {res['similarity_score']:.3f}")
                    click.echo(f"   Snippet: {res['chunk_text'][:150]}...")
                    click.echo()
            else:
                click.echo(f"❌ Error: {response.text}", err=True)
        else:
            click.echo("ℹ️  Basic search not implemented. Use --semantic for semantic search.")


if __name__ == "__main__":
    cli()
