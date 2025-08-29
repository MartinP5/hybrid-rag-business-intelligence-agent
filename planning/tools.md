# Business Intelligence Tools - Hybrid RAG Agent

## Overview

This document specifies 8 essential tools for the Pydantic AI business intelligence agent that combines vector search, knowledge graph, and hybrid search capabilities for hyper-personalized email insights.

**Key Requirements:**
- Client isolation via `client_segment_id` filtering
- Multi-database integration (PostgreSQL+PGVector, Neo4j+Graphiti, Supabase)
- Simple parameter design (1-4 parameters per tool)
- Graceful error handling with partial results
- Async patterns for all database operations

## Tool Specifications

### 1. search_market_intelligence()

**Purpose:** Vector similarity search for market documents with client filtering

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `query: str` - Search query for market intelligence
- `client_segment_id: str` - Client isolation identifier
- `max_results: int = 10` - Maximum number of results (1-50)
- `similarity_threshold: float = 0.7` - Minimum cosine similarity score

**Returns:** 
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `results: List[Dict]` - Market intelligence documents
  - `metadata: Dict` - Search metadata (query, count, threshold)
  - `error: str` - Error message if failed

**Database Operations:**
- PostgreSQL vector search with cosine similarity
- Client filtering on document metadata
- HNSW index optimization for performance

**Error Handling:**
- Database connection failures: Return empty results with error message
- Invalid parameters: Return validation error
- Timeout: Return partial results with timeout warning

### 2. find_network_connections()

**Purpose:** Graph search for warm introduction opportunities through knowledge graph

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `prospect_email: str` - Target prospect identifier
- `client_segment_id: str` - Client isolation identifier
- `max_depth: int = 3` - Maximum relationship traversal depth
- `connection_types: List[str] = ["colleague", "alumni", "mutual_connection"]` - Relationship types

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `connections: List[Dict]` - Warm introduction paths
  - `graph_data: Dict` - Network visualization data
  - `error: str` - Error message if failed

**Database Operations:**
- Neo4j graph traversal with Graphiti integration
- Multi-hop relationship discovery
- Client-filtered node access

**Error Handling:**
- Graph database unavailable: Return empty connections with error
- Invalid email: Return validation error
- Deep traversal timeout: Return partial paths with depth limit warning

### 3. search_industry_context()

**Purpose:** Hybrid search combining vector similarity and keyword matching for industry insights

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `industry_query: str` - Industry context search query
- `client_segment_id: str` - Client isolation identifier
- `search_mode: Literal["hybrid", "vector", "keyword"] = "hybrid"` - Search strategy
- `max_results: int = 15` - Maximum results per strategy

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `industry_insights: List[Dict]` - Combined search results
  - `search_strategy: str` - Actual strategy used
  - `error: str` - Error message if failed

**Database Operations:**
- PostgreSQL hybrid search (TSVector + vector embeddings)
- Weighted result combination
- Client-filtered document access

**Error Handling:**
- Search service failure: Fallback to single strategy
- No results: Return empty list with suggestions
- Parameter validation: Return detailed parameter errors

### 4. get_comprehensive_intelligence()

**Purpose:** Master orchestration function combining all intelligence layers

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `prospect_email: str` - Target prospect identifier
- `client_segment_id: str` - Client isolation identifier
- `analysis_depth: Literal["basic", "detailed", "comprehensive"] = "detailed"` - Analysis level
- `include_sections: List[str] = ["market", "network", "career", "industry"]` - Intelligence sections

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Overall operation status
  - `intelligence_summary: Dict` - Unified intelligence data
  - `individual_results: Dict` - Results from each tool
  - `confidence_scores: Dict` - Reliability metrics per section
  - `error: str` - Any errors encountered

**Database Operations:**
- Orchestrates calls to other tools
- Combines results from all three databases
- Handles partial failures gracefully

**Error Handling:**
- Service failures: Continue with available data sources
- Data inconsistencies: Flag conflicts and provide confidence scores
- Timeout: Return results from completed operations

### 5. get_prospect_profile()

**Purpose:** Supabase integration for comprehensive career intelligence

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `prospect_email: str` - Prospect identifier
- `client_segment_id: str` - Client isolation identifier
- `include_history: bool = True` - Include employment history
- `include_enrichments: bool = True` - Include third-party data

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `profile_data: Dict` - Complete prospect profile
  - `employment_history: List[Dict]` - Career progression
  - `enrichment_data: Dict` - External intelligence
  - `error: str` - Error message if failed

**Database Operations:**
- Supabase REST API queries
- JSONB field processing for employment_history
- Client-filtered table access

**Error Handling:**
- API unavailable: Return cached data if available
- Missing prospect: Return empty profile with suggestions
- Partial data: Return available fields with missing data flags

### 6. list_prospects()

**Purpose:** Client-filtered prospect discovery and listing

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `client_segment_id: str` - Client isolation identifier
- `filters: Dict[str, Any] = {}` - Additional prospect filters
- `limit: int = 50` - Maximum number of prospects
- `sort_by: str = "last_updated"` - Sorting criteria

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `prospects: List[Dict]` - Filtered prospect list
  - `total_count: int` - Total available prospects
  - `filter_summary: Dict` - Applied filters
  - `error: str` - Error message if failed

