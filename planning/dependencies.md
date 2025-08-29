# Hybrid RAG Business Intelligence Agent - Dependency Configuration

## Overview

Minimal dependency configuration for a business intelligence agent that combines:
- **PostgreSQL + PGVector** for vector search of market documents
- **Neo4j + Graphiti** for knowledge graphs and relationship intelligence
- **Supabase** for business intelligence tables (prospects, enrichments, client segments)

## Core Philosophy

**MINIMAL CONFIG**: Essential environment variables only, single LLM provider, simple dataclass dependencies.

## Environment Variables

### Required Configuration (.env)

```bash
# LLM Configuration (REQUIRED - Structured output support for Graphiti)
LLM_PROVIDER=openai  # Options: openai, anthropic, gemini (all support structured output)
LLM_API_KEY=your-openai-api-key-here
LLM_MODEL=gpt-4o  # Default model with structured output support
LLM_BASE_URL=https://api.openai.com/v1

# PostgreSQL + PGVector (REQUIRED)
DATABASE_URL=postgresql://user:password@localhost:5432/hybrid_rag_db

# Neo4j + Graphiti (REQUIRED)
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-neo4j-password

# Supabase Business Intelligence (REQUIRED)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key

# Application Settings (OPTIONAL)
APP_ENV=development
LOG_LEVEL=INFO
DEBUG=false
MAX_RETRIES=3
TIMEOUT_SECONDS=30
```

### Security Notes

- No API keys in version control
- Use `.env.example` as template
- Validate all keys on startup
- Structured output LLM required for Graphiti

## Dependency Architecture

### Single Dependencies Dataclass

```python
# dependencies.py
@dataclass
class BusinessIntelligenceDependencies:
    """Multi-database dependencies for BI agent."""
    
    # Database connections
    db_pool: Optional[Any] = None  # PostgreSQL + PGVector
    graph_client: Optional[Any] = None  # Graphiti + Neo4j
    supabase_client: Optional[Any] = None  # Supabase
    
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
    def from_settings(cls, settings, client_segment_id: str, **kwargs):
        """Create dependencies from settings with client isolation."""
        return cls(
            client_segment_id=client_segment_id,
            max_retries=settings.max_retries,
            timeout=settings.timeout_seconds,
            debug=settings.debug,
            **kwargs
        )
    
    async def cleanup(self):
        """Cleanup database connections."""
        if self.db_pool:
            await self.db_pool.close()
        if self.graph_client:
            await self.graph_client.close()
        if self.supabase_client:
            await self.supabase_client.aclose()
```

## Database Connection Patterns

### PostgreSQL + PGVector Connection

```python
# Connection pool pattern for vector search
async def create_db_pool(database_url: str) -> asyncpg.Pool:
    return await asyncpg.create_pool(
        database_url,
        min_size=5,
        max_size=20,
        max_queries=50000,
        max_inactive_connection_lifetime=300.0
    )

# Vector search with client isolation
async def match_chunks_filtered(
    pool: asyncpg.Pool,
    query_embedding: List[float],
    client_segment_id: str,
    match_threshold: float = 0.8,
    match_count: int = 10
) -> List[Dict]:
    """Vector search with mandatory client filtering."""
    async with pool.acquire() as conn:
        return await conn.fetch("""
            SELECT content, metadata, similarity
            FROM match_chunks($1, $2, $3)
            WHERE (metadata->>'client_segment_id') = $4
            ORDER BY similarity DESC
        """, query_embedding, match_threshold, match_count, client_segment_id)
```

### Neo4j + Graphiti Integration

```python
# Graphiti client with structured output requirement
from graphiti_client import GraphitiClient

async def create_graphiti_client(
    neo4j_uri: str, 
    neo4j_user: str, 
    neo4j_password: str,
    llm_model  # Must support structured output
) -> GraphitiClient:
    """Create Graphiti client with structured output LLM."""
    return GraphitiClient(
        uri=neo4j_uri,
        user=neo4j_user,
        password=neo4j_password,
        llm=llm_model,  # OpenAI/Anthropic/Gemini with structured output
        embedding_model="text-embedding-3-small"
    )

# Relationship search with client isolation
async def find_warm_connections(
    client: GraphitiClient,
    prospect_name: str,
    client_segment_id: str
) -> List[Dict]:
    """Find network connections with client filtering."""
    return await client.search(
        f"Find connections to {prospect_name}",
        filters={"client_segment_id": client_segment_id}
    )
```

### Supabase Integration

