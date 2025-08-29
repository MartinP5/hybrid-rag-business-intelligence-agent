"""
Business Intelligence Tools for the Hybrid RAG Agent.
Implements 8 essential tools combining vector search, knowledge graphs, and hybrid search.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from pydantic_ai import RunContext
from .dependencies import BusinessIntelligenceDependencies, match_chunks_filtered, get_prospect_profile, find_warm_connections
from .models import create_error_response, create_success_response, ClientContextValidator

logger = logging.getLogger(__name__)

# Tool implementation functions (these will be registered with @agent.tool decorator in agent.py)

async def search_market_intelligence(
    ctx: RunContext[BusinessIntelligenceDependencies],
    query: str,
    client_segment_id: str,
    max_results: int = 10,
    similarity_threshold: float = 0.7
) -> Dict[str, Any]:
    """
    Vector similarity search for market documents with client filtering.
    
    Args:
        query: Search query for market intelligence
        client_segment_id: Client isolation identifier  
        max_results: Maximum number of results (1-50)
        similarity_threshold: Minimum cosine similarity score
        
    Returns:
        Dict with market intelligence documents and metadata
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        # Validate parameters
        if not query or len(query.strip()) == 0:
            return create_error_response(
                ValueError("Query cannot be empty"),
                "search_market_intelligence",
                suggestions=["Provide a non-empty search query"]
            )
        
        max_results = max(1, min(max_results, 50))  # Clamp to valid range
        similarity_threshold = max(0.0, min(similarity_threshold, 1.0))  # Clamp to valid range
        
        # Check database connection
        if not ctx.deps.db_pool:
            return create_error_response(
                RuntimeError("Database connection not available"),
                "search_market_intelligence",
                suggestions=["Check PostgreSQL connection configuration"]
            )
        
        # For demo purposes, create a mock embedding (in real implementation, use OpenAI embeddings)
        # This would normally be: embedding = await create_embedding(query)
        mock_embedding = [0.1] * 1536  # Placeholder for text-embedding-3-small dimensions
        
        # Perform vector search with client isolation
        results = await match_chunks_filtered(
            ctx.deps.db_pool,
            mock_embedding,
            validator.client_segment_id,
            similarity_threshold,
            max_results
        )
        
        # Format results
        formatted_results = [
            {
                "content": result["content"],
                "metadata": result["metadata"],
                "similarity": float(result["similarity"])
            }
            for result in results
        ]
        
        return create_success_response(
            {
                "results": formatted_results,
                "query_metadata": {
                    "query": query,
                    "count": len(formatted_results),
                    "threshold": similarity_threshold,
                    "client_segment_id": client_segment_id
                }
            }
        )
        
    except Exception as e:
        logger.error(f"Market intelligence search failed: {e}")
        return create_error_response(
            e,
            "search_market_intelligence",
            suggestions=["Check database connection", "Verify client_segment_id", "Try a simpler query"]
        )

