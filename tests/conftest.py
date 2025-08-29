"""
Test configuration for the Hybrid RAG Business Intelligence Agent test suite.
Provides fixtures, test data, and configuration for comprehensive testing.
"""

import pytest
import asyncio
from typing import Dict, Any, List, Optional
from unittest.mock import Mock, AsyncMock, patch

from pydantic_ai.models.test import TestModel
from pydantic_ai.models.function import FunctionModel

from ..dependencies import BusinessIntelligenceDependencies
from ..settings import Settings
from ..agent import business_intelligence_agent


# Test configuration
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# Agent fixtures
@pytest.fixture
def test_model():
    """Create TestModel for agent testing."""
    return TestModel()


@pytest.fixture
def test_agent(test_model):
    """Create agent with TestModel override."""
    return business_intelligence_agent.override(model=test_model)


@pytest.fixture
def function_model_basic():
    """Create basic FunctionModel for custom behavior testing."""
    async def basic_function(messages, tools):
        return "Basic test response"
    
    return FunctionModel(basic_function)


@pytest.fixture
def function_agent_basic(function_model_basic):
    """Create agent with basic FunctionModel."""
    return business_intelligence_agent.override(model=function_model_basic)


# Dependencies fixtures
@pytest.fixture
def test_settings():
    """Create mock settings for testing."""
    settings = Mock(spec=Settings)
    settings.database_url = "postgresql://test:test@localhost:5432/test_db"
    settings.supabase_url = "https://test.supabase.co"
    settings.supabase_key = "test_supabase_key"
    settings.neo4j_uri = "neo4j://localhost:7687"
    settings.neo4j_user = "neo4j"
    settings.neo4j_password = "test_neo4j_password"
    settings.llm_provider = "openai"
    settings.llm_api_key = "test_openai_key"
    settings.llm_model = "gpt-4o"
    settings.llm_base_url = "https://api.openai.com/v1"
    settings.max_retries = 3
    settings.timeout_seconds = 30
    settings.debug = True
    return settings


@pytest.fixture
def test_dependencies():
    """Create mock dependencies for testing."""
    return BusinessIntelligenceDependencies(
        client_segment_id="test_client_123",
        session_id="test_session_456",
        user_id="test_user_789",
        debug=True
    )


@pytest.fixture
def test_dependencies_with_connections():
    """Create dependencies with mocked database connections."""
    deps = BusinessIntelligenceDependencies(
        client_segment_id="test_client_123",
        session_id="test_session_456",
        debug=True
    )
    
    # Mock database connections
    deps.db_pool = AsyncMock()
    deps.supabase_client = Mock()
    deps.graph_client = AsyncMock()
    
    return deps


# Test data fixtures
@pytest.fixture
def sample_market_intelligence_data():
    """Sample market intelligence data for testing."""
    return [
        {
            "content": "AI market is experiencing rapid growth with 40% YoY increase",
            "metadata": {
                "source": "market_report_2024",
                "client_segment_id": "test_client_123",
                "category": "technology_trends"
            },
            "similarity": 0.85
        },
        {
            "content": "Enterprise adoption of AI solutions reaching critical mass",
            "metadata": {
                "source": "industry_analysis",
                "client_segment_id": "test_client_123",
                "category": "enterprise_ai"
            },
            "similarity": 0.78
        }
    ]


@pytest.fixture
def sample_prospect_profile():
    """Sample prospect profile data for testing."""
    return {
        "email": "john.smith@techcorp.com",
        "name": "John Smith",
        "title": "Senior Software Engineer",
        "company": "TechCorp Inc",
        "client_segment_id": "test_client_123",
        "employment_history": [
            {
                "role": "Software Engineer",
                "company": "StartupXYZ",
                "start_date": "2020-01-01",
                "end_date": "2022-06-01",
                "duration_months": 29
            },
            {
                "role": "Senior Software Engineer",
                "company": "TechCorp Inc",
                "start_date": "2022-07-01",
                "end_date": None,
                "duration_months": 18,
                "current": True
            }
        ],
        "skills": ["Python", "Machine Learning", "Cloud Architecture"],
        "education": "BS Computer Science",
        "last_updated": "2024-01-15"
    }