**Database Operations:**
- Supabase filtered queries
- Pagination and sorting
- Count queries for totals

**Error Handling:**
- Invalid filters: Return validation errors with suggestions
- Large result sets: Implement pagination automatically
- Database timeout: Return partial results with continuation token

### 7. get_warm_introduction_path()

**Purpose:** Neo4j graph traversal for specific connection paths

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `from_person: str` - Source person (usually client contact)
- `to_prospect: str` - Target prospect email
- `client_segment_id: str` - Client isolation identifier
- `max_hops: int = 4` - Maximum path length

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `introduction_paths: List[Dict]` - Ordered connection paths
  - `path_strengths: List[float]` - Connection strength scores
  - `recommended_path: Dict` - Best introduction route
  - `error: str` - Error message if failed

**Database Operations:**
- Neo4j shortest path algorithms
- Graphiti relationship strength analysis
- Client-filtered node traversal

**Error Handling:**
- No path found: Return alternative suggestions
- Graph service down: Return empty paths with manual research suggestion
- Complex paths: Simplify and return top 3 options

### 8. get_career_progression()

**Purpose:** Temporal career intelligence analysis using bi-temporal tracking

**Implementation Pattern:** `@agent.tool` with `RunContext[BusinessIntelligenceDependencies]`

**Parameters:**
- `prospect_email: str` - Target prospect identifier
- `client_segment_id: str` - Client isolation identifier
- `time_window: int = 24` - Analysis window in months
- `include_predictions: bool = True` - Include career trajectory predictions

**Returns:**
- `Dict[str, Any]` with structure:
  - `success: bool` - Operation status
  - `career_timeline: List[Dict]` - Chronological career data
  - `progression_analysis: Dict` - Career pattern insights
  - `timing_opportunities: List[Dict]` - Engagement timing suggestions
  - `predictions: Dict` - Future career trajectory (if enabled)
  - `error: str` - Error message if failed

**Database Operations:**
- Graphiti bi-temporal queries (event time vs ingestion time)
- Supabase employment history analysis
- Cross-database temporal correlation

**Error Handling:**
- Insufficient data: Return available timeline with data gaps noted
- Temporal inconsistencies: Flag conflicts and provide confidence ranges
- Service failures: Return basic timeline from available sources

## Implementation Guidelines

### Dependency Pattern

All tools use the same dependency structure:

```python
@dataclass
class BusinessIntelligenceDependencies:
    """Multi-database dependencies for business intelligence tools"""
    # PostgreSQL + PGVector
    database_url: str
    
    # Supabase
    supabase_url: str
    supabase_key: str
    
    # Neo4j + Graphiti
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    
    # Client context
    client_segment_id: str
    
    # Connection pools (initialized once)
    db_pool: Optional[Pool] = None
    supabase_client: Optional[Client] = None
    graphiti_client: Optional[GraphitiClient] = None
```

### Error Response Pattern

Standardized error handling across all tools:

```python
async def handle_tool_error(error: Exception, context: str, partial_data: Any = None) -> Dict[str, Any]:
    """Standardized error handling with graceful degradation"""
    return {
        "success": False,
        "error": str(error),
        "error_type": type(error).__name__,
        "context": context,
        "partial_data": partial_data,  # Return what we have
        "suggestions": get_error_suggestions(error, context)
    }
```

### Client Isolation Pattern

Every database query must include client filtering:

```python
# PostgreSQL example
WHERE metadata->>'client_segment_id' = $1

# Neo4j example  
MATCH (n:Person {client_segment_id: $client_segment_id})

# Supabase example
.eq('client_segment_id', client_segment_id)
```

### Performance Requirements

- Individual tools: < 2 seconds response time
- Comprehensive intelligence: < 5 seconds total
- Database connection pooling for all services
- Async/await patterns throughout
- Query optimization with proper indexing

### Security Considerations

- API key management via environment variables
- Input validation using Pydantic models
- SQL injection prevention with parameterized queries
- Rate limiting on expensive operations
- Audit logging for compliance

## Testing Strategy

### Development Testing with TestModel

```python
# Quick validation without real database calls
test_model = TestModel(call_tools=['search_market_intelligence'])
with agent.override(model=test_model):
    result = agent.run_sync('Search for AI market trends', deps=test_deps)
```

### Integration Testing Patterns

- Mock database connections for unit tests
- Test environment with real databases for integration tests
- Client isolation testing to prevent data leakage
- Error scenario testing for each failure mode
- Performance testing under load

### Validation Checklist

- ✅ All 8 tools registered with agent
- ✅ Client isolation enforced at database level
- ✅ Error handling with graceful degradation
- ✅ Performance under expected load
- ✅ Security validation passed
- ✅ Cross-database consistency maintained

## Tool Registration Function

```python
def register_business_intelligence_tools(agent, deps_type):
    """Register all 8 business intelligence tools with the agent"""
    
    # Tools will be implemented following the specifications above
    # Each using @agent.tool decorator with proper error handling
    # Client isolation enforced in every database query
    # Async patterns for all external service calls
    
    logger.info(f"Registered {len(agent.tools)} business intelligence tools")
```

This specification provides the foundation for implementing production-ready business intelligence tools that combine multiple search strategies while maintaining strict client isolation and robust error handling.