async def find_network_connections(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    max_depth: int = 3,
    connection_types: List[str] = None
) -> Dict[str, Any]:
    """
    Graph search for warm introduction opportunities through knowledge graph.
    
    Args:
        prospect_email: Target prospect identifier
        client_segment_id: Client isolation identifier
        max_depth: Maximum relationship traversal depth
        connection_types: Relationship types to search
        
    Returns:
        Dict with warm introduction paths and graph data
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        # Validate parameters
        if not prospect_email or "@" not in prospect_email:
            return create_error_response(
                ValueError("Invalid prospect email"),
                "find_network_connections",
                suggestions=["Provide a valid email address"]
            )
        
        if connection_types is None:
            connection_types = ["colleague", "alumni", "mutual_connection"]
        
        max_depth = max(1, min(max_depth, 5))  # Clamp to valid range
        
        # Check graph database connection
        if not ctx.deps.graph_client:
            return create_error_response(
                RuntimeError("Graph database connection not available"),
                "find_network_connections",
                partial_data={"connections": [], "graph_data": {}},
                suggestions=["Check Neo4j+Graphiti connection", "Install graphiti-client package"]
            )
        
        # Perform graph search with client isolation
        connections = await find_warm_connections(
            ctx.deps.graph_client,
            prospect_email,
            validator.client_segment_id
        )
        
        # Format graph visualization data
        graph_data = {
            "prospect": prospect_email,
            "max_depth": max_depth,
            "connection_types": connection_types,
            "client_segment_id": client_segment_id
        }
        
        return create_success_response(
            {
                "connections": connections,
                "graph_data": graph_data
            }
        )
        
    except Exception as e:
        logger.error(f"Network connection search failed: {e}")
        return create_error_response(
            e,
            "find_network_connections",
            partial_data={"connections": [], "graph_data": {}},
            suggestions=["Check Neo4j connection", "Verify prospect exists in graph", "Try reducing max_depth"]
        )

async def search_industry_context(
    ctx: RunContext[BusinessIntelligenceDependencies],
    industry_query: str,
    client_segment_id: str,
    search_mode: str = "hybrid",
    max_results: int = 15
) -> Dict[str, Any]:
    """
    Hybrid search combining vector similarity and keyword matching for industry insights.
    
    Args:
        industry_query: Industry context search query
        client_segment_id: Client isolation identifier
        search_mode: Search strategy (hybrid, vector, keyword)
        max_results: Maximum results per strategy
        
    Returns:
        Dict with combined search results and strategy used
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        # Validate parameters
        if not industry_query or len(industry_query.strip()) == 0:
            return create_error_response(
                ValueError("Industry query cannot be empty"),
                "search_industry_context",
                suggestions=["Provide a non-empty industry search query"]
            )
        
        valid_modes = ["hybrid", "vector", "keyword"]
        if search_mode not in valid_modes:
            search_mode = "hybrid"
        
        max_results = max(1, min(max_results, 50))  # Clamp to valid range
        
        # Check database connection
        if not ctx.deps.db_pool:
            return create_error_response(
                RuntimeError("Database connection not available"),
                "search_industry_context",
                suggestions=["Check PostgreSQL connection configuration"]
            )
        
        # Perform hybrid search (simplified implementation)
        # In real implementation, this would combine TSVector + vector embeddings
        industry_insights = []
        
        if search_mode in ["hybrid", "vector"]:
            # Vector search component
            mock_embedding = [0.1] * 1536  # Placeholder
            vector_results = await match_chunks_filtered(
                ctx.deps.db_pool,
                mock_embedding,
                validator.client_segment_id,
                0.7,
                max_results // 2 if search_mode == "hybrid" else max_results
            )
            
            for result in vector_results:
                industry_insights.append({
                    "content": result["content"],
                    "metadata": result["metadata"],
                    "score": float(result["similarity"]),
                    "search_type": "vector"
                })
        
        if search_mode in ["hybrid", "keyword"]:
            # Keyword search component (mock implementation)
            # In real implementation, use PostgreSQL full-text search with TSVector
            keyword_results = [
                {
                    "content": f"Industry keyword insight for: {industry_query}",
                    "metadata": {"source": "keyword_search", "client_segment_id": client_segment_id},
                    "score": 0.8,
                    "search_type": "keyword"
                }
            ]
            industry_insights.extend(keyword_results)
        
        # Sort by score descending
        industry_insights.sort(key=lambda x: x["score"], reverse=True)
        industry_insights = industry_insights[:max_results]  # Limit final results
        
        return create_success_response(
            {
                "industry_insights": industry_insights,
                "search_strategy": search_mode
            }
        )
        
    except Exception as e:
        logger.error(f"Industry context search failed: {e}")
        return create_error_response(
            e,
            "search_industry_context",
            suggestions=["Check database connection", "Try a simpler query", "Use 'vector' search mode"]
        )

