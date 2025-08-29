"""
Hybrid RAG Business Intelligence Agent - Main Implementation
Combines vector search, knowledge graphs, and hybrid search for hyper-personalized email insights.
"""

import logging
from typing import Dict, Any, List
from pydantic_ai import Agent, RunContext
from .providers import get_llm_model, validate_structured_output_support
from .dependencies import BusinessIntelligenceDependencies
from .prompts import SYSTEM_PROMPT
from .tools import (
    search_market_intelligence,
    find_network_connections,
    search_industry_context,
    get_comprehensive_intelligence,
    get_prospect_profile_tool,
    list_prospects_tool,
    get_warm_introduction_path_tool,
    get_career_progression_tool
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Validate structured output support for Graphiti integration
try:
    validate_structured_output_support()
    logger.info("✅ LLM provider supports structured output - Graphiti integration ready")
except Exception as e:
    logger.warning(f"⚠️ Structured output validation failed: {e}")

# Create the main business intelligence agent
business_intelligence_agent = Agent(
    get_llm_model(),
    system_prompt=SYSTEM_PROMPT,
    deps_type=BusinessIntelligenceDependencies
)

# Register Tool 1: Market Intelligence Search
@business_intelligence_agent.tool
async def search_market_intelligence_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    query: str,
    client_segment_id: str,
    max_results: int = 10,
    similarity_threshold: float = 0.7
) -> Dict[str, Any]:
    """
    Vector similarity search for market documents with client filtering.
    
    Searches through market intelligence documents using vector embeddings to find
    relevant content for email personalization. Always filters by client_segment_id
    to maintain data isolation.
    
    Args:
        query: Search query for market intelligence (e.g., "AI market trends Q4 2024")
        client_segment_id: Client isolation identifier (required for data security)
        max_results: Maximum number of results to return (1-50, default: 10)
        similarity_threshold: Minimum cosine similarity score (0.0-1.0, default: 0.7)
        
    Returns:
        Market intelligence documents with similarity scores and metadata
    """
    return await search_market_intelligence(ctx, query, client_segment_id, max_results, similarity_threshold)

# Register Tool 2: Network Connection Discovery  
@business_intelligence_agent.tool
async def find_network_connections_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    max_depth: int = 3,
    connection_types: List[str] = None
) -> Dict[str, Any]:
    """
    Graph search for warm introduction opportunities through knowledge graph.
    
    Uses Neo4j and Graphiti to traverse professional networks and identify potential
    warm introduction paths to target prospects. Respects client data boundaries.
    
    Args:
        prospect_email: Target prospect identifier (e.g., "john@techcorp.com")
        client_segment_id: Client isolation identifier (required for data security)
        max_depth: Maximum relationship traversal depth (1-5, default: 3)
        connection_types: Types of relationships to search (default: ["colleague", "alumni", "mutual_connection"])
        
    Returns:
        Warm introduction paths and network graph visualization data
    """
    if connection_types is None:
        connection_types = ["colleague", "alumni", "mutual_connection"]
    return await find_network_connections(ctx, prospect_email, client_segment_id, max_depth, connection_types)

# Register Tool 3: Industry Context Search
@business_intelligence_agent.tool  
async def search_industry_context_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    industry_query: str,
    client_segment_id: str,
    search_mode: str = "hybrid",
    max_results: int = 15
) -> Dict[str, Any]:
    """
    Hybrid search combining vector similarity and keyword matching for industry insights.
    
    Combines semantic vector search with PostgreSQL full-text search to provide
    comprehensive industry context for email personalization. Uses TSVector and
    vector embeddings for optimal coverage.
    
    Args:
        industry_query: Industry context search query (e.g., "fintech regulatory changes")
        client_segment_id: Client isolation identifier (required for data security)
        search_mode: Search strategy - "hybrid", "vector", or "keyword" (default: "hybrid")
        max_results: Maximum results per strategy (1-50, default: 15)
        
    Returns:
        Combined search results with industry insights and search strategy used
    """
    return await search_industry_context(ctx, industry_query, client_segment_id, search_mode, max_results)

# Register Tool 4: Comprehensive Intelligence Orchestration
@business_intelligence_agent.tool
async def get_comprehensive_intelligence_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    analysis_depth: str = "detailed",
    include_sections: List[str] = None
) -> Dict[str, Any]:
    """
    Master orchestration function combining all intelligence layers.
    
    Coordinates all other business intelligence tools to provide a complete
    analysis combining market intelligence, network connections, career data,
    and industry context. Executes searches in parallel for optimal performance.
    
    Args:
        prospect_email: Target prospect identifier (e.g., "sarah@startup.io")
        client_segment_id: Client isolation identifier (required for data security)
        analysis_depth: Analysis level - "basic", "detailed", or "comprehensive" (default: "detailed")
        include_sections: Sections to analyze - ["market", "network", "career", "industry"] (default: all)
        
    Returns:
        Unified intelligence data with confidence scores and individual results
    """
    if include_sections is None:
        include_sections = ["market", "network", "career", "industry"]
    return await get_comprehensive_intelligence(ctx, prospect_email, client_segment_id, analysis_depth, include_sections)

# Register Tool 5: Prospect Profile Retrieval
@business_intelligence_agent.tool
async def get_prospect_profile_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    include_history: bool = True,
    include_enrichments: bool = True
) -> Dict[str, Any]:
    """
    Supabase integration for comprehensive career intelligence.
    
    Retrieves detailed prospect profiles from Supabase business intelligence tables,
    including employment history, enrichment data, and career progression information.
    Always respects client data boundaries.
    
    Args:
        prospect_email: Prospect identifier (e.g., "alex@company.com")
        client_segment_id: Client isolation identifier (required for data security)
        include_history: Include employment history JSONB data (default: True)
        include_enrichments: Include third-party enrichment data (default: True)
        
    Returns:
        Complete prospect profile with career data and external intelligence
    """
    return await get_prospect_profile_tool(ctx, prospect_email, client_segment_id, include_history, include_enrichments)

