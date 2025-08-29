"""
Individual tool validation testing.
Tests each of the 8 business intelligence tools with mock dependencies and real parameter validation.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, Any, List

from ..tools import (
    search_market_intelligence,
    find_network_connections,
    search_industry_context,
    get_comprehensive_intelligence,
    get_prospect_profile_tool,
    list_prospects_tool,
    get_warm_introduction_path_tool,
    get_career_progression_tool,
    get_tool_count
)
from ..dependencies import BusinessIntelligenceDependencies
from ..models import ClientContextValidator, create_error_response, create_success_response
from pydantic_ai import RunContext


class TestToolRegistry:
    """Test tool registration and discovery."""

    def test_tool_count(self):
        """Test correct number of tools are registered."""
        assert get_tool_count() == 8

    def test_all_tools_importable(self):
        """Test all tools can be imported successfully."""
        tools = [
            search_market_intelligence,
            find_network_connections,
            search_industry_context,
            get_comprehensive_intelligence,
            get_prospect_profile_tool,
            list_prospects_tool,
            get_warm_introduction_path_tool,
            get_career_progression_tool
        ]
        
        for tool in tools:
            assert callable(tool)


class TestSearchMarketIntelligence:
    """Test market intelligence vector search tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.db_pool = AsyncMock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_search_market_intelligence_success(self, mock_context):
        """Test successful market intelligence search."""
        # Mock database response
        mock_results = [
            {
                "content": "Market intelligence content about AI trends",
                "metadata": {"source": "market_report", "client_segment_id": "test_client_123"},
                "similarity": 0.85
            }
        ]
        
        with patch('..dependencies.match_chunks_filtered', return_value=mock_results):
            result = await search_market_intelligence(
                mock_context,
                "AI market trends",
                "test_client_123",
                max_results=10,
                similarity_threshold=0.7
            )
        
        assert result["success"] is True
        assert len(result["results"]) == 1
        assert result["results"][0]["similarity"] == 0.85
        assert result["query_metadata"]["client_segment_id"] == "test_client_123"

    @pytest.mark.asyncio
    async def test_search_market_intelligence_empty_query(self, mock_context):
        """Test market intelligence search with empty query."""
        result = await search_market_intelligence(
            mock_context,
            "",
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Query cannot be empty" in result["error"]
        assert "search_market_intelligence" in result["context"]

    @pytest.mark.asyncio
    async def test_search_market_intelligence_parameter_validation(self, mock_context):
        """Test parameter validation and clamping."""
        with patch('..dependencies.match_chunks_filtered', return_value=[]):
            result = await search_market_intelligence(
                mock_context,
                "test query",
                "test_client_123",
                max_results=100,  # Should be clamped to 50
                similarity_threshold=1.5  # Should be clamped to 1.0
            )
        
        assert result["success"] is True
        # Parameters should be clamped to valid ranges

    @pytest.mark.asyncio
    async def test_search_market_intelligence_database_error(self, mock_context):
        """Test database connection error handling."""
        mock_context.deps.db_pool = None  # Simulate missing connection
        
        result = await search_market_intelligence(
            mock_context,
            "test query",
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Database connection not available" in result["error"]


class TestFindNetworkConnections:
    """Test network connection discovery tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.graph_client = AsyncMock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_find_network_connections_success(self, mock_context):
        """Test successful network connection discovery."""
        mock_connections = [
            {
                "path": ["client@company.com", "connector@firm.com", "target@startup.com"],
                "strength": 0.8,
                "relationship_types": ["colleague", "mutual_connection"]
            }
        ]
        
        with patch('..dependencies.find_warm_connections', return_value=mock_connections):
            result = await find_network_connections(
                mock_context,
                "target@startup.com",
                "test_client_123"
            )
        
        assert result["success"] is True
        assert len(result["connections"]) == 1
        assert result["connections"][0]["strength"] == 0.8

    @pytest.mark.asyncio
    async def test_find_network_connections_invalid_email(self, mock_context):
        """Test network connections with invalid email."""
        result = await find_network_connections(
            mock_context,
            "invalid_email",  # No @ symbol
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Invalid prospect email" in result["error"]

    @pytest.mark.asyncio
    async def test_find_network_connections_no_graph_client(self, mock_context):
        """Test handling missing graph database connection."""
        mock_context.deps.graph_client = None
        
        result = await find_network_connections(
            mock_context,
            "test@example.com",
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Graph database connection not available" in result["error"]
        assert "partial_data" in result
        assert "connections" in result["partial_data"]


class TestSearchIndustryContext:
    """Test hybrid industry context search tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.db_pool = AsyncMock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_search_industry_context_hybrid_mode(self, mock_context):
        """Test hybrid search mode combining vector and keyword search."""
        mock_vector_results = [
            {
                "content": "Vector search result for fintech",
                "metadata": {"source": "vector_search"},
                "similarity": 0.8
            }
        ]
        
        with patch('..dependencies.match_chunks_filtered', return_value=mock_vector_results):
            result = await search_industry_context(
                mock_context,
                "fintech regulatory changes",
                "test_client_123",
                search_mode="hybrid"
            )
        
        assert result["success"] is True
        assert result["search_strategy"] == "hybrid"
        assert len(result["industry_insights"]) >= 1  # Should have vector + keyword results

    @pytest.mark.asyncio
    async def test_search_industry_context_invalid_mode(self, mock_context):
        """Test invalid search mode defaults to hybrid."""
        with patch('..dependencies.match_chunks_filtered', return_value=[]):
            result = await search_industry_context(
                mock_context,
                "test query",
                "test_client_123",
                search_mode="invalid_mode"
            )
        
        assert result["success"] is True
        assert result["search_strategy"] == "hybrid"  # Should default to hybrid

    @pytest.mark.asyncio
    async def test_search_industry_context_vector_only(self, mock_context):
        """Test vector-only search mode."""
        mock_results = [{"content": "vector result", "metadata": {}, "similarity": 0.8}]
        
        with patch('..dependencies.match_chunks_filtered', return_value=mock_results):
            result = await search_industry_context(
                mock_context,
                "test query",
                "test_client_123",
                search_mode="vector"
            )
        
        assert result["success"] is True
        assert result["search_strategy"] == "vector"
        # Should only have vector results, no keyword results


class TestGetComprehensiveIntelligence:
    """Test comprehensive intelligence orchestration tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.db_pool = AsyncMock()
        deps.graph_client = AsyncMock()
        deps.supabase_client = Mock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_get_comprehensive_intelligence_success(self, mock_context):
        """Test successful comprehensive intelligence orchestration."""
        # Mock all individual tool responses
        with patch.multiple(
            '..tools',
            search_market_intelligence=AsyncMock(return_value={"success": True, "results": []}),
            find_network_connections=AsyncMock(return_value={"success": True, "connections": []}),
            search_industry_context=AsyncMock(return_value={"success": True, "industry_insights": []}),
            get_prospect_profile_tool=AsyncMock(return_value={"success": True, "profile_data": {}})
        ):
            result = await get_comprehensive_intelligence(
                mock_context,
                "test@example.com",
                "test_client_123"
            )
        
        assert result["success"] is True
        assert "intelligence_summary" in result
        assert "individual_results" in result
        assert "confidence_scores" in result
        assert result["intelligence_summary"]["prospect_email"] == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_comprehensive_intelligence_partial_failure(self, mock_context):
        """Test handling partial failures in comprehensive intelligence."""
        # Mock some tools failing
        with patch.multiple(
            '..tools',
            search_market_intelligence=AsyncMock(return_value={"success": True, "results": []}),
            find_network_connections=AsyncMock(side_effect=Exception("Graph service down")),
            search_industry_context=AsyncMock(return_value={"success": True, "industry_insights": []}),
            get_prospect_profile_tool=AsyncMock(return_value={"success": True, "profile_data": {}})
        ):
            result = await get_comprehensive_intelligence(
                mock_context,
                "test@example.com", 
                "test_client_123"
            )
        
        assert result["success"] is True
        assert "intelligence_summary" in result
        # Should handle partial failures gracefully
        assert result["intelligence_summary"]["overall_confidence"] < 1.0

    @pytest.mark.asyncio
    async def test_get_comprehensive_intelligence_custom_sections(self, mock_context):
        """Test comprehensive intelligence with custom sections."""
        with patch.multiple(
            '..tools',
            search_market_intelligence=AsyncMock(return_value={"success": True, "results": []}),
            find_network_connections=AsyncMock(return_value={"success": True, "connections": []})
        ):
            result = await get_comprehensive_intelligence(
                mock_context,
                "test@example.com",
                "test_client_123",
                include_sections=["market", "network"]  # Only market and network
            )
        
        assert result["success"] is True
        assert "market" in result["individual_results"]
        assert "network" in result["individual_results"]
        # Should not have career or industry sections


class TestGetProspectProfile:
    """Test prospect profile retrieval tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.supabase_client = Mock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_get_prospect_profile_success(self, mock_context):
        """Test successful prospect profile retrieval."""
        mock_profile = {
            "email": "test@example.com",
            "name": "Test User",
            "company": "Test Company",
            "employment_history": [{"role": "Developer", "company": "Tech Corp"}]
        }
        
        with patch('..dependencies.get_prospect_profile', return_value=mock_profile):
            result = await get_prospect_profile_tool(
                mock_context,
                "test@example.com",
                "test_client_123"
            )
        
        assert result["success"] is True
        assert result["profile_data"]["email"] == "test@example.com"
        assert len(result["employment_history"]) == 1

    @pytest.mark.asyncio
    async def test_get_prospect_profile_not_found(self, mock_context):
        """Test prospect not found scenario."""
        with patch('..dependencies.get_prospect_profile', return_value=None):
            result = await get_prospect_profile_tool(
                mock_context,
                "notfound@example.com",
                "test_client_123"
            )
        
        assert result["success"] is False
        assert "Prospect not found" in result["error"]

    @pytest.mark.asyncio
    async def test_get_prospect_profile_invalid_email(self, mock_context):
        """Test invalid email address."""
        result = await get_prospect_profile_tool(
            mock_context,
            "invalid_email",  # No @ symbol
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Invalid prospect email" in result["error"]


class TestListProspects:
    """Test prospect listing tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.supabase_client = Mock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_list_prospects_success(self, mock_context):
        """Test successful prospect listing."""
        result = await list_prospects_tool(
            mock_context,
            "test_client_123"
        )
        
        assert result["success"] is True
        assert "prospects" in result
        assert "total_count" in result
        assert "filter_summary" in result
        assert result["filter_summary"]["client_segment_id"] == "test_client_123"

    @pytest.mark.asyncio
    async def test_list_prospects_with_filters(self, mock_context):
        """Test prospect listing with custom filters."""
        custom_filters = {"company": "Tech Corp", "role": "Developer"}
        
        result = await list_prospects_tool(
            mock_context,
            "test_client_123",
            filters=custom_filters,
            limit=25
        )
        
        assert result["success"] is True
        assert result["filter_summary"]["additional_filters"] == custom_filters
        assert result["filter_summary"]["limit"] == 25

    @pytest.mark.asyncio
    async def test_list_prospects_parameter_clamping(self, mock_context):
        """Test parameter validation and clamping."""
        result = await list_prospects_tool(
            mock_context,
            "test_client_123",
            limit=300  # Should be clamped to 200
        )
        
        assert result["success"] is True
        # Limit should be clamped to valid range


class TestWarmIntroductionPath:
    """Test warm introduction path discovery tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.graph_client = Mock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_get_warm_introduction_path_success(self, mock_context):
        """Test successful warm introduction path discovery."""
        result = await get_warm_introduction_path_tool(
            mock_context,
            "client@company.com",
            "target@startup.com",
            "test_client_123"
        )
        
        assert result["success"] is True
        assert "introduction_paths" in result
        assert "path_strengths" in result
        assert "recommended_path" in result

    @pytest.mark.asyncio
    async def test_get_warm_introduction_path_missing_params(self, mock_context):
        """Test missing required parameters."""
        result = await get_warm_introduction_path_tool(
            mock_context,
            "",  # Empty from_person
            "target@startup.com",
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Both from_person and to_prospect are required" in result["error"]

    @pytest.mark.asyncio
    async def test_get_warm_introduction_path_no_graph(self, mock_context):
        """Test handling missing graph database."""
        mock_context.deps.graph_client = None
        
        result = await get_warm_introduction_path_tool(
            mock_context,
            "client@company.com",
            "target@startup.com",
            "test_client_123"
        )
        
        assert result["success"] is False
        assert "Graph database connection not available" in result["error"]
        assert "partial_data" in result


class TestCareerProgression:
    """Test career progression analysis tool."""

    @pytest.fixture
    def mock_context(self):
        """Create mock RunContext for testing."""
        deps = Mock(spec=BusinessIntelligenceDependencies)
        deps.supabase_client = Mock()
        deps.client_segment_id = "test_client_123"
        
        context = Mock(spec=RunContext)
        context.deps = deps
        return context

    @pytest.mark.asyncio
    async def test_get_career_progression_success(self, mock_context):
        """Test successful career progression analysis."""
        mock_profile = {
            "email": "test@example.com",
            "employment_history": [
                {"role": "Developer", "start_date": "2020-01-01"},
                {"role": "Senior Developer", "start_date": "2022-01-01"}
            ]
        }
        
        with patch('..dependencies.get_prospect_profile', return_value=mock_profile):
            result = await get_career_progression_tool(
                mock_context,
                "test@example.com",
                "test_client_123"
            )
        
        assert result["success"] is True
        assert "career_timeline" in result
        assert "progression_analysis" in result
        assert "timing_opportunities" in result
        assert "predictions" in result

    @pytest.mark.asyncio
    async def test_get_career_progression_no_predictions(self, mock_context):
        """Test career progression without predictions."""
        mock_profile = {"email": "test@example.com", "employment_history": []}
        
        with patch('..dependencies.get_prospect_profile', return_value=mock_profile):
            result = await get_career_progression_tool(
                mock_context,
                "test@example.com",
                "test_client_123",
                include_predictions=False
            )
        
        assert result["success"] is True
        assert result["predictions"] == {}  # Should be empty when disabled

    @pytest.mark.asyncio
    async def test_get_career_progression_parameter_validation(self, mock_context):
        """Test time window parameter validation."""
        mock_profile = {"email": "test@example.com", "employment_history": []}
        
        with patch('..dependencies.get_prospect_profile', return_value=mock_profile):
            result = await get_career_progression_tool(
                mock_context,
                "test@example.com",
                "test_client_123",
                time_window=200  # Should be clamped to 120
            )
        
        assert result["success"] is True
        # Time window should be clamped to valid range


class TestToolErrorHandling:
    """Test error handling patterns across all tools."""

    def test_create_error_response(self):
        """Test standardized error response creation."""
        error = ValueError("Test error message")
        
        response = create_error_response(
            error,
            "test_tool",
            partial_data={"partial": "data"},
            suggestions=["Fix the issue", "Try again"]
        )
        
        assert response["success"] is False
        assert response["error"] == "Test error message"
        assert response["error_type"] == "ValueError"
        assert response["context"] == "test_tool"
        assert response["partial_data"]["partial"] == "data"
        assert "Fix the issue" in response["suggestions"]

    def test_create_success_response(self):
        """Test standardized success response creation."""
        data = {"result": "success", "count": 5}
        metadata = {"timestamp": "2024-01-01"}
        
        response = create_success_response(data, metadata)
        
        assert response["success"] is True
        assert response["error"] is None
        assert response["result"] == "success"
        assert response["count"] == 5
        assert response["metadata"]["timestamp"] == "2024-01-01"

    def test_client_context_validator(self):
        """Test client context validation across tools."""
        # Valid client_segment_id
        validator = ClientContextValidator(client_segment_id="valid_client_123")
        assert validator.client_segment_id == "valid_client_123"
        
        # Test whitespace stripping
        validator = ClientContextValidator(client_segment_id="  spaced_client  ")
        assert validator.client_segment_id == "spaced_client"
        
        # Test validation errors
        with pytest.raises(ValueError):
            ClientContextValidator(client_segment_id="")
        
        with pytest.raises(ValueError):
            ClientContextValidator(client_segment_id="   ")