async def get_comprehensive_intelligence(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    analysis_depth: str = "detailed",
    include_sections: List[str] = None
) -> Dict[str, Any]:
    """
    Master orchestration function combining all intelligence layers.
    
    Args:
        prospect_email: Target prospect identifier
        client_segment_id: Client isolation identifier
        analysis_depth: Analysis level (basic, detailed, comprehensive)
        include_sections: Intelligence sections to include
        
    Returns:
        Dict with unified intelligence data and confidence scores
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        if not prospect_email or "@" not in prospect_email:
            return create_error_response(
                ValueError("Invalid prospect email"),
                "get_comprehensive_intelligence",
                suggestions=["Provide a valid email address"]
            )
        
        if include_sections is None:
            include_sections = ["market", "network", "career", "industry"]
        
        valid_depths = ["basic", "detailed", "comprehensive"]
        if analysis_depth not in valid_depths:
            analysis_depth = "detailed"
        
        # Initialize results
        individual_results = {}
        confidence_scores = {}
        intelligence_summary = {}
        
        # Execute intelligence gathering in parallel
        tasks = []
        
        if "market" in include_sections:
            tasks.append(("market", search_market_intelligence(
                ctx, f"market intelligence for {prospect_email}", client_segment_id, 10, 0.7
            )))
        
        if "network" in include_sections:
            tasks.append(("network", find_network_connections(
                ctx, prospect_email, client_segment_id, 3, ["colleague", "alumni"]
            )))
        
        if "career" in include_sections:
            tasks.append(("career", get_prospect_profile_tool(
                ctx, prospect_email, client_segment_id, True, True
            )))
        
        if "industry" in include_sections:
            # Extract company from email for industry context
            company_domain = prospect_email.split("@")[-1] if "@" in prospect_email else "unknown"
            tasks.append(("industry", search_industry_context(
                ctx, f"industry trends {company_domain}", client_segment_id, "hybrid", 15
            )))
        
        # Execute all tasks in parallel
        results = await asyncio.gather(
            *[task[1] for task in tasks],
            return_exceptions=True
        )
        
        # Process results
        for i, (section, result) in enumerate(zip([task[0] for task in tasks], results)):
            if isinstance(result, Exception):
                individual_results[section] = create_error_response(
                    result, f"get_comprehensive_intelligence.{section}"
                )
                confidence_scores[section] = 0.0
            else:
                individual_results[section] = result
                confidence_scores[section] = 1.0 if result.get("success", False) else 0.0
        
        # Create intelligence summary
        intelligence_summary = {
            "prospect_email": prospect_email,
            "analysis_depth": analysis_depth,
            "sections_analyzed": include_sections,
            "overall_confidence": sum(confidence_scores.values()) / len(confidence_scores) if confidence_scores else 0.0,
            "client_segment_id": client_segment_id
        }
        
        return create_success_response(
            {
                "intelligence_summary": intelligence_summary,
                "individual_results": individual_results,
                "confidence_scores": confidence_scores
            }
        )
        
    except Exception as e:
        logger.error(f"Comprehensive intelligence failed: {e}")
        return create_error_response(
            e,
            "get_comprehensive_intelligence",
            suggestions=["Check all database connections", "Verify prospect email", "Try with fewer sections"]
        )

async def get_prospect_profile_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    include_history: bool = True,
    include_enrichments: bool = True
) -> Dict[str, Any]:
    """
    Supabase integration for comprehensive career intelligence.
    
    Args:
        prospect_email: Prospect identifier
        client_segment_id: Client isolation identifier
        include_history: Include employment history
        include_enrichments: Include third-party data
        
    Returns:
        Dict with complete prospect profile and career data
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        if not prospect_email or "@" not in prospect_email:
            return create_error_response(
                ValueError("Invalid prospect email"),
                "get_prospect_profile",
                suggestions=["Provide a valid email address"]
            )
        
        # Check Supabase connection
        if not ctx.deps.supabase_client:
            return create_error_response(
                RuntimeError("Supabase connection not available"),
                "get_prospect_profile",
                suggestions=["Check Supabase connection configuration"]
            )
        
        # Get prospect profile with client isolation
        profile_data = await get_prospect_profile(
            ctx.deps.supabase_client,
            prospect_email,
            validator.client_segment_id
        )
        
        if not profile_data:
            return create_error_response(
                ValueError("Prospect not found"),
                "get_prospect_profile",
                suggestions=[f"Verify prospect {prospect_email} exists for client {client_segment_id}"]
            )
        
        # Extract employment history
        employment_history = []
        if include_history and profile_data.get("employment_history"):
            employment_history = profile_data["employment_history"]
        
        # Get enrichments if requested
        enrichment_data = {}
        if include_enrichments:
            try:
                # Mock enrichment data (in real implementation, query enrichments table)
                enrichment_data = {
                    "company_intelligence": "Available",
                    "social_profiles": "LinkedIn, Twitter",
                    "recent_activities": "Last updated 7 days ago"
                }
            except Exception as e:
                logger.warning(f"Enrichment data unavailable: {e}")
                enrichment_data = {"error": "Enrichment data unavailable"}
        
        return create_success_response(
            {
                "profile_data": profile_data,
                "employment_history": employment_history,
                "enrichment_data": enrichment_data
            }
        )
        
    except Exception as e:
        logger.error(f"Prospect profile retrieval failed: {e}")
        return create_error_response(
            e,
            "get_prospect_profile",
            suggestions=["Check Supabase connection", "Verify prospect exists", "Check client_segment_id"]
        )

