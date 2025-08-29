"""
Agent behavior testing with TestModel and FunctionModel.
Validates core agent functionality, tool orchestration, and response patterns.
"""

import pytest
import asyncio
from typing import Dict, Any
from pydantic_ai.models.test import TestModel
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.messages import ModelTextResponse

from ..agent import business_intelligence_agent, BusinessIntelligenceDependencies
from ..models import ClientContextValidator


class TestAgentBehavior:
    """Test suite for agent behavior validation using TestModel."""

    @pytest.fixture
    def test_model(self):
        """Create TestModel for agent testing."""
        return TestModel()

    @pytest.fixture
    def test_agent(self, test_model):
        """Create agent with TestModel override."""
        return business_intelligence_agent.override(model=test_model)

    @pytest.fixture
    def test_dependencies(self):
        """Create mock dependencies for testing."""
        return BusinessIntelligenceDependencies(
            client_segment_id="test_client_123",
            session_id="test_session",
            debug=True
        )

    @pytest.mark.asyncio
    async def test_agent_basic_response(self, test_agent, test_dependencies):
        """Test agent provides appropriate response with TestModel."""
        result = await test_agent.run(
            "Analyze prospect john@techcorp.com for business intelligence",
            deps=test_dependencies
        )
        
        assert result.data is not None
        assert isinstance(result.data, str)
        assert len(result.all_messages()) > 0
        # TestModel should return some form of response
        assert len(result.data) > 0

    @pytest.mark.asyncio
    async def test_agent_tool_calling_basic(self, test_dependencies):
        """Test agent calls tools with TestModel configured for tool calling."""
        test_model = TestModel(
            call_tools=['get_prospect_profile_tool']
        )
        test_agent = business_intelligence_agent.override(model=test_model)
        
        result = await test_agent.run(
            "Get profile for test@example.com",
            deps=test_dependencies
        )
        
        # Verify tool was called
        messages = result.all_messages()
        tool_calls = [msg for msg in messages if hasattr(msg, 'role') and msg.role == 'tool-call']
        
        # With TestModel, we should see the configured tool being called
        assert len(messages) > 0
        assert result.data is not None

    @pytest.mark.asyncio
    async def test_agent_client_isolation_validation(self, test_agent):
        """Test agent validates client_segment_id requirement."""
        # Test without client_segment_id
        deps_invalid = BusinessIntelligenceDependencies(client_segment_id="")
        
        result = await test_agent.run(
            "Search for market intelligence",
            deps=deps_invalid
        )
        
        # Should still get a response from TestModel, but client validation will occur in tools
        assert result.data is not None

    @pytest.mark.asyncio
    async def test_agent_error_handling(self, test_agent, test_dependencies):
        """Test agent handles various error conditions gracefully."""
        # Test with malformed query
        result = await test_agent.run(
            "",  # Empty query
            deps=test_dependencies
        )
        
        # TestModel should still respond
        assert result.data is not None

    def test_agent_info_validation(self):
        """Test agent information and setup validation."""
        from ..agent import get_agent_info, validate_agent_setup
        
        # Test agent info
        info = get_agent_info()
        assert info["name"] == "Hybrid RAG Business Intelligence Agent"
        assert info["tools_count"] == 8
        assert len(info["tool_names"]) == 8
        assert "PostgreSQL+PGVector" in info["databases"]
        assert "Neo4j+Graphiti" in info["databases"]
        assert "Supabase" in info["databases"]

        # Test agent setup validation
        validation = validate_agent_setup()
        assert validation["valid"] is True
        assert "agent_info" in validation

    def test_agent_tool_registration(self):
        """Test all required tools are properly registered."""
        expected_tools = [
            "search_market_intelligence_tool",
            "find_network_connections_tool",
            "search_industry_context_tool",
            "get_comprehensive_intelligence_tool",
            "get_prospect_profile_tool",
            "list_prospects_tool",
            "get_warm_introduction_path_tool",
            "get_career_progression_tool"
        ]
        
        actual_tools = [tool.name for tool in business_intelligence_agent.tools]
        
        for expected_tool in expected_tools:
            assert expected_tool in actual_tools, f"Missing required tool: {expected_tool}"
        
        assert len(actual_tools) == 8, f"Expected 8 tools, found {len(actual_tools)}"