@pytest.fixture
def sample_network_connections():
    """Sample network connection data for testing."""
    return [
        {
            "path": ["client.contact@company.com", "mutual.friend@network.com", "john.smith@techcorp.com"],
            "strength": 0.8,
            "relationship_types": ["colleague", "mutual_connection"],
            "hops": 2,
            "introduction_quality": "high",
            "shared_experiences": ["worked_together", "same_university"]
        },
        {
            "path": ["client.contact@company.com", "industry.leader@firm.com", "john.smith@techcorp.com"],
            "strength": 0.6,
            "relationship_types": ["industry_contact", "professional"],
            "hops": 2,
            "introduction_quality": "medium",
            "shared_experiences": ["conference_speakers", "same_industry"]
        }
    ]


@pytest.fixture
def sample_career_progression():
    """Sample career progression data for testing."""
    return {
        "career_timeline": [
            {
                "position": "Junior Developer",
                "company": "FirstJob Inc",
                "start_date": "2018-06-01",
                "end_date": "2020-01-01",
                "event_time": "2018-06-01",
                "ingestion_time": "2018-06-15",
                "promotion": False,
                "tenure_months": 19
            },
            {
                "position": "Software Engineer",
                "company": "StartupXYZ",
                "start_date": "2020-01-01",
                "end_date": "2022-06-01",
                "event_time": "2020-01-01",
                "ingestion_time": "2020-01-10",
                "promotion": True,
                "tenure_months": 29
            },
            {
                "position": "Senior Software Engineer",
                "company": "TechCorp Inc",
                "start_date": "2022-07-01",
                "end_date": None,
                "event_time": "2022-07-01",
                "ingestion_time": "2022-07-15",
                "promotion": True,
                "tenure_months": 18,
                "current": True
            }
        ],
        "progression_analysis": {
            "total_positions": 3,
            "average_tenure_months": 22,
            "career_trajectory": "ascending",
            "promotion_frequency": "every_24_months",
            "last_promotion": "2022-07-01",
            "next_likely_move": "2024-07-01"
        },
        "timing_opportunities": [
            {
                "opportunity": "Recent promotion - establish relationship during success period",
                "timing": "immediate",
                "confidence": 0.9,
                "reasoning": "18 months in current role, typically stable"
            },
            {
                "opportunity": "Likely next career move in 6-12 months",
                "timing": "future",
                "confidence": 0.7,
                "reasoning": "Pattern suggests 24-month tenure, approaching timeframe"
            }
        ]
    }


# Mock fixtures for external services
@pytest.fixture
def mock_openai_embedding():
    """Mock OpenAI embedding response."""
    return [0.1] * 1536  # text-embedding-3-small dimensions


@pytest.fixture
def mock_database_pool():
    """Mock PostgreSQL connection pool."""
    pool = AsyncMock()
    connection = AsyncMock()
    pool.acquire.return_value.__aenter__.return_value = connection
    return pool, connection


@pytest.fixture
def mock_supabase_client():
    """Mock Supabase client."""
    client = Mock()
    
    # Mock table operations
    table_mock = Mock()
    client.table.return_value = table_mock
    
    # Mock query chain
    table_mock.select.return_value = table_mock
    table_mock.eq.return_value = table_mock
    table_mock.single.return_value = table_mock
    
    return client


@pytest.fixture
def mock_graphiti_client():
    """Mock Graphiti client."""
    client = AsyncMock()
    client.search = AsyncMock()
    client.close = AsyncMock()
    return client


# Function model factories for complex testing scenarios
@pytest.fixture
def create_tool_calling_function():
    """Factory for creating function models that call specific tools."""
    def _create_function(tool_name: str, tool_params: Dict[str, Any]):
        async def tool_calling_function(messages, tools):
            return {tool_name: tool_params}
        
        return FunctionModel(tool_calling_function)
    
    return _create_function