```python
# Supabase client for BI tables
from supabase import create_client

def create_supabase_client(url: str, key: str):
    """Create Supabase client for BI operations."""
    return create_client(url, key)

# Client-filtered queries
async def get_prospect_profile(
    client,
    prospect_email: str,
    client_segment_id: str
) -> Optional[Dict]:
    """Get prospect with client isolation."""
    response = client.table("prospects").select("*").eq(
        "email", prospect_email
    ).eq("client_segment_id", client_segment_id).single().execute()
    
    return response.data if response.data else None
```

## Python Dependencies

### requirements.txt

```txt
# Core Pydantic AI
pydantic-ai>=0.1.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-dotenv>=1.0.0

# LLM Providers (structured output support required)
openai>=1.0.0  # Primary choice - excellent structured output
anthropic>=0.7.0  # Alternative with structured output
google-generativeai>=0.3.0  # Alternative with structured output

# Database Drivers
asyncpg>=0.28.0  # PostgreSQL + PGVector
neo4j>=5.26.0  # Neo4j driver
supabase>=2.0.0  # Supabase client

# Graphiti Integration
graphiti-client>=0.1.0  # Knowledge graph management

# Vector Operations
numpy>=1.24.0
pgvector>=0.2.0  # PostgreSQL vector extension

# Async HTTP
httpx>=0.25.0
aiofiles>=23.0.0

# Development & Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0
black>=23.0.0
ruff>=0.1.0

# Monitoring
loguru>=0.7.0
```

## File Structure Specification

```
dependencies/
├── __init__.py
├── settings.py          # Environment configuration with pydantic-settings
├── providers.py         # LLM model configuration (structured output)
├── dependencies.py      # Multi-database dependencies dataclass  
├── agent.py            # Main agent initialization
├── .env.example        # Environment template
└── requirements.txt    # Python dependencies
```

## Key Configuration Patterns

### 1. Environment Configuration (settings.py)

- Use `pydantic-settings` with `load_dotenv()`
- Validate all database URLs and API keys
- Structured output LLM requirement validation
- Client isolation configuration

### 2. Model Provider Setup (providers.py)

- Support OpenAI, Anthropic, Gemini (structured output providers)
- Environment-based provider selection
- No fallback models (keep simple)
- Graphiti compatibility verification

### 3. Agent Dependencies (dependencies.py)

- Single dataclass with all database connections
- Lazy initialization for expensive resources
- Client isolation as required parameter
- Proper async cleanup methods

### 4. Agent Initialization (agent.py)

- Module-level agent instance
- Structured output support for Graphiti integration
- Multi-database dependency injection
- Error handling for connection failures

## Security Requirements

### Client Isolation
- `client_segment_id` filtering on all database queries
- Prevent cross-client data contamination
- Validate client context in every tool

### API Security
- Environment-based API key management
- Input validation with Pydantic models
- Database connection pooling limits
- Rate limiting on expensive operations

### Data Protection
- No sensitive data in logs
- Parameterized queries for SQL injection prevention
- Secure connection strings
- Audit trail for BI data access

## Testing Configuration

### Test Dependencies

```python
# Test configuration pattern
@pytest.fixture
def test_dependencies():
    return BusinessIntelligenceDependencies(
        client_segment_id="test_client_123",
        debug=True
    )

@pytest.fixture  
def test_agent():
    from pydantic_ai.models.test import TestModel
    from pydantic_ai import Agent
    
    return Agent(
        TestModel(),
        deps_type=BusinessIntelligenceDependencies
    )
```

### Mock Database Clients

```python
# Mock pattern for testing
class MockDatabaseDependencies:
    db_pool = Mock()
    graph_client = Mock() 
    supabase_client = Mock()
    client_segment_id = "test_client"
```

## Performance Considerations

### Connection Pooling

- PostgreSQL: 5-20 connections
- Neo4j: Single client with session pooling
- Supabase: HTTP client with connection limits

### Query Optimization

- Vector search: HNSW indexing
- Graph queries: Proper Cypher indexing
- Supabase: Row Level Security + indexes

### Resource Management

- Async context managers for connections
- Proper cleanup in `dependencies.cleanup()`
- Timeout configuration for all operations

## Critical Integration Notes

### Graphiti Requirements

1. **Structured Output LLM**: OpenAI, Anthropic, or Gemini required
2. **Bi-temporal Tracking**: Career timing intelligence support
3. **Incremental Updates**: Real-time graph updates without recomputation
4. **Client Isolation**: Custom metadata filtering for multi-tenant support

### Multi-Database Orchestration

1. **Transaction Management**: No distributed transactions - eventual consistency
2. **Error Handling**: Graceful degradation when services unavailable  
3. **Data Consistency**: Client isolation enforced at every query level
4. **Performance**: Connection pooling and query optimization required

This dependency configuration provides the minimal, essential infrastructure for the hybrid RAG business intelligence agent while maintaining security, performance, and multi-database integration requirements.