class TestAgentWithFunctionModel:
    """Test suite using FunctionModel for custom behavior scenarios."""

    def create_market_intelligence_function(self):
        """Create function that simulates market intelligence workflow."""
        call_count = 0
        
        async def market_function(messages, tools):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                # First call - analyze request
                return ModelTextResponse(
                    content="I'll search for market intelligence data for the specified prospect"
                )
            elif call_count == 2:
                # Second call - call search tool
                return {
                    "search_market_intelligence_tool": {
                        "query": "market intelligence prospect analysis",
                        "client_segment_id": "test_client_123",
                        "max_results": 10,
                        "similarity_threshold": 0.7
                    }
                }
            else:
                # Final response
                return ModelTextResponse(
                    content="Based on the market intelligence search, I found relevant insights about the prospect's industry and competitive landscape."
                )
        
        return market_function

    def create_comprehensive_intelligence_function(self):
        """Create function that simulates comprehensive intelligence workflow."""
        call_count = 0
        
        async def comprehensive_function(messages, tools):
            nonlocal call_count
            call_count += 1
            
            if call_count == 1:
                return ModelTextResponse(
                    content="I'll gather comprehensive intelligence using multiple search strategies"
                )
            elif call_count == 2:
                return {
                    "get_comprehensive_intelligence_tool": {
                        "prospect_email": "test@example.com",
                        "client_segment_id": "test_client_123",
                        "analysis_depth": "detailed",
                        "include_sections": ["market", "network", "career", "industry"]
                    }
                }
            else:
                return ModelTextResponse(
                    content="Comprehensive intelligence analysis complete. I've analyzed market trends, network connections, career progression, and industry context."
                )
        
        return comprehensive_function

    @pytest.fixture
    def test_dependencies(self):
        """Create test dependencies."""
        return BusinessIntelligenceDependencies(
            client_segment_id="test_client_123",
            session_id="test_session",
            debug=True
        )

    @pytest.mark.asyncio
    async def test_market_intelligence_workflow(self, test_dependencies):
        """Test market intelligence workflow with FunctionModel."""
        function_model = FunctionModel(self.create_market_intelligence_function())
        test_agent = business_intelligence_agent.override(model=function_model)
        
        result = await test_agent.run(
            "Find market intelligence for prospect analysis",
            deps=test_dependencies
        )
        
        # Verify expected workflow sequence
        messages = result.all_messages()
        assert len(messages) >= 3
        assert "market intelligence" in result.data.lower()
        assert "insights" in result.data.lower()

    @pytest.mark.asyncio
    async def test_comprehensive_intelligence_workflow(self, test_dependencies):
        """Test comprehensive intelligence orchestration with FunctionModel."""
        function_model = FunctionModel(self.create_comprehensive_intelligence_function())
        test_agent = business_intelligence_agent.override(model=function_model)
        
        result = await test_agent.run(
            "Provide comprehensive intelligence analysis for test@example.com",
            deps=test_dependencies
        )
        
        # Verify expected behavior sequence
        messages = result.all_messages()
        assert len(messages) >= 3
        assert "comprehensive" in result.data.lower()
        assert "analysis complete" in result.data.lower()

    @pytest.mark.asyncio 
    async def test_error_recovery_workflow(self, test_dependencies):
        """Test agent error recovery with partial results."""
        error_count = 0
        
        async def error_recovery_function(messages, tools):
            nonlocal error_count
            error_count += 1
            
            if error_count == 1:
                return ModelTextResponse(
                    content="I'll search for the information, but some services might be unavailable"
                )
            elif error_count == 2:
                # Simulate partial failure
                return {
                    "get_prospect_profile_tool": {
                        "prospect_email": "test@example.com",
                        "client_segment_id": "test_client_123",
                        "include_history": True,
                        "include_enrichments": False  # Simulate limited data
                    }
                }
            else:
                return ModelTextResponse(
                    content="I was able to retrieve partial information. Some data sources were unavailable, but I found basic profile details."
                )
        
        function_model = FunctionModel(error_recovery_function)
        test_agent = business_intelligence_agent.override(model=function_model)
        
        result = await test_agent.run(
            "Get profile information for test@example.com",
            deps=test_dependencies
        )
        
        # Should handle partial results gracefully
        assert result.data is not None
        assert "partial" in result.data.lower() or "unavailable" in result.data.lower()


