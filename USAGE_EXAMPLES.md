# Hybrid RAG Business Intelligence Agent - Usage Examples

Complete usage examples for the production-ready business intelligence agent.

## 🚀 Quick Start Example

```python
import asyncio
from hybrid_rag_agent import business_intelligence_agent, BusinessIntelligenceDependencies

async def main():
    # Create dependencies with client isolation
    deps = await BusinessIntelligenceDependencies.create(
        client_segment_id="acme_corp_001"
    )
    
    try:
        # Comprehensive intelligence analysis
        result = await business_intelligence_agent.run(
            "Analyze sarah.johnson@techstartup.io for warm introduction opportunities, "
            "career timing insights, and relevant market context for a personalized outreach email",
            deps=deps
        )
        
        print("🎯 Business Intelligence Analysis:")
        print(result.data)
        
    finally:
        # Clean up connections
        await deps.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
```

## 📊 Individual Tool Examples

### 1. Market Intelligence Search

```python
async def market_intelligence_example():
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_123")
    
    result = await business_intelligence_agent.run(
        "Search for market intelligence about AI automation trends in financial services",
        deps=deps
    )
    
    print("Market Intelligence:", result.data)
    await deps.cleanup()
```

### 2. Network Connection Discovery

```python
async def network_connections_example():
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_123")
    
    result = await business_intelligence_agent.run(
        "Find network connections and warm introduction paths to john.smith@fintech.com",
        deps=deps
    )
    
    print("Network Connections:", result.data)
    await deps.cleanup()
```

### 3. Comprehensive Intelligence Orchestration

```python
async def comprehensive_intelligence_example():
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_123")
    
    # Full intelligence analysis combining all sources
    result = await business_intelligence_agent.run(
        "Get comprehensive intelligence on alex.chen@startup.ai including: "
        "1. Career progression and timing opportunities "
        "2. Warm introduction paths through our network "
        "3. Relevant market context and industry trends "
        "4. Company intelligence and recent developments",
        deps=deps
    )
    
    print("Comprehensive Intelligence:", result.data)
    await deps.cleanup()
```

## 🎯 Business Use Cases

### Email Personalization Workflow

```python
async def email_personalization_workflow():
    """Complete workflow for creating hyper-personalized email content."""
    
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="sales_team_001")
    
    prospect_email = "target.prospect@company.com"
    
    # Step 1: Get comprehensive intelligence
    intelligence = await business_intelligence_agent.run(
        f"Analyze {prospect_email} for comprehensive email personalization including: "
        "career timing, warm introductions, market context, and company intelligence",
        deps=deps
    )
    
    # Step 2: Process intelligence for email crafting
    email_context = await business_intelligence_agent.run(
        f"Based on the intelligence gathered for {prospect_email}, create a structured "
        "summary optimized for email personalization including: "
        "- Most compelling personal connection angle "
        "- Recent career developments to congratulate or reference "
        "- Relevant market trends they would care about "
        "- Warm introduction path if available "
        "- Optimal timing for outreach",
        deps=intelligence  # Reuse the same dependencies
    )
    
    print("📧 Email Personalization Context:")
    print(email_context.data)
    
    await deps.cleanup()

# Run the workflow
asyncio.run(email_personalization_workflow())
```

### Sales Team Prospect Research

```python
async def sales_team_research_workflow():
    """Research workflow for sales teams to qualify prospects."""
    
    deps = await BusinessIntelligenceDependencies.create(client_segment_id="sales_org_002")
    
    # Discover prospects in the pipeline
    prospects = await business_intelligence_agent.run(
        "List prospects in our pipeline with focus on technology sector, "
        "prioritize by recent career transitions and warm connection availability",
        deps=deps
    )
    
    print("🎯 Prioritized Prospects:")
    print(prospects.data)
    
    # Deep dive on high-priority prospect
    priority_prospect = "vp.marketing@growth-stage.com"
    
    detailed_analysis = await business_intelligence_agent.run(
        f"Perform detailed analysis on {priority_prospect}: "
        "1. Career progression analysis with timing opportunities "
        "2. Network analysis for warm introduction paths "
        "3. Company and market intelligence "
        "4. Competitive landscape insights "
        "5. Optimal approach strategy recommendation",
        deps=deps
    )
    
    print(f"📋 Detailed Analysis for {priority_prospect}:")
    print(detailed_analysis.data)
    
    await deps.cleanup()

asyncio.run(sales_team_research_workflow())
```

