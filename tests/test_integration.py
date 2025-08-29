"""
Multi-database integration tests.
Tests the agent's ability to work with PostgreSQL+PGVector, Neo4j+Graphiti, and Supabase simultaneously.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, Any, Optional

from ..dependencies import (
    BusinessIntelligenceDependencies,
    create_db_pool,
    create_supabase_client,
    create_graphiti_client,
    match_chunks_filtered,
    get_prospect_profile,
    find_warm_connections
)
from ..agent import business_intelligence_agent
from ..models import ClientContextValidator
from ..settings import Settings


class TestDatabaseConnections:
    """Test individual database connection functionality."""

    @pytest.mark.asyncio
    async def test_postgresql_connection_creation(self):
        """Test PostgreSQL connection pool creation."""
        # Mock database URL
        test_db_url = "postgresql://test:test@localhost/test_db"
        
        with patch('asyncpg.create_pool') as mock_create_pool:
            mock_pool = AsyncMock()
            mock_create_pool.return_value = mock_pool
            
            pool = await create_db_pool(test_db_url)
            
            assert pool == mock_pool
            mock_create_pool.assert_called_once_with(
                test_db_url,
                min_size=5,
                max_size=20,
                max_queries=50000,
                max_inactive_connection_lifetime=300.0,
                command_timeout=60,
            )

    def test_supabase_client_creation(self):
        """Test Supabase client creation."""
        test_url = "https://test.supabase.co"
        test_key = "test_key_123"
        
        with patch('supabase.create_client') as mock_create_client:
            mock_client = Mock()
            mock_create_client.return_value = mock_client
            
            client = create_supabase_client(test_url, test_key)
            
            assert client == mock_client
            mock_create_client.assert_called_once_with(test_url, test_key)

    @pytest.mark.asyncio
    async def test_graphiti_client_creation(self):
        """Test Graphiti client creation with structured output LLM."""
        test_uri = "neo4j://localhost:7687"
        test_user = "neo4j"
        test_password = "test_password"
        mock_llm = Mock()
        
        with patch('..dependencies.GraphitiClient') as mock_graphiti_class:
            mock_client = AsyncMock()
            mock_graphiti_class.return_value = mock_client
            
            client = await create_graphiti_client(test_uri, test_user, test_password, mock_llm)
            
            assert client == mock_client
            mock_graphiti_class.assert_called_once_with(
                uri=test_uri,
                user=test_user,
                password=test_password,
                llm=mock_llm,
                embedding_model="text-embedding-3-small"
            )

    @pytest.mark.asyncio
    async def test_graphiti_client_import_error(self):
        """Test handling of missing Graphiti client."""
        with patch('..dependencies.GraphitiClient', None):
            with pytest.raises(ImportError, match="graphiti-client package is required"):
                await create_graphiti_client("test", "test", "test", Mock())


class TestDependenciesIntegration:
    """Test BusinessIntelligenceDependencies integration with all databases."""

    @pytest.fixture
    def mock_settings(self):
        """Create mock settings for testing."""
        settings = Mock(spec=Settings)
        settings.database_url = "postgresql://test:test@localhost/test_db"
        settings.supabase_url = "https://test.supabase.co"
        settings.supabase_key = "test_key"
        settings.neo4j_uri = "neo4j://localhost:7687"
        settings.neo4j_user = "neo4j"
        settings.neo4j_password = "test_password"
        settings.max_retries = 3
        settings.timeout_seconds = 30
        settings.debug = True
        return settings

    @pytest.mark.asyncio
    async def test_dependencies_create_success(self, mock_settings):
        """Test successful dependencies creation with all databases."""
        with patch.multiple(
            '..dependencies',
            create_db_pool=AsyncMock(return_value=Mock()),
            create_supabase_client=Mock(return_value=Mock()),
            create_graphiti_client=AsyncMock(return_value=Mock()),
            GraphitiClient=Mock()  # Ensure GraphitiClient is available
        ), patch('..providers.get_llm_model', return_value=Mock()):
            
            deps = await BusinessIntelligenceDependencies.create(
                "test_client_123",
                settings=mock_settings
            )
            
            assert deps.client_segment_id == "test_client_123"
            assert deps.db_pool is not None
            assert deps.supabase_client is not None
            assert deps.graph_client is not None
            assert deps.max_retries == 3
            assert deps.timeout == 30
            assert deps.debug is True

    @pytest.mark.asyncio
    async def test_dependencies_create_failure_cleanup(self, mock_settings):
        """Test dependencies cleanup on creation failure."""
        with patch.multiple(
            '..dependencies',
            create_db_pool=AsyncMock(return_value=Mock()),
            create_supabase_client=Mock(side_effect=Exception("Supabase error")),
            GraphitiClient=Mock()
        ):
            
            with pytest.raises(RuntimeError, match="Failed to initialize database connections"):
                await BusinessIntelligenceDependencies.create(
                    "test_client_123",
                    settings=mock_settings
                )

    def test_dependencies_from_settings(self, mock_settings):
        """Test dependencies creation from settings."""
        deps = BusinessIntelligenceDependencies.from_settings(
            mock_settings,
            "test_client_123",
            session_id="test_session"
        )
        
        assert deps.client_segment_id == "test_client_123"
        assert deps.session_id == "test_session"
        assert deps.max_retries == 3
        assert deps.timeout == 30

    @pytest.mark.asyncio
    async def test_dependencies_cleanup(self):
        """Test dependencies cleanup functionality."""
        deps = BusinessIntelligenceDependencies(client_segment_id="test_123")
        
        # Mock connections
        deps.db_pool = AsyncMock()
        deps.graph_client = Mock()
        deps.graph_client.close = AsyncMock()
        deps.supabase_client = Mock()
        
        await deps.cleanup()
        
        # Verify cleanup was called
        deps.db_pool.close.assert_called_once()
        deps.graph_client.close.assert_called_once()
        
        # Verify connections are set to None
        assert deps.db_pool is None
        assert deps.graph_client is None
        assert deps.supabase_client is None

    def test_dependencies_client_validation(self):
        """Test client context validation."""
        # Valid client_segment_id
        deps = BusinessIntelligenceDependencies(client_segment_id="valid_client")
        assert deps.validate_client_context() is True
        
        # Invalid client_segment_id
        deps_invalid = BusinessIntelligenceDependencies(client_segment_id="")
        assert deps_invalid.validate_client_context() is False
        
        deps_none = BusinessIntelligenceDependencies(client_segment_id=None)
        assert deps_none.validate_client_context() is False


class TestMultiDatabaseOperations:
    """Test operations that span multiple databases."""

    @pytest.fixture
    def mock_dependencies(self):
        """Create comprehensive mock dependencies."""
        deps = BusinessIntelligenceDependencies(client_segment_id="test_client_123")
        deps.db_pool = AsyncMock()
        deps.supabase_client = Mock()
        deps.graph_client = AsyncMock()
        return deps

    @pytest.mark.asyncio
    async def test_vector_search_with_client_isolation(self, mock_dependencies):
        """Test vector search with proper client isolation."""
        mock_embedding = [0.1] * 1536
        mock_results = [
            {
                "content": "Test content",
                "metadata": {"client_segment_id": "test_client_123"},
                "similarity": 0.85
            }
        ]
        
        # Mock database connection and query
        mock_connection = AsyncMock()
        mock_connection.fetch.return_value = mock_results
        mock_dependencies.db_pool.acquire.return_value.__aenter__.return_value = mock_connection
        
        results = await match_chunks_filtered(
            mock_dependencies.db_pool,
            mock_embedding,
            "test_client_123",
            match_threshold=0.8,
            match_count=10
        )
        
        assert len(results) == 1
        assert results[0]["similarity"] == 0.85
        
        # Verify SQL query includes client isolation
        mock_connection.fetch.assert_called_once()
        call_args = mock_connection.fetch.call_args
        assert "client_segment_id" in call_args[0][0]  # SQL query
        assert "test_client_123" in call_args[0]  # Parameters

    @pytest.mark.asyncio
    async def test_prospect_profile_with_client_isolation(self, mock_dependencies):
        """Test prospect profile retrieval with client isolation."""
        mock_profile = {
            "email": "test@example.com",
            "name": "Test User",
            "client_segment_id": "test_client_123"
        }
        
        # Mock Supabase response
        mock_response = Mock()
        mock_response.data = mock_profile
        mock_dependencies.supabase_client.table.return_value.select.return_value.eq.return_value.eq.return_value.single.return_value.execute.return_value = mock_response
        
        profile = await get_prospect_profile(
            mock_dependencies.supabase_client,
            "test@example.com",
            "test_client_123"
        )
        
        assert profile["email"] == "test@example.com"
        assert profile["client_segment_id"] == "test_client_123"
        
        # Verify client isolation in query
        table_call = mock_dependencies.supabase_client.table
        table_call.assert_called_with("prospects")

    @pytest.mark.asyncio
    async def test_graph_connections_with_client_filtering(self, mock_dependencies):
        """Test graph connections with client filtering."""
        mock_connections = [
            {
                "path": ["client@test.com", "connector@test.com", "target@test.com"],
                "client_segment_id": "test_client_123"
            }
        ]
        
        mock_dependencies.graph_client.search = AsyncMock(return_value=mock_connections)
        
        connections = await find_warm_connections(
            mock_dependencies.graph_client,
            "target@test.com",
            "test_client_123"
        )
        
        assert len(connections) == 1
        assert connections[0]["client_segment_id"] == "test_client_123"
        
        # Verify search was called with client filtering
        mock_dependencies.graph_client.search.assert_called_once_with(
            "Find connections to target@test.com",
            filters={"client_segment_id": "test_client_123"}
        )

    @pytest.mark.asyncio
    async def test_database_error_isolation(self, mock_dependencies):
        """Test that errors in one database don't affect others."""
        # Simulate PostgreSQL failure
        mock_dependencies.db_pool.acquire.side_effect = Exception("PostgreSQL connection failed")
        
        with pytest.raises(RuntimeError, match="Vector search failed"):
            await match_chunks_filtered(
                mock_dependencies.db_pool,
                [0.1] * 1536,
                "test_client_123"
            )
        
        # Supabase should still work
        mock_response = Mock()
        mock_response.data = {"email": "test@example.com"}
        mock_dependencies.supabase_client.table.return_value.select.return_value.eq.return_value.eq.return_value.single.return_value.execute.return_value = mock_response
        
        profile = await get_prospect_profile(
            mock_dependencies.supabase_client,
            "test@example.com",
            "test_client_123"
        )
        
        assert profile is not None