@pytest.fixture
def create_multi_step_function():
    """Factory for creating function models with multi-step workflows."""
    def _create_function(steps: List[str]):
        call_count = 0
        
        async def multi_step_function(messages, tools):
            nonlocal call_count
            call_count += 1
            
            if call_count <= len(steps):
                return steps[call_count - 1]
            else:
                return "Workflow complete"
        
        return FunctionModel(multi_step_function)
    
    return _create_function


# Performance testing fixtures
@pytest.fixture
def performance_timer():
    """Timer fixture for performance testing."""
    import time
    
    class Timer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
        
        def stop(self):
            self.end_time = time.time()
        
        @property
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return Timer()


# Test environment configuration
@pytest.fixture(autouse=True)
def mock_environment_variables():
    """Mock environment variables for testing."""
    env_vars = {
        "LLM_API_KEY": "test_openai_key",
        "DATABASE_URL": "postgresql://test:test@localhost:5432/test_db",
        "SUPABASE_URL": "https://test.supabase.co",
        "SUPABASE_KEY": "test_supabase_key",
        "NEO4J_URI": "neo4j://localhost:7687",
        "NEO4J_PASSWORD": "test_neo4j_password",
        "NEO4J_USER": "neo4j"
    }
    
    with patch.dict("os.environ", env_vars):
        yield


# Error simulation fixtures
@pytest.fixture
def database_error_simulator():
    """Fixture for simulating database errors."""
    class ErrorSimulator:
        @staticmethod
        def postgresql_connection_error():
            return Exception("PostgreSQL connection failed")
        
        @staticmethod
        def supabase_api_error():
            return Exception("Supabase API error")
        
        @staticmethod
        def neo4j_connection_error():
            return Exception("Neo4j connection failed")
        
        @staticmethod
        def timeout_error():
            return asyncio.TimeoutError("Operation timed out")
    
    return ErrorSimulator()


# Client isolation testing fixtures
@pytest.fixture(params=["client_a_123", "client_b_456", "client_c_789"])
def different_clients(request):
    """Parameterized fixture for testing multiple client scenarios."""
    return request.param


@pytest.fixture
def cross_client_data():
    """Data from different clients for testing isolation."""
    return {
        "client_a_123": {
            "prospects": ["user1@a.com", "user2@a.com"],
            "documents": ["doc_a_1", "doc_a_2"]
        },
        "client_b_456": {
            "prospects": ["user1@b.com", "user2@b.com"],
            "documents": ["doc_b_1", "doc_b_2"]
        },
        "client_c_789": {
            "prospects": ["user1@c.com", "user2@c.com"],
            "documents": ["doc_c_1", "doc_c_2"]
        }
    }


# Validation fixtures
@pytest.fixture
def validation_checklist():
    """Checklist for PRP validation requirements."""
    return {
        "success_criteria": {
            "vector_graph_hybrid_integration": False,
            "eight_tools_functional": False,
            "client_isolation_maintained": False,
            "comprehensive_test_coverage": False,
            "security_measures_implemented": False,
            "performance_requirements_met": False
        },
        "validation_gates": {
            "foundation_structure": False,
            "agent_tool_registration": False,
            "multi_database_integration": False,
            "testmodel_integration": False,
            "functionmodel_integration": False,
            "error_handling_patterns": False,
            "client_isolation_enforcement": False
        }
    }


# Cleanup fixtures
@pytest.fixture(autouse=True)
async def cleanup_test_data():
    """Automatically cleanup test data after each test."""
    yield
    
    # Cleanup logic could go here if needed
    # For now, just ensure no lingering state
    pass


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test requiring database connections"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as performance test with timing requirements"
    )
    config.addinivalue_line(
        "markers", "security: mark test as security-related test for client isolation"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on test names."""
    for item in items:
        # Add integration marker for integration tests
        if "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Add performance marker for performance tests
        if "performance" in item.nodeid:
            item.add_marker(pytest.mark.performance)
        
        # Add security marker for security tests
        if "security" in item.nodeid or "client_isolation" in item.nodeid:
            item.add_marker(pytest.mark.security)
        
        # Add slow marker for potentially slow tests
        if any(keyword in item.nodeid for keyword in ["comprehensive", "multi_database", "concurrent"]):
            item.add_marker(pytest.mark.slow)