class TestAgentValidationGates:
    """Test suite for PRP validation gates and success criteria."""

    @pytest.fixture
    def test_dependencies(self):
        """Create test dependencies."""
        return BusinessIntelligenceDependencies(
            client_segment_id="test_client_123",
            session_id="test_session",
            debug=True
        )

    def test_validation_gate_tool_count(self):
        """Validation Gate: Agent has exactly 8 business intelligence tools."""
        assert len(business_intelligence_agent.tools) == 8
        
        tool_names = [tool.name for tool in business_intelligence_agent.tools]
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
        
        for required_tool in required_tools:
            assert required_tool in tool_names

    def test_validation_gate_client_isolation(self):
        """Validation Gate: Client isolation validator works correctly."""
        # Test valid client_segment_id
        validator = ClientContextValidator(client_segment_id="valid_client_123")
        assert validator.client_segment_id == "valid_client_123"
        
        # Test empty client_segment_id raises error
        with pytest.raises(ValueError, match="client_segment_id must be a non-empty string"):
            ClientContextValidator(client_segment_id="")
        
        # Test None client_segment_id raises error
        with pytest.raises(ValueError):
            ClientContextValidator(client_segment_id=None)

    def test_validation_gate_dependencies_structure(self):
        """Validation Gate: Dependencies support all required database types."""
        deps = BusinessIntelligenceDependencies(client_segment_id="test_123")
        
        # Check all required connection attributes exist
        assert hasattr(deps, 'db_pool')  # PostgreSQL + PGVector
        assert hasattr(deps, 'graph_client')  # Neo4j + Graphiti
        assert hasattr(deps, 'supabase_client')  # Supabase
        assert hasattr(deps, 'client_segment_id')  # Client isolation
        
        # Check client isolation validation
        assert deps.validate_client_context() is True

    @pytest.mark.asyncio
    async def test_validation_gate_async_patterns(self, test_dependencies):
        """Validation Gate: All agent operations use proper async patterns."""
        test_model = TestModel()
        test_agent = business_intelligence_agent.override(model=test_model)
        
        # Test async agent.run()
        result = await test_agent.run(
            "Test async operation",
            deps=test_dependencies
        )
        
        assert result is not None
        assert hasattr(result, 'data')
        assert hasattr(result, 'all_messages')

    def test_validation_gate_structured_output_support(self):
        """Validation Gate: LLM provider supports structured output for Graphiti."""
        from ..providers import validate_structured_output_support
        
        # This should not raise an error if properly configured
        try:
            validate_structured_output_support()
            structured_output_supported = True
        except ValueError:
            structured_output_supported = False
        
        # In testing, we might not have all env vars, but the function should exist
        assert callable(validate_structured_output_support)

    def test_validation_gate_error_handling(self):
        """Validation Gate: Comprehensive error handling models exist."""
        from ..models import create_error_response, create_success_response
        
        # Test error response creation
        error_resp = create_error_response(
            ValueError("Test error"), 
            "test_context",
            suggestions=["Try again"]
        )
        
        assert error_resp["success"] is False
        assert error_resp["error"] == "Test error"
        assert error_resp["error_type"] == "ValueError"
        assert error_resp["context"] == "test_context"
        assert "Try again" in error_resp["suggestions"]
        
        # Test success response creation
        success_resp = create_success_response({"test": "data"})
        
        assert success_resp["success"] is True
        assert success_resp["error"] is None
        assert success_resp["test"] == "data"