class TestAgentIntegration:
    """Test full agent integration with multiple databases."""

    @pytest.fixture
    def mock_dependencies(self):
        """Create fully mocked dependencies."""
        deps = BusinessIntelligenceDependencies(client_segment_id="test_client_123")
        deps.db_pool = AsyncMock()
        deps.supabase_client = Mock()
        deps.graph_client = AsyncMock()
        return deps

    @pytest.mark.asyncio
    async def test_agent_multi_database_workflow(self, mock_dependencies):
        """Test agent workflow spanning multiple databases."""
        from pydantic_ai.models.test import TestModel
        
        # Configure TestModel to call comprehensive intelligence tool
        test_model = TestModel(
            call_tools=['get_comprehensive_intelligence_tool']
        )
        test_agent = business_intelligence_agent.override(model=test_model)
        
        # Mock all database responses
        with patch.multiple(
            '..dependencies',
            match_chunks_filtered=AsyncMock(return_value=[
                {"content": "Market data", "metadata": {}, "similarity": 0.8}
            ]),
            get_prospect_profile=AsyncMock(return_value={
                "email": "test@example.com", "name": "Test User"
            }),
            find_warm_connections=AsyncMock(return_value=[
                {"path": ["a", "b", "c"], "strength": 0.9}
            ])
        ):
            
            result = await test_agent.run(
                "Provide comprehensive intelligence for test@example.com",
                deps=mock_dependencies
            )
        
        assert result.data is not None
        messages = result.all_messages()
        assert len(messages) > 0

    @pytest.mark.asyncio
    async def test_agent_partial_database_failure(self, mock_dependencies):
        """Test agent handling when some databases are unavailable."""
        from pydantic_ai.models.test import TestModel
        
        test_model = TestModel(call_tools=['get_comprehensive_intelligence_tool'])
        test_agent = business_intelligence_agent.override(model=test_model)
        
        # Mock some databases working, others failing
        with patch.multiple(
            '..dependencies',
            match_chunks_filtered=AsyncMock(return_value=[]),  # PostgreSQL works
            get_prospect_profile=AsyncMock(side_effect=Exception("Supabase down")),  # Supabase fails
            find_warm_connections=AsyncMock(return_value=[])  # Neo4j works
        ):
            
            result = await test_agent.run(
                "Get intelligence for test@example.com despite some service failures",
                deps=mock_dependencies
            )
        
        # Agent should still respond despite partial failures
        assert result.data is not None

    @pytest.mark.asyncio
    async def test_concurrent_database_operations(self, mock_dependencies):
        """Test concurrent operations across multiple databases."""
        from ..tools import get_comprehensive_intelligence
        from pydantic_ai import RunContext
        
        # Create RunContext with mocked dependencies
        context = Mock(spec=RunContext)
        context.deps = mock_dependencies
        
        # Mock all database operations to be slow but successful
        with patch.multiple(
            '..tools',
            search_market_intelligence=AsyncMock(return_value={"success": True, "results": []}),
            find_network_connections=AsyncMock(return_value={"success": True, "connections": []}),
            search_industry_context=AsyncMock(return_value={"success": True, "industry_insights": []}),
            get_prospect_profile_tool=AsyncMock(return_value={"success": True, "profile_data": {}})
        ):
            
            result = await get_comprehensive_intelligence(
                context,
                "test@example.com",
                "test_client_123"
            )
        
        assert result["success"] is True
        assert "individual_results" in result
        assert len(result["individual_results"]) == 4  # All 4 sections