# Register Tool 6: Prospect Discovery and Listing
@business_intelligence_agent.tool
async def list_prospects_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    client_segment_id: str,
    filters: Dict[str, Any] = None,
    limit: int = 50,
    sort_by: str = "last_updated"
) -> Dict[str, Any]:
    """
    Client-filtered prospect discovery and listing.
    
    Discovers and lists prospects from Supabase with advanced filtering capabilities.
    Always filtered by client_segment_id to prevent cross-client data access.
    Supports pagination and custom sorting.
    
    Args:
        client_segment_id: Client isolation identifier (required for data security)
        filters: Additional prospect filters as key-value pairs (default: {})
        limit: Maximum number of prospects to return (1-200, default: 50)
        sort_by: Sorting criteria field name (default: "last_updated")
        
    Returns:
        Filtered prospect list with total count and applied filter summary
    """
    if filters is None:
        filters = {}
    return await list_prospects_tool(ctx, client_segment_id, filters, limit, sort_by)

# Register Tool 7: Warm Introduction Path Discovery
@business_intelligence_agent.tool
async def get_warm_introduction_path_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    from_person: str,
    to_prospect: str,
    client_segment_id: str,
    max_hops: int = 4
) -> Dict[str, Any]:
    """
    Neo4j graph traversal for specific connection paths.
    
    Uses Neo4j shortest path algorithms with Graphiti relationship strength analysis
    to find optimal warm introduction routes between specific people. Analyzes
    connection quality and provides recommendations.
    
    Args:
        from_person: Source person identifier (usually client contact)
        to_prospect: Target prospect email (e.g., "target@company.com")
        client_segment_id: Client isolation identifier (required for data security)
        max_hops: Maximum path length to search (1-6, default: 4)
        
    Returns:
        Introduction paths with strength scores and recommended route
    """
    return await get_warm_introduction_path_tool(ctx, from_person, to_prospect, client_segment_id, max_hops)

# Register Tool 8: Career Progression Analysis
@business_intelligence_agent.tool
async def get_career_progression_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    time_window: int = 24,
    include_predictions: bool = True
) -> Dict[str, Any]:
    """
    Temporal career intelligence analysis using bi-temporal tracking.
    
    Analyzes career progression patterns using Graphiti's bi-temporal capabilities
    (event time vs ingestion time) combined with Supabase employment history.
    Identifies optimal outreach timing based on career transitions.
    
    Args:
        prospect_email: Target prospect identifier (e.g., "career@tracking.com")
        client_segment_id: Client isolation identifier (required for data security)
        time_window: Analysis window in months (6-120, default: 24)
        include_predictions: Include future career trajectory predictions (default: True)
        
    Returns:
        Career timeline, progression analysis, timing opportunities, and predictions
    """
    return await get_career_progression_tool(ctx, prospect_email, client_segment_id, time_window, include_predictions)

# Agent information and utilities
def get_agent_info() -> Dict[str, Any]:
    """Get information about the business intelligence agent."""
    return {
        "name": "Hybrid RAG Business Intelligence Agent",
        "description": "Combines vector search, knowledge graphs, and hybrid search for hyper-personalized email insights",
        "tools_count": len(business_intelligence_agent.tools),
        "tool_names": [tool.name for tool in business_intelligence_agent.tools],
        "databases": ["PostgreSQL+PGVector", "Neo4j+Graphiti", "Supabase"],
        "capabilities": [
            "Market intelligence analysis",
            "Network connection discovery", 
            "Career timing intelligence",
            "Hybrid search optimization"
        ]
    }

def validate_agent_setup() -> Dict[str, Any]:
    """Validate agent configuration and tool registration."""
    try:
        agent_info = get_agent_info()
        
        # Check tool count
        expected_tools = 8
        actual_tools = agent_info["tools_count"]
        
        if actual_tools != expected_tools:
            return {
                "valid": False,
                "error": f"Expected {expected_tools} tools, found {actual_tools}",
                "tools": agent_info["tool_names"]
            }
        
        # Check required tools
        required_tools = [
            "search_market_intelligence_tool",
            "find_network_connections_tool",
            "search_industry_context_tool", 
            "get_comprehensive_intelligence_tool",
            "get_prospect_profile_tool",
            "list_prospects_tool",
            "get_warm_introduction_path_tool",
            "get_career_progression_tool"
        ]
        
        missing_tools = [tool for tool in required_tools if tool not in agent_info["tool_names"]]
        if missing_tools:
            return {
                "valid": False,
                "error": f"Missing required tools: {missing_tools}",
                "tools": agent_info["tool_names"]
            }
        
        return {
            "valid": True,
            "message": "Agent setup validation passed",
            "agent_info": agent_info
        }
        
    except Exception as e:
        return {
            "valid": False,
            "error": f"Agent validation failed: {e}",
            "exception": str(e)
        }

# Log agent setup completion
logger.info(f"🤖 Business Intelligence Agent initialized with {len(business_intelligence_agent.tools)} tools")
logger.info(f"🔧 Tools: {[tool.name for tool in business_intelligence_agent.tools]}")

# Validate agent setup on import
validation_result = validate_agent_setup()
if validation_result["valid"]:
    logger.info("✅ Agent setup validation passed")
else:
    logger.error(f"❌ Agent setup validation failed: {validation_result['error']}")

# Main agent instance for external use
__all__ = ["business_intelligence_agent", "BusinessIntelligenceDependencies", "get_agent_info", "validate_agent_setup"]