"""
Search API endpoints - Semantic vector search
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text, bindparam
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.database import get_db
from app.schemas.schemas import SearchRequest, SearchResponse, SearchResult
from app.models.postgres import DocumentChunk, Document
from app.vectorstore.embeddings import embeddings_agent


router = APIRouter()


@router.post("/semantic", response_model=SearchResponse)
async def semantic_search(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Perform semantic search over document chunks
    """
    # Generate query embedding
    query_embedding = await embeddings_agent.generate_embedding(request.query)
    
    # Convert embedding to PostgreSQL array string format
    embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"
    
    # Build SQL query - use raw SQL with proper parameter binding
    # pgvector uses the <=> operator for cosine distance
    sql_query = """
        SELECT 
            dc.id as chunk_id,
            dc.document_id,
            dc.chunk_text,
            dc.meta_data,
            d.original_filename,
            d.inferred_doc_type,
            1 - (dc.embedding <=> %s::vector) as similarity
        FROM document_chunks dc
        JOIN documents d ON dc.document_id = d.id
        WHERE dc.tenant_id = %s::uuid
    """
    
    params = [embedding_str, request.tenant_id]
    param_count = 2
    
    # Add filters
    if request.doc_type:
        sql_query += f" AND d.inferred_doc_type = ${param_count + 1}"
        params.append(request.doc_type)
        param_count += 1
    
    if request.collection:
        sql_query += f" AND d.collection = ${param_count + 1}"
        params.append(request.collection)
        param_count += 1
    
    sql_query += f" ORDER BY similarity DESC LIMIT ${param_count + 1}"
    params.append(request.limit)
    
    # Use text() with bindparams for proper asyncpg parameter binding
    query_sql = text(sql_query).bindparams(
        *[bindparam(f"param_{i}", val) for i, val in enumerate(params)]
    )
    
    # Actually, let's use a simpler approach with direct parameter substitution
    # Replace %s with $1, $2, etc. for asyncpg
    for i in range(len(params)):
        sql_query = sql_query.replace("%s", f"${i+1}", 1)
    
    query_sql = text(sql_query)
    result = await db.execute(query_sql, tuple(params))
    rows = result.fetchall()
    
    # Build results
    results = []
    for row in rows:
        # Convert meta_data (JSONB) to dict if it exists
        metadata = dict(row.meta_data) if row.meta_data else None
        
        results.append(SearchResult(
            document_id=row.document_id,
            chunk_id=row.chunk_id,
            chunk_text=row.chunk_text,
            similarity_score=float(row.similarity),
            metadata=metadata,
            document_filename=row.original_filename,
            document_type=row.inferred_doc_type
        ))
    
    return SearchResponse(
        results=results,
        query=request.query,
        total_results=len(results)
    )