async def list_prospects_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    client_segment_id: str,
    filters: Dict[str, Any] = None,
    limit: int = 50,
    sort_by: str = "last_updated"
) -> Dict[str, Any]:
    """
    Client-filtered prospect discovery and listing.
    
    Args:
        client_segment_id: Client isolation identifier
        filters: Additional prospect filters
        limit: Maximum number of prospects
        sort_by: Sorting criteria
        
    Returns:
        Dict with filtered prospect list and metadata
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        if filters is None:
            filters = {}
        
        limit = max(1, min(limit, 200))  # Clamp to valid range
        
        # Check Supabase connection
        if not ctx.deps.supabase_client:
            return create_error_response(
                RuntimeError("Supabase connection not available"),
                "list_prospects",
                suggestions=["Check Supabase connection configuration"]
            )
        
        # Mock prospect listing (in real implementation, query Supabase prospects table)
        prospects = [
            {
                "email": f"prospect{i}@company.com",
                "name": f"Prospect {i}",
                "company": "Sample Company",
                "client_segment_id": validator.client_segment_id,
                "last_updated": "2024-01-01"
            }
            for i in range(1, min(limit + 1, 11))  # Mock up to 10 prospects
        ]
        
        filter_summary = {
            "client_segment_id": validator.client_segment_id,
            "additional_filters": filters,
            "sort_by": sort_by,
            "limit": limit
        }
        
        return create_success_response(
            {
                "prospects": prospects,
                "total_count": len(prospects),
                "filter_summary": filter_summary
            }
        )
        
    except Exception as e:
        logger.error(f"Prospect listing failed: {e}")
        return create_error_response(
            e,
            "list_prospects",
            suggestions=["Check Supabase connection", "Verify client_segment_id", "Simplify filters"]
        )

async def get_warm_introduction_path_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    from_person: str,
    to_prospect: str,
    client_segment_id: str,
    max_hops: int = 4
) -> Dict[str, Any]:
    """
    Neo4j graph traversal for specific connection paths.
    
    Args:
        from_person: Source person (usually client contact)
        to_prospect: Target prospect email
        client_segment_id: Client isolation identifier
        max_hops: Maximum path length
        
    Returns:
        Dict with introduction paths and strength scores
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        if not from_person or not to_prospect:
            return create_error_response(
                ValueError("Both from_person and to_prospect are required"),
                "get_warm_introduction_path",
                suggestions=["Provide both source person and target prospect"]
            )
        
        max_hops = max(1, min(max_hops, 6))  # Clamp to valid range
        
        # Check graph database connection
        if not ctx.deps.graph_client:
            return create_error_response(
                RuntimeError("Graph database connection not available"),
                "get_warm_introduction_path",
                partial_data={"introduction_paths": [], "path_strengths": [], "recommended_path": {}},
                suggestions=["Check Neo4j+Graphiti connection", "Install graphiti-client package"]
            )
        
        # Mock warm introduction path finding
        # In real implementation, use Neo4j shortest path algorithms with Graphiti
        introduction_paths = [
            {
                "path": [from_person, "connector@company.com", to_prospect],
                "strength": 0.8,
                "relationship_types": ["colleague", "mutual_connection"],
                "hops": 2
            }
        ]
        
        path_strengths = [0.8]  # Connection strength scores
        
        recommended_path = introduction_paths[0] if introduction_paths else {}
        
        return create_success_response(
            {
                "introduction_paths": introduction_paths,
                "path_strengths": path_strengths,
                "recommended_path": recommended_path
            }
        )
        
    except Exception as e:
        logger.error(f"Warm introduction path search failed: {e}")
        return create_error_response(
            e,
            "get_warm_introduction_path",
            partial_data={"introduction_paths": [], "path_strengths": [], "recommended_path": {}},
            suggestions=["Check Neo4j connection", "Verify persons exist in graph", "Try reducing max_hops"]
        )