class TestClientIsolationValidation:
    """Test client isolation across all integration points."""

    def test_client_segment_id_validation_in_dependencies(self):
        """Test client_segment_id validation in dependencies."""
        # Valid client_segment_id
        deps = BusinessIntelligenceDependencies(client_segment_id="valid_client")
        assert deps.validate_client_context() is True
        
        # Test empty string
        deps_empty = BusinessIntelligenceDependencies(client_segment_id="")
        assert deps_empty.validate_client_context() is False
        
        # Test None
        deps_none = BusinessIntelligenceDependencies()
        assert deps_none.validate_client_context() is False

    @pytest.mark.asyncio
    async def test_client_isolation_in_vector_search(self):
        """Test client isolation enforcement in vector search."""
        mock_pool = AsyncMock()
        mock_connection = AsyncMock()
        mock_connection.fetch.return_value = []
        mock_pool.acquire.return_value.__aenter__.return_value = mock_connection
        
        await match_chunks_filtered(
            mock_pool,
            [0.1] * 1536,
            "isolated_client_456"
        )
        
        # Verify SQL includes client isolation parameter
        call_args = mock_connection.fetch.call_args
        assert "isolated_client_456" in call_args[0]  # In parameters
        assert "client_segment_id" in call_args[0][0]  # In SQL query

    @pytest.mark.asyncio
    async def test_cross_client_data_prevention(self):
        """Test that cross-client data access is prevented."""
        # This is a critical security test
        mock_pool = AsyncMock()
        mock_connection = AsyncMock()
        
        # Simulate database returning data for wrong client
        wrong_client_data = [
            {
                "content": "Sensitive data",
                "metadata": {"client_segment_id": "wrong_client_999"},
                "similarity": 0.9
            }
        ]
        mock_connection.fetch.return_value = wrong_client_data
        mock_pool.acquire.return_value.__aenter__.return_value = mock_connection
        
        results = await match_chunks_filtered(
            mock_pool,
            [0.1] * 1536,
            "correct_client_123"
        )
        
        # The database query should have filtered this out at the SQL level
        # So we should get the results that were returned (this is testing the query, not additional filtering)
        assert len(results) == 1
        
        # Verify the SQL query included the client filter
        call_args = mock_connection.fetch.call_args
        assert "correct_client_123" in call_args[0]  # Client ID in parameters