## 🔧 Advanced Configuration Examples

### Custom Dependencies Setup

```python
async def custom_dependencies_example():
    """Example with custom dependency configuration."""
    
    from hybrid_rag_agent import Settings, load_settings
    
    # Load custom settings
    settings = load_settings()
    
    # Create dependencies with custom configuration
    deps = await BusinessIntelligenceDependencies.create(
        client_segment_id="enterprise_client_001",
        settings=settings,
        session_id="user_session_12345",
        user_id="sales_rep_456",
        debug=True  # Enable debug mode for development
    )
    
    # Enhanced intelligence with custom context
    result = await business_intelligence_agent.run(
        "Get comprehensive intelligence with enhanced context tracking",
        deps=deps
    )
    
    print("Enhanced Intelligence:", result.data)
    await deps.cleanup()
```

### Error Handling and Resilience

```python
async def error_handling_example():
    """Demonstrate robust error handling and partial results."""
    
    deps = await BusinessIntelligenceDependencies.create(
        client_segment_id="resilient_client_001"
    )
    
    try:
        # This query might hit some service failures
        result = await business_intelligence_agent.run(
            "Get intelligence even if some databases are unavailable - "
            "provide partial results with clear indication of what's missing",
            deps=deps
        )
        
        print("Resilient Intelligence Result:")
        print(result.data)
        
        # Check for any partial results or warnings
        if hasattr(result, 'usage') and result.usage:
            print("📊 Request Usage:", result.usage)
            
    except Exception as e:
        print(f"❌ Error occurred: {e}")
        print("🔧 The agent should handle graceful degradation")
        
    finally:
        await deps.cleanup()
```

## 🧪 Testing Examples

### Development Testing with TestModel

```python
async def development_testing_example():
    """Test the agent without making real API calls."""
    
    from pydantic_ai.models.test import TestModel
    
    # Create test dependencies
    test_deps = BusinessIntelligenceDependencies(
        client_segment_id="test_client_001",
        debug=True
    )
    
    # Use TestModel for development validation
    test_model = TestModel(
        call_tools=[
            'search_market_intelligence_tool',
            'find_network_connections_tool',
            'get_prospect_profile_tool'
        ]
    )
    
    # Override the agent model for testing
    with business_intelligence_agent.override(model=test_model):
        result = await business_intelligence_agent.run(
            "Test comprehensive intelligence gathering",
            deps=test_deps
        )
        
        print("🧪 Test Result:", result.data)
        
    # Test dependencies don't need cleanup
```

### Performance Testing

```python
import time
import asyncio

async def performance_testing_example():
    """Test agent performance under different loads."""
    
    deps = await BusinessIntelligenceDependencies.create(
        client_segment_id="performance_test_001"
    )
    
    # Single request performance
    start_time = time.time()
    
    result = await business_intelligence_agent.run(
        "Get comprehensive intelligence for performance testing - "
        "include all analysis layers: market, network, career, industry",
        deps=deps
    )
    
    end_time = time.time()
    response_time = end_time - start_time
    
    print(f"⏱️  Response Time: {response_time:.2f} seconds")
    print(f"✅ Performance Target (<5s): {'PASS' if response_time < 5.0 else 'FAIL'}")
    
    # Concurrent requests performance
    async def concurrent_request(client_id: str):
        deps = await BusinessIntelligenceDependencies.create(
            client_segment_id=f"concurrent_test_{client_id}"
        )
        start = time.time()
        
        result = await business_intelligence_agent.run(
            f"Concurrent intelligence request for client {client_id}",
            deps=deps
        )
        
        await deps.cleanup()
        return time.time() - start
    
    print("\n🔄 Testing Concurrent Requests...")
    concurrent_times = await asyncio.gather(
        concurrent_request("001"),
        concurrent_request("002"), 
        concurrent_request("003"),
        concurrent_request("004"),
        concurrent_request("005")
    )
    
    avg_concurrent_time = sum(concurrent_times) / len(concurrent_times)
    print(f"📊 Average Concurrent Response Time: {avg_concurrent_time:.2f} seconds")
    
    await deps.cleanup()
```

## 🏢 Enterprise Integration Examples