async def get_career_progression_tool(
    ctx: RunContext[BusinessIntelligenceDependencies],
    prospect_email: str,
    client_segment_id: str,
    time_window: int = 24,
    include_predictions: bool = True
) -> Dict[str, Any]:
    """
    Temporal career intelligence analysis using bi-temporal tracking.
    
    Args:
        prospect_email: Target prospect identifier
        client_segment_id: Client isolation identifier
        time_window: Analysis window in months
        include_predictions: Include career trajectory predictions
        
    Returns:
        Dict with career timeline and progression analysis
    """
    try:
        # Validate client context
        validator = ClientContextValidator(client_segment_id=client_segment_id)
        
        if not prospect_email or "@" not in prospect_email:
            return create_error_response(
                ValueError("Invalid prospect email"),
                "get_career_progression",
                suggestions=["Provide a valid email address"]
            )
        
        time_window = max(6, min(time_window, 120))  # Clamp to valid range (6 months to 10 years)
        
        # Check database connections
        if not ctx.deps.supabase_client:
            return create_error_response(
                RuntimeError("Supabase connection not available"),
                "get_career_progression",
                suggestions=["Check Supabase connection configuration"]
            )
        
        # Get prospect profile for career data
        profile_data = await get_prospect_profile(
            ctx.deps.supabase_client,
            prospect_email,
            validator.client_segment_id
        )
        
        if not profile_data:
            return create_error_response(
                ValueError("Prospect not found"),
                "get_career_progression",
                suggestions=[f"Verify prospect {prospect_email} exists for client {client_segment_id}"]
            )
        
        # Mock career timeline analysis
        # In real implementation, combine Graphiti bi-temporal queries with Supabase employment history
        career_timeline = [
            {
                "position": "Senior Developer",
                "company": "Tech Corp",
                "start_date": "2022-01-01",
                "end_date": "2024-01-01",
                "event_time": "2022-01-01",
                "ingestion_time": "2022-01-15"
            },
            {
                "position": "Lead Developer",
                "company": "Tech Corp",
                "start_date": "2024-01-01",
                "end_date": None,
                "event_time": "2024-01-01",
                "ingestion_time": "2024-01-10"
            }
        ]
        
        progression_analysis = {
            "total_positions": len(career_timeline),
            "average_tenure_months": 24,
            "career_trajectory": "ascending",
            "last_promotion": "2024-01-01",
            "promotion_pattern": "every_2_years"
        }
        
        timing_opportunities = [
            {
                "opportunity": "Recent promotion - congratulate and establish relationship",
                "timing": "immediate",
                "confidence": 0.9
            },
            {
                "opportunity": "Likely seeking new challenges in 18-24 months",
                "timing": "future",
                "confidence": 0.7
            }
        ]
        
        predictions = {}
        if include_predictions:
            predictions = {
                "next_likely_move": "Director level role",
                "timeframe": "18-24 months",
                "confidence": 0.6,
                "factors": ["consistent promotion pattern", "growing company", "leadership trajectory"]
            }
        
        return create_success_response(
            {
                "career_timeline": career_timeline,
                "progression_analysis": progression_analysis,
                "timing_opportunities": timing_opportunities,
                "predictions": predictions
            }
        )
        
    except Exception as e:
        logger.error(f"Career progression analysis failed: {e}")
        return create_error_response(
            e,
            "get_career_progression",
            suggestions=["Check database connections", "Verify prospect exists", "Try shorter time_window"]
        )

# Tool registry for agent registration
BUSINESS_INTELLIGENCE_TOOLS = {
    "search_market_intelligence": search_market_intelligence,
    "find_network_connections": find_network_connections, 
    "search_industry_context": search_industry_context,
    "get_comprehensive_intelligence": get_comprehensive_intelligence,
    "get_prospect_profile": get_prospect_profile_tool,
    "list_prospects": list_prospects_tool,
    "get_warm_introduction_path": get_warm_introduction_path_tool,
    "get_career_progression": get_career_progression_tool
}

def get_tool_count() -> int:
    """Get the number of registered business intelligence tools."""
    return len(BUSINESS_INTELLIGENCE_TOOLS)