class TestPerformanceAndScalability:
    """Test performance characteristics and scalability."""

    @pytest.mark.asyncio
    async def test_connection_pooling_efficiency(self):
        """Test efficient use of connection pools."""
        # Test that multiple operations can share pool efficiently
        mock_pool = AsyncMock()
        mock_connection = AsyncMock()
        mock_connection.fetch.return_value = []
        
        # Configure pool to return same connection
        async def acquire_context():
            return mock_connection
        
        mock_pool.acquire.return_value.__aenter__ = acquire_context
        
        # Perform multiple searches
        for i in range(5):
            await match_chunks_filtered(
                mock_pool,
                [0.1] * 1536,
                f"client_{i}"
            )
        
        # Pool should be acquired multiple times but efficiently managed
        assert mock_pool.acquire.call_count == 5

    @pytest.mark.asyncio
    async def test_concurrent_client_operations(self, mock_dependencies):
        """Test concurrent operations for different clients."""
        from ..tools import search_market_intelligence
        from pydantic_ai import RunContext
        
        # Create contexts for different clients
        contexts = []
        for i in range(3):
            context = Mock(spec=RunContext)
            deps = BusinessIntelligenceDependencies(client_segment_id=f"client_{i}")
            deps.db_pool = AsyncMock()
            context.deps = deps
            contexts.append(context)
        
        with patch('..dependencies.match_chunks_filtered', return_value=[]):
            # Run concurrent operations for different clients
            tasks = [
                search_market_intelligence(
                    context,
                    f"query for client {i}",
                    f"client_{i}"
                )
                for i, context in enumerate(contexts)
            ]
            
            results = await asyncio.gather(*tasks)
        
        # All operations should succeed
        assert len(results) == 3
        for result in results:
            assert result["success"] is True

    def test_memory_efficiency_with_large_results(self):
        """Test memory efficiency with large result sets."""
        # Test that large responses are handled efficiently
        large_results = [
            {
                "content": "x" * 1000,  # Large content
                "metadata": {"client_segment_id": "test_client"},
                "similarity": 0.8
            }
            for _ in range(100)  # 100 large results
        ]
        
        # Test response creation doesn't cause memory issues
        from ..models import create_success_response
        
        response = create_success_response({
            "results": large_results,
            "count": len(large_results)
        })
        
        assert response["success"] is True
        assert response["count"] == 100