### Multi-Tenant SaaS Integration

```python
class BusinessIntelligenceService:
    """Enterprise service wrapper for multi-tenant usage."""
    
    def __init__(self):
        self.active_connections = {}
    
    async def get_client_intelligence(self, client_segment_id: str, query: str):
        """Get intelligence for a specific client with connection reuse."""
        
        # Reuse existing connection or create new one
        if client_segment_id not in self.active_connections:
            self.active_connections[client_segment_id] = \
                await BusinessIntelligenceDependencies.create(
                    client_segment_id=client_segment_id
                )
        
        deps = self.active_connections[client_segment_id]
        
        # Validate client isolation
        if not deps.validate_client_context():
            raise ValueError(f"Invalid client context for {client_segment_id}")
        
        result = await business_intelligence_agent.run(query, deps=deps)
        return result.data
    
    async def cleanup_client_connection(self, client_segment_id: str):
        """Clean up resources for a specific client."""
        if client_segment_id in self.active_connections:
            await self.active_connections[client_segment_id].cleanup()
            del self.active_connections[client_segment_id]
    
    async def cleanup_all_connections(self):
        """Clean up all client connections."""
        for client_id in list(self.active_connections.keys()):
            await self.cleanup_client_connection(client_id)

# Usage example
async def enterprise_integration_example():
    service = BusinessIntelligenceService()
    
    try:
        # Multiple clients using the same service
        client_a_result = await service.get_client_intelligence(
            "enterprise_client_a", 
            "Analyze prospects in technology sector"
        )
        
        client_b_result = await service.get_client_intelligence(
            "enterprise_client_b",
            "Find warm connections in financial services"
        )
        
        print("Client A Intelligence:", client_a_result)
        print("Client B Intelligence:", client_b_result)
        
    finally:
        await service.cleanup_all_connections()
```

## 📋 Best Practices

### 1. Client Isolation
Always provide a valid `client_segment_id` to ensure data security:

```python
# ✅ Good - specific client ID
deps = await BusinessIntelligenceDependencies.create(
    client_segment_id="acme_corp_sales_team_001"
)

# ❌ Bad - generic or empty client ID
# deps = await BusinessIntelligenceDependencies.create(client_segment_id="")
```

### 2. Resource Management
Always clean up dependencies to prevent resource leaks:

```python
deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_001")
try:
    result = await business_intelligence_agent.run(query, deps=deps)
    return result.data
finally:
    await deps.cleanup()  # ✅ Always cleanup
```

### 3. Error Handling
Handle partial results gracefully when services are unavailable:

```python
result = await business_intelligence_agent.run(
    "Get intelligence with graceful degradation if services are down",
    deps=deps
)

# Agent provides partial results even if some databases fail
if "partial_data" in result.data:
    print("⚠️ Some services unavailable, using partial results")
```

### 4. Performance Optimization
For high-volume usage, consider connection pooling and caching:

```python
# Reuse dependencies for multiple queries within same client context
deps = await BusinessIntelligenceDependencies.create(client_segment_id="client_001")

queries = [
    "Market intelligence query 1",
    "Network analysis query 2", 
    "Career progression query 3"
]

results = []
for query in queries:
    result = await business_intelligence_agent.run(query, deps=deps)
    results.append(result.data)

await deps.cleanup()
```

## 🔍 Monitoring and Debugging

### Enable Debug Mode

```python
# Enable detailed logging for development
deps = await BusinessIntelligenceDependencies.create(
    client_segment_id="debug_client_001",
    debug=True  # Enables detailed operation logging
)

result = await business_intelligence_agent.run(
    "Debug query to trace execution flow",
    deps=deps
)
```

### Agent Information and Validation

```python
from hybrid_rag_agent import get_agent_info, validate_agent_setup

# Get agent capabilities
agent_info = get_agent_info()
print("🤖 Agent Info:", agent_info)

# Validate agent setup
validation = validate_agent_setup()
if validation["valid"]:
    print("✅ Agent setup is valid")
    print(f"Tools available: {validation['agent_info']['tools_count']}")
else:
    print(f"❌ Agent setup issue: {validation['error']}")
```

---

These examples demonstrate the full capabilities of the Hybrid RAG Business Intelligence Agent for production use in enterprise environments with proper security, performance, and reliability considerations.