"""
Hybrid RAG Business Intelligence Agent

A Pydantic AI agent that combines vector search, knowledge graphs, and hybrid search
for hyper-personalized email insights. Integrates PostgreSQL+PGVector, Neo4j+Graphiti,
and Supabase for comprehensive business intelligence.

Key Features:
- Market intelligence analysis via vector search
- Network connection discovery through knowledge graphs  
- Career timing intelligence with bi-temporal tracking
- Hybrid search combining semantic and keyword matching
- Client isolation for multi-tenant security
- Production-ready error handling and monitoring

Usage:
    from hybrid_rag_agent import business_intelligence_agent, BusinessIntelligenceDependencies
    
    # Create dependencies with client isolation
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_123")
    
    # Run comprehensive intelligence analysis
    result = await business_intelligence_agent.run(
        "Analyze john@techcorp.com for warm introduction opportunities and career timing",
        deps=deps
    )
"""

from .agent import business_intelligence_agent, BusinessIntelligenceDependencies, get_agent_info, validate_agent_setup
from .settings import load_settings, Settings
from .providers import get_llm_model, validate_structured_output_support
from .models import (
    MarketIntelligenceQuery,
    NetworkConnectionQuery, 
    IndustryContextQuery,
    ComprehensiveIntelligenceQuery,
    ProspectProfileQuery,
    ProspectListQuery,
    WarmIntroductionQuery,
    CareerProgressionQuery,
    create_error_response,
    create_success_response
)

__version__ = "1.0.0"
__author__ = "Hybrid RAG Agent Development Team"

__all__ = [
    # Main agent and dependencies
    "business_intelligence_agent",
    "BusinessIntelligenceDependencies",
    
    # Configuration
    "load_settings", 
    "Settings",
    "get_llm_model",
    "validate_structured_output_support",
    
    # Validation models
    "MarketIntelligenceQuery",
    "NetworkConnectionQuery",
    "IndustryContextQuery", 
    "ComprehensiveIntelligenceQuery",
    "ProspectProfileQuery",
    "ProspectListQuery",
    "WarmIntroductionQuery", 
    "CareerProgressionQuery",
    
    # Utilities
    "get_agent_info",
    "validate_agent_setup",
    "create_error_response",
    "create_success_response"
]