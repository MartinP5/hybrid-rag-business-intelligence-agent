"""
Multi-database dependencies for the Hybrid RAG Business Intelligence Agent.
Handles PostgreSQL+PGVector, Neo4j+Graphiti, and Supabase connections.
"""

import asyncio
from dataclasses import dataclass
from typing import Optional, Any, Dict
import asyncpg
from supabase import create_client, Client
from .settings import load_settings, Settings

try:
    from graphiti_client import GraphitiClient
except ImportError:
    GraphitiClient = None

@dataclass
class BusinessIntelligenceDependencies:
    """Multi-database dependencies for BI agent with client isolation."""
    
    # Database connections
    db_pool: Optional[asyncpg.Pool] = None  # PostgreSQL + PGVector
    graph_client: Optional[Any] = None  # Graphiti + Neo4j
    supabase_client: Optional[Client] = None  # Supabase
    
    # Client isolation (CRITICAL)
    client_segment_id: str = ""
    
    # Runtime context
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    # Configuration
    max_retries: int = 3
    timeout: int = 30
    debug: bool = False
    
    @classmethod
    async def create(cls, client_segment_id: str, settings: Optional[Settings] = None, **kwargs):
        """Create dependencies with all database connections initialized."""
        if settings is None:
            settings = load_settings()
        
        # Validate required client_segment_id
        if not client_segment_id or not isinstance(client_segment_id, str):
            raise ValueError("client_segment_id is required and must be a non-empty string")
        
        # Create instance
        deps = cls(
            client_segment_id=client_segment_id,
            max_retries=settings.max_retries,
            timeout=settings.timeout_seconds,
            debug=settings.debug,
            **kwargs
        )
        
        # Initialize database connections
        try:
            # PostgreSQL + PGVector connection pool
            deps.db_pool = await create_db_pool(settings.database_url)
            
            # Supabase client
            deps.supabase_client = create_supabase_client(settings.supabase_url, settings.supabase_key)
            
            # Graphiti + Neo4j client (if available)
            if GraphitiClient:
                from .providers import get_llm_model
                llm_model = get_llm_model()
                deps.graph_client = await create_graphiti_client(
                    settings.neo4j_uri,
                    settings.neo4j_user,
                    settings.neo4j_password,
                    llm_model
                )
            else:
                print("Warning: Graphiti client not available. Install graphiti-client package.")
                
        except Exception as e:
            # Cleanup any partial connections
            await deps.cleanup()
            raise RuntimeError(f"Failed to initialize database connections: {e}") from e
        
        return deps
    
    @classmethod
    def from_settings(cls, settings: Settings, client_segment_id: str, **kwargs):
        """Create dependencies from settings with client isolation."""
        return cls(
            client_segment_id=client_segment_id,
            max_retries=settings.max_retries,
            timeout=settings.timeout_seconds,
            debug=settings.debug,
            **kwargs
        )
    
    async def cleanup(self):
        """Cleanup database connections properly."""
        try:
            if self.db_pool:
                await self.db_pool.close()
                self.db_pool = None
                
            if self.graph_client and hasattr(self.graph_client, 'close'):
                try:
                    await self.graph_client.close()
                except:
                    pass  # Best effort cleanup
                self.graph_client = None
                
            # Supabase client doesn't need explicit cleanup
            self.supabase_client = None
            
        except Exception as e:
            if self.debug:
                print(f"Warning during cleanup: {e}")

    def validate_client_context(self) -> bool:
        """Validate that client_segment_id is properly set."""
        return bool(self.client_segment_id and isinstance(self.client_segment_id, str))

# Database connection utilities

async def create_db_pool(database_url: str) -> asyncpg.Pool:
    """Create PostgreSQL connection pool with optimal settings for PGVector."""
    return await asyncpg.create_pool(
        database_url,
        min_size=5,
        max_size=20,
        max_queries=50000,
        max_inactive_connection_lifetime=300.0,
        command_timeout=60,
    )

def create_supabase_client(url: str, key: str) -> Client:
    """Create Supabase client for BI operations."""
    return create_client(url, key)

async def create_graphiti_client(
    neo4j_uri: str,
    neo4j_user: str,
    neo4j_password: str,
    llm_model  # Must support structured output
) -> Any:
    """Create Graphiti client with structured output LLM."""
    if not GraphitiClient:
        raise ImportError("graphiti-client package is required. Install with: pip install graphiti-client")
    
    try:
        return GraphitiClient(
            uri=neo4j_uri,
            user=neo4j_user,
            password=neo4j_password,
            llm=llm_model,  # OpenAI/Anthropic/Gemini with structured output
            embedding_model="text-embedding-3-small"
        )
    except Exception as e:
        raise RuntimeError(f"Failed to create Graphiti client: {e}") from e

# Database operation utilities with client isolation

async def match_chunks_filtered(
    pool: asyncpg.Pool,
    query_embedding: list[float],
    client_segment_id: str,
    match_threshold: float = 0.8,
    match_count: int = 10
) -> list[Dict]:
    """Vector search with mandatory client filtering."""
    async with pool.acquire() as conn:
        try:
            return await conn.fetch("""
                SELECT content, metadata, 
                       (1 - (embedding <=> $1::vector)) as similarity
                FROM chunks
                WHERE (1 - (embedding <=> $1::vector)) > $2
                  AND (metadata->>'client_segment_id') = $4
                ORDER BY similarity DESC
                LIMIT $3
            """, query_embedding, match_threshold, match_count, client_segment_id)
        except Exception as e:
            raise RuntimeError(f"Vector search failed: {e}") from e

async def get_prospect_profile(
    client: Client,
    prospect_email: str,
    client_segment_id: str
) -> Optional[Dict]:
    """Get prospect with client isolation."""
    try:
        response = client.table("prospects").select("*").eq(
            "email", prospect_email
        ).eq("client_segment_id", client_segment_id).single().execute()
        
        return response.data if response.data else None
    except Exception as e:
        if "No rows found" in str(e):
            return None
        raise RuntimeError(f"Failed to get prospect profile: {e}") from e

async def find_warm_connections(
    client: Any,
    prospect_name: str,
    client_segment_id: str
) -> list[Dict]:
    """Find network connections with client filtering."""
    if not client:
        return []
    
    try:
        return await client.search(
            f"Find connections to {prospect_name}",
            filters={"client_segment_id": client_segment_id}
        )
    except Exception as e:
        raise RuntimeError(f"Graph search failed: {e}") from e