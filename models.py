"""
Pydantic models for the Hybrid RAG Business Intelligence Agent.
Input validation models for tool parameters and optional output validation.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime

# Input validation models for tool parameters

class MarketIntelligenceQuery(BaseModel):
    """Parameters for market intelligence search."""
    query: str = Field(..., description="Search query for market intelligence", min_length=1, max_length=500)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    max_results: int = Field(default=10, description="Maximum number of results", ge=1, le=50)
    similarity_threshold: float = Field(default=0.7, description="Minimum cosine similarity score", ge=0.0, le=1.0)

class NetworkConnectionQuery(BaseModel):
    """Parameters for network connection discovery."""
    prospect_email: str = Field(..., description="Target prospect identifier", min_length=1)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    max_depth: int = Field(default=3, description="Maximum relationship traversal depth", ge=1, le=5)
    connection_types: List[str] = Field(
        default=["colleague", "alumni", "mutual_connection"],
        description="Relationship types to search"
    )

class IndustryContextQuery(BaseModel):
    """Parameters for industry context search."""
    industry_query: str = Field(..., description="Industry context search query", min_length=1, max_length=500)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    search_mode: Literal["hybrid", "vector", "keyword"] = Field(default="hybrid", description="Search strategy")
    max_results: int = Field(default=15, description="Maximum results per strategy", ge=1, le=50)

class ComprehensiveIntelligenceQuery(BaseModel):
    """Parameters for comprehensive intelligence analysis."""
    prospect_email: str = Field(..., description="Target prospect identifier", min_length=1)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    analysis_depth: Literal["basic", "detailed", "comprehensive"] = Field(
        default="detailed", 
        description="Analysis level"
    )
    include_sections: List[str] = Field(
        default=["market", "network", "career", "industry"],
        description="Intelligence sections to include"
    )

class ProspectProfileQuery(BaseModel):
    """Parameters for prospect profile retrieval."""
    prospect_email: str = Field(..., description="Prospect identifier", min_length=1)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    include_history: bool = Field(default=True, description="Include employment history")
    include_enrichments: bool = Field(default=True, description="Include third-party data")

class ProspectListQuery(BaseModel):
    """Parameters for prospect listing."""
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    filters: Dict[str, Any] = Field(default_factory=dict, description="Additional prospect filters")
    limit: int = Field(default=50, description="Maximum number of prospects", ge=1, le=200)
    sort_by: str = Field(default="last_updated", description="Sorting criteria")

class WarmIntroductionQuery(BaseModel):
    """Parameters for warm introduction path discovery."""
    from_person: str = Field(..., description="Source person (usually client contact)", min_length=1)
    to_prospect: str = Field(..., description="Target prospect email", min_length=1)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    max_hops: int = Field(default=4, description="Maximum path length", ge=1, le=6)

class CareerProgressionQuery(BaseModel):
    """Parameters for career progression analysis."""
    prospect_email: str = Field(..., description="Target prospect identifier", min_length=1)
    client_segment_id: str = Field(..., description="Client isolation identifier", min_length=1)
    time_window: int = Field(default=24, description="Analysis window in months", ge=6, le=120)
    include_predictions: bool = Field(default=True, description="Include career trajectory predictions")

# Standardized response models (optional - only use if business logic requires validation)

class OperationResult(BaseModel):
    """Base response model for all tool operations."""
    success: bool = Field(..., description="Operation success status")
    error: Optional[str] = Field(None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Operation metadata")

class MarketIntelligenceResult(OperationResult):
    """Response model for market intelligence search."""
    results: List[Dict[str, Any]] = Field(default_factory=list, description="Market intelligence documents")
    query_metadata: Dict[str, Any] = Field(default_factory=dict, description="Search metadata")

class NetworkConnectionResult(OperationResult):
    """Response model for network connection discovery."""
    connections: List[Dict[str, Any]] = Field(default_factory=list, description="Warm introduction paths")
    graph_data: Dict[str, Any] = Field(default_factory=dict, description="Network visualization data")

class IndustryContextResult(OperationResult):
    """Response model for industry context search."""
    industry_insights: List[Dict[str, Any]] = Field(default_factory=list, description="Combined search results")
    search_strategy: str = Field(..., description="Actual strategy used")

class ComprehensiveIntelligenceResult(OperationResult):
    """Response model for comprehensive intelligence analysis."""
    intelligence_summary: Dict[str, Any] = Field(default_factory=dict, description="Unified intelligence data")
    individual_results: Dict[str, Any] = Field(default_factory=dict, description="Results from each tool")
    confidence_scores: Dict[str, float] = Field(default_factory=dict, description="Reliability metrics")

class ProspectProfileResult(OperationResult):
    """Response model for prospect profile retrieval."""
    profile_data: Dict[str, Any] = Field(default_factory=dict, description="Complete prospect profile")
    employment_history: List[Dict[str, Any]] = Field(default_factory=list, description="Career progression")
    enrichment_data: Dict[str, Any] = Field(default_factory=dict, description="External intelligence")

class ProspectListResult(OperationResult):
    """Response model for prospect listing."""
    prospects: List[Dict[str, Any]] = Field(default_factory=list, description="Filtered prospect list")
    total_count: int = Field(default=0, description="Total available prospects")
    filter_summary: Dict[str, Any] = Field(default_factory=dict, description="Applied filters")

class WarmIntroductionResult(OperationResult):
    """Response model for warm introduction paths."""
    introduction_paths: List[Dict[str, Any]] = Field(default_factory=list, description="Connection paths")
    path_strengths: List[float] = Field(default_factory=list, description="Connection strength scores")
    recommended_path: Dict[str, Any] = Field(default_factory=dict, description="Best introduction route")

class CareerProgressionResult(OperationResult):
    """Response model for career progression analysis."""
    career_timeline: List[Dict[str, Any]] = Field(default_factory=list, description="Chronological career data")
    progression_analysis: Dict[str, Any] = Field(default_factory=dict, description="Career pattern insights")
    timing_opportunities: List[Dict[str, Any]] = Field(default_factory=list, description="Engagement timing")
    predictions: Dict[str, Any] = Field(default_factory=dict, description="Future career trajectory")

# Error handling models

class ToolErrorResponse(BaseModel):
    """Standardized error response model."""
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    error_type: str = Field(..., description="Error type classification")
    context: str = Field(..., description="Error context information")
    partial_data: Optional[Any] = Field(None, description="Partial data if available")
    suggestions: List[str] = Field(default_factory=list, description="Suggested remediation steps")

# Client isolation validation

class ClientContextValidator(BaseModel):
    """Validator for client isolation requirements."""
    client_segment_id: str = Field(..., description="Client segment identifier", min_length=1)
    
    @validator('client_segment_id')
    def validate_client_segment_id(cls, v):
        """Validate client_segment_id format and content."""
        if not v or not isinstance(v, str):
            raise ValueError('client_segment_id must be a non-empty string')
        if len(v.strip()) == 0:
            raise ValueError('client_segment_id cannot be empty or whitespace')
        return v.strip()

# Utility functions for error handling

def create_error_response(
    error: Exception, 
    context: str, 
    partial_data: Any = None,
    suggestions: List[str] = None
) -> Dict[str, Any]:
    """Create standardized error response."""
    return {
        "success": False,
        "error": str(error),
        "error_type": type(error).__name__,
        "context": context,
        "partial_data": partial_data,
        "suggestions": suggestions or []
    }

def create_success_response(data: Dict[str, Any], metadata: Dict[str, Any] = None) -> Dict[str, Any]:
    """Create standardized success response."""
    response = {
        "success": True,
        "error": None,
        **data
    }
    if metadata:
        response["metadata"] = metadata
    return response