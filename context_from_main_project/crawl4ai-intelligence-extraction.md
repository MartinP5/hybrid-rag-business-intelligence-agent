# PRP: Crawl4AI Company Intelligence Extraction Service

## Goal
Build an AI-powered company intelligence extraction service that integrates with the existing Kompass Intelligence pipeline to enrich prospect data with 4 key business intelligence fields using Crawl4AI for web scraping and Claude API for structured data extraction.

### Success Criteria
- [ ] Extract 4 intelligence fields: Industry Specialization Profile, Company Heritage, Competitive Positioning Statements, Technology Adoption Profile
- [ ] Process 10,000+ websites with >85% success rate for sites with sufficient content  
- [ ] Integrate seamlessly with existing PipelineOrchestrator after email discovery step
- [ ] Cost efficiency <$0.03 per website using Claude Haiku model
- [ ] Follow EmailDiscoveryService architecture patterns exactly (AsyncPG pools, 3-retry logic, rate limiting)

## Why
- **Business Value**: Enriches prospect data with deep company intelligence for better sales targeting
- **Pipeline Integration**: Extends existing lead enrichment workflow with AI-powered insights 
- **Cost Optimization**: Uses cost-effective web scraping + AI extraction vs expensive data services
- **Quality Intelligence**: Focuses on 4 high-value business intelligence categories for sales teams

## What
Service that crawls company websites using Crawl4AI MCP integration, then extracts structured business intelligence using Claude API with field-specific prompts. Updates prospects table with extracted data and integrates with pipeline orchestrator for batch processing.

## All Needed Context

### Documentation & References
```yaml
# CRITICAL READING - Include in context window
- url: https://docs.crawl4ai.com/assets/llm.txt/txt/config_objects.txt
  why: AsyncWebCrawler patterns, CrawlerRunConfig setup, content processing
  critical: BrowserConfig for downloads, timeout handling, JS execution
  
- file: components/email_discovery_service.py:543-1371
  why: EXACT pattern to follow - AsyncPG pools, 3-retry logic, rate limiting, batch processing
  critical: SimpleRateLimiter pattern, _fetch_prospects_needing_discovery query structure
  
- file: components/pipeline_orchestrator.py:39-465  
  why: Pipeline integration patterns, service initialization, status tracking
  critical: run_*_stage methods, batch_status tracking, database retry patterns
  
- url: https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/code-execution-tool
  why: Claude API structured extraction patterns, cost optimization with Haiku model
  critical: Temperature 0.1 for consistency, max_tokens optimization
  
- file: tests/unit/test_orchestration_core.py
  why: Testing patterns - mock services, pytest fixtures, async test structure
  critical: Mock database pool patterns, service validation testing
```

### Current Codebase Structure (Relevant Parts)
```bash
components/
├── email_discovery_service.py      # EXACT PATTERN TO FOLLOW
├── email_validation_service.py     # Rate limiting patterns
├── pipeline_orchestrator.py        # Integration point AFTER email discovery
├── apollo_importer.py              # Database patterns
└── campaign_config_reader.py       # Service patterns

tests/
├── unit/test_orchestration_core.py # Testing patterns
├── mock_providers/                 # Mock patterns for external APIs
└── integration/                    # Integration test patterns
```

### Required New Files Structure  
```bash
components/
└── company_intelligence_service.py # Main service following EmailDiscoveryService exactly

tests/
├── unit/test_company_intelligence_service.py  # Unit tests with mocks
└── integration/test_intelligence_pipeline.py   # Integration tests
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: EmailDiscoveryService retry pattern - COPY EXACTLY
# 3-retry database logic with exponential backoff for ALL operations
max_retries = 3
retry_delay = 1.0
for attempt in range(max_retries):
    try:
        # operation
        return
    except (asyncpg.PostgresError, asyncpg.InterfaceError) as e:
        if attempt == max_retries - 1:
            self.logger.error(f"Failed after {max_retries} attempts: {e}")
            return
        await asyncio.sleep(retry_delay)
        retry_delay *= 2  # Exponential backoff

# CRITICAL: SimpleRateLimiter pattern - COPY EXACTLY  
self.crawling_limiter = SimpleRateLimiter(5)  # 5 crawl requests per second
await self.crawling_limiter.acquire()

# CRITICAL: Claude API cost optimization
model="claude-3-haiku-20240307"  # Cheapest option
max_tokens=1000  # Sufficient for extraction
temperature=0.1  # Consistent results

# CRITICAL: MCP Client Connection Management (Researched Pattern)
# Use AsyncExitStack and async context managers for resource management
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class Crawl4AIMCPClient:
    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
    
    async def connect_to_server(self):
        # Pattern from modelcontextprotocol.io documentation
        server_params = StdioServerParameters(
            command="python", args=["-m", "crawl4ai.mcp_server"]
        )
        
        try:
            read, write = await self.exit_stack.enter_async_context(
                stdio_client(server_params)
            )
            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read, write)
            )
            await self.session.initialize()
            
            # List available tools
            tools_response = await self.session.list_tools()
            self.available_tools = [tool.name for tool in tools_response.tools]
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to MCP server: {e}")
            return False
    
    async def call_tool_safe(self, tool_name: str, arguments: dict) -> dict:
        """Safe tool calling with comprehensive error handling."""
        if not self.session:
            return {"success": False, "error": "Not connected to MCP server"}
        
        try:
            result = await self.session.call_tool(tool_name, arguments)
            return {
                "success": True,
                "content": result.content,
                "is_error": result.isError
            }
        except Exception as e:
            return {
                "success": False, 
                "error": f"MCP tool call failed: {str(e)}"
            }
    
    async def cleanup(self):
        """Proper resource cleanup."""
        await self.exit_stack.aclose()

# CRITICAL: MCP Integration in Service Class
# Always check connection before tool calls, implement graceful fallbacks
async def crawl_website(self, url: str) -> dict:
    if not await self.crawl4ai_client.connect_to_server():
        return {"success": False, "error": "MCP server unavailable"}
    
    try:
        result = await self.crawl4ai_client.call_tool_safe(
            "crawl_website",
            {"url": url, "config": {"headless": True, "page_timeout": 30000}}
        )
        
        if result["success"] and not result.get("is_error"):
            return {
                "success": True,
                "text": result.get("content", {}).get("text", ""),
                "title": result.get("content", {}).get("title", "")
            }
        else:
            return {"success": False, "error": result.get("error", "Unknown MCP error")}
            
    except Exception as e:
        return {"success": False, "error": f"Crawl operation failed: {str(e)}"}
    finally:
        await self.crawl4ai_client.cleanup()
```

## Implementation Blueprint

### Data Models and Database Schema - 100% COMPLIANCE VERIFIED ✅

**VERIFIED VIA SUPABASE MCP**: All intelligence fields exist in database with correct lowercase naming

```sql
-- ✅ CONFIRMED: enrichments table (table_id: 20305) contains all 4 intelligence fields
-- Column verification via Supabase MCP list_tables():

-- industry_specialization_profile (TEXT, ordinal_position: 5) - EXISTS ✅
-- company_heritage (TEXT, ordinal_position: 6) - EXISTS ✅  
-- competitive_positioning_statements (TEXT, ordinal_position: 7) - EXISTS ✅
-- technology_adoption_profile (TEXT, ordinal_position: 8) - EXISTS ✅
-- prospect_email (VARCHAR, ordinal_position: 4) - FK to prospects.email ✅
```

**Database Integration Pattern** (100% compliant with existing schema):
- **Target Table**: `enrichments` (table_id: 20305) - NOT `prospects` table
- **Operation**: INSERT new records with intelligence data 
- **Foreign Key**: `enrichments.prospect_email` → `prospects.email` (constraint_id: 24032)
- **No Schema Changes**: All required fields already exist with correct naming
- **Status Tracking**: Use `prospects.intelligence_status` field (already exists)

### Implementation Tasks (Expanded for <5 Complexity)

**Task 1: Create Core Service Class Structure**
```yaml
CREATE components/company_intelligence_service.py:
  - MIRROR class structure from: components/email_discovery_service.py:543-580
  - COPY __init__ pattern: db_pool, logger, rate limiters, metrics tracking
  - MODIFY provider clients: Replace email providers with Crawl4AI MCP + Anthropic clients
  - KEEP rate limiter pattern identical: SimpleRateLimiter(5) for crawling, SimpleRateLimiter(10) for AI
```

**Task 2: Implement Database Integration Methods** 
```yaml
MODIFY components/company_intelligence_service.py:
  - FIND pattern in EmailDiscoveryService: _fetch_prospects_needing_discovery method
  - COPY query structure and 3-retry logic EXACTLY 
  - MODIFY query: SELECT prospects WITHOUT existing enrichments records (LEFT JOIN)
  - CREATE _insert_enrichments_data method (INSERT to enrichments table, not UPDATE prospects)
  - TARGET enrichments table with prospect_email foreign key linkage
  - PRESERVE exact retry logic and error handling patterns
```

**Task 3A: Create Basic MCP Client Class Structure**
```yaml
CREATE components/company_intelligence_service.py (MCP client section):
  - COPY imports from Known Gotchas: AsyncExitStack, ClientSession, StdioServerParameters
  - CREATE empty Crawl4AIMCPClient class with __init__ method only
  - ADD instance variables: session, exit_stack, available_tools, logger
  - NO connection logic yet - just class structure
```

**Task 3B: Implement MCP Server Connection Method**
```yaml
MODIFY Crawl4AIMCPClient class:
  - COPY connect_to_server() pseudocode from Task 3 section EXACTLY
  - CREATE StdioServerParameters with command="python", args=["-m", "crawl4ai.mcp_server"]
  - WRAP connection in try/except block returning bool success status
  - TEST connection by calling list_tools() and storing available tools
```

**Task 3C: Add Safe Tool Calling Method**
```yaml
MODIFY Crawl4AIMCPClient class:
  - COPY call_tool_safe() method from Task 3 pseudocode EXACTLY
  - IMPLEMENT session validation before tool calls
  - WRAP tool calls in try/except with standardized error format
  - RETURN consistent format: {"success": bool, "content": dict, "error": str}
```

**Task 3D: Add Resource Cleanup Method**
```yaml
MODIFY Crawl4AIMCPClient class:
  - ADD cleanup() method calling self.exit_stack.aclose()
  - ENSURE cleanup is called in service destructor or context manager
  - TEST cleanup prevents resource leaks during batch processing
```

**Task 4: Implement AI Extraction Methods**
```yaml
INJECT in components/company_intelligence_service.py:
  - CREATE extract_industry_specialization method with field-specific prompt
  - CREATE extract_company_heritage method with field-specific prompt  
  - CREATE extract_competitive_positioning method with field-specific prompt
  - CREATE extract_technology_adoption method (CLIENT offerings only, not internal tech)
  - USE Claude Haiku model, temperature=0.1, max_tokens=1000 for cost optimization
  - IMPLEMENT fallback extraction using keyword patterns
```

**Task 5: Create Batch Processing Engine**
```yaml
MODIFY components/company_intelligence_service.py:
  - FIND pattern: EmailDiscoveryService.process_batch method
  - COPY batch processing structure, metrics tracking, error handling EXACTLY
  - MODIFY processing logic: crawl website -> extract 4 fields -> update database
  - PRESERVE rate limiting, retry logic, cost tracking patterns
  - KEEP same return format for pipeline integration compatibility
```

**Task 6A: Add Intelligence Extraction Stage Method**
```yaml
MODIFY components/pipeline_orchestrator.py:
  - FIND run_email_discovery_stage method (line ~340) 
  - COPY method structure EXACTLY and rename to run_intelligence_extraction_stage
  - CHANGE service initialization: EmailDiscoveryService -> CompanyIntelligenceService  
  - CHANGE method call: process_batch -> process_intelligence_batch
  - KEEP all error handling, logging, and return format identical
```

**Task 6B: Add Service Health Check to Pipeline**
```yaml
MODIFY run_intelligence_extraction_stage method:
  - COPY health validation pattern from run_email_discovery_stage
  - CALL intelligence_service.validate_service_health() before processing
  - RETURN early with error status if health check fails
  - PRESERVE exact error message format from email discovery stage
```

**Task 6C: Integrate Intelligence Step into Full Pipeline**
```yaml
MODIFY run_full_pipeline method in pipeline_orchestrator.py:
  - FIND location after email discovery stage completion
  - INJECT intelligence extraction stage call before email validation
  - COPY error handling pattern: if "error" not in discovery_result
  - UPDATE cost calculation to include intelligence extraction costs
  - PRESERVE existing pipeline flow and error propagation
```

**Task 7: Service Health Validation**
```yaml
INJECT in components/company_intelligence_service.py:
  - CREATE validate_service_health method following EmailDiscoveryService.validate_providers pattern
  - TEST Crawl4AI MCP with httpbin.org/status/200 
  - TEST Claude API with minimal request
  - TEST database connection with SELECT 1
  - RETURN health status dict for orchestrator integration
```

**Task 8: Create Unit Tests**
```yaml
CREATE tests/unit/test_company_intelligence_service.py:
  - MIRROR test structure from: tests/unit/test_orchestration_core.py
  - COPY mock patterns for: database pool, MCP client, Anthropic client
  - CREATE tests for: all 4 extraction methods, batch processing, error handling
  - USE pytest fixtures following existing test patterns
  - MOCK external dependencies to avoid API costs
```

### Per-Task Implementation Guidance

#### Task 1 - Core Service Class Pseudocode
```python
class CompanyIntelligenceService:
    """COPY EmailDiscoveryService architecture exactly."""
    
    def __init__(self, db_pool: asyncpg.Pool):
        # PATTERN: Same initialization as EmailDiscoveryService
        self.db_pool = db_pool
        self.logger = logging.getLogger(f"{__name__}.CompanyIntelligenceService")
        
        # MODIFY: Replace email providers with intelligence clients  
        self.crawl4ai_client = Crawl4AIMCPClient()
        self.anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        
        # COPY: Same rate limiting pattern
        self.crawling_limiter = SimpleRateLimiter(5)  # 5/second like EmailDiscovery
        self.ai_limiter = SimpleRateLimiter(10)  # 10/second like EmailDiscovery
        
        # COPY: Same metrics tracking
        self.total_processed = 0
        self.total_cost = 0.0
```

#### Task 3A-3D - MCP Client Integration Pseudocode
```python
class Crawl4AIMCPClient:
    """MCP client following official Python SDK patterns."""
    
    def __init__(self):
        # PATTERN: Use AsyncExitStack for resource management
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.available_tools = []
        self.logger = logging.getLogger(f"{__name__}.Crawl4AIMCPClient")
    
    async def connect_to_server(self) -> bool:
        """Connect to MCP server with proper resource management."""
        try:
            # PATTERN: StdioServerParameters for server connection
            server_params = StdioServerParameters(
                command="python", args=["-m", "crawl4ai.mcp_server"]
            )
            
            # PATTERN: Context manager for connection lifecycle
            read, write = await self.exit_stack.enter_async_context(
                stdio_client(server_params)
            )
            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read, write)
            )
            await self.session.initialize()
            
            # CRITICAL: List available tools on connection
            tools_response = await self.session.list_tools()
            self.available_tools = [tool.name for tool in tools_response.tools]
            return True
            
        except Exception as e:
            self.logger.error(f"MCP connection failed: {e}")
            return False
    
    async def call_tool_safe(self, tool_name: str, arguments: dict) -> dict:
        """Safe tool calling with comprehensive error handling."""
        if not self.session:
            return {"success": False, "error": "Not connected to MCP server"}
        
        try:
            result = await self.session.call_tool(tool_name, arguments)
            return {
                "success": True,
                "content": result.content,
                "is_error": result.isError
            }
        except Exception as e:
            return {"success": False, "error": f"MCP tool call failed: {str(e)}"}
```

#### Task 4 - AI Extraction Pseudocode
```python
async def extract_industry_specialization(self, content: str) -> str:
    """Extract industry specialization with fallback strategy."""
    # PATTERN: Try AI extraction first, fallback to keywords
    try:
        # CRITICAL: Claude Haiku for cost optimization
        response = await self.anthropic_client.messages.create(
            model="claude-3-haiku-20240307",  # Cost optimization
            max_tokens=1000,  # Sufficient for structured extraction
            temperature=0.1,  # Consistent results
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip() if response.content else "Not found"
    except Exception as e:
        # FALLBACK: Keyword extraction like EmailDiscoveryService fallbacks
        return await self._keyword_extraction_fallback(content, "industry_specialization")
```

#### Task 5 - Batch Processing Pseudocode
```python
async def process_intelligence_batch(self, batch_id: str, limit: int = 100) -> Dict[str, Any]:
    """COPY EmailDiscoveryService.process_batch structure exactly."""
    start_time = time.time()
    
    # COPY: Same prospect fetching with retry logic
    prospects = await self._fetch_prospects_needing_intelligence(batch_id, limit)
    
    # COPY: Same metrics tracking structure
    results = {
        "batch_id": batch_id,
        "total_processed": len(prospects),
        "extracted": 0,
        "failed": 0,
        "total_cost_usd": 0.0,
        "errors": []
    }
    
    # MODIFY: Process intelligence instead of email discovery
    async with aiohttp.ClientSession() as session:
        for prospect in prospects:
            await self.crawling_limiter.acquire()  # Rate limit like EmailDiscovery
            
            intelligence_result = await self._extract_company_intelligence(session, prospect)
            # ... handle results like EmailDiscoveryService
```

### Integration Points
```yaml
DATABASE:
  - migration: "Add 4 intelligence fields + status tracking to prospects table"
  - indexes: "Create indexes for intelligence_extraction_status + batch queries"
  
PIPELINE:
  - integration_point: "After email discovery, before email validation"
  - method: "Add run_intelligence_extraction_stage to PipelineOrchestrator"
  - pattern: "Mirror run_email_discovery_stage method exactly"
  
CONFIG:  
  - environment: "ANTHROPIC_API_KEY for Claude API access"
  - settings: "Intelligence batch size, rate limits, cost thresholds"
```

## Validation Loop

### Level 1: Syntax & Dependencies
```bash
# Install required dependencies first  
pip install mcp  # Official MCP Python SDK for client integration
# anthropic==0.25.0 already in requirements.txt ✅
# Crawl4AI MCP server should already be configured from existing setup

# CRITICAL: Using direct Claude API (anthropic==0.25.0), NOT PydanticAI
# Current codebase uses standard Anthropic client, not PydanticAI framework

# Fix syntax and imports
ruff check components/company_intelligence_service.py --fix
mypy components/company_intelligence_service.py

# Expected: No errors. If errors about MCP imports, check MCP server connection.
```

### Level 2: Unit Tests with Mocks
```python
# CREATE test_company_intelligence_service.py following existing patterns
def test_industry_specialization_extraction(service, mock_anthropic):
    """Test industry specialization extraction with known content."""
    test_content = "We specialize in financial services software for banks..."
    mock_anthropic.messages.create.return_value = Mock(
        content=[Mock(text="Financial services software specialization")]
    )
    
    result = await service.extract_industry_specialization(test_content)
    assert "financial services" in result.lower()
    assert result != "Not found"

def test_batch_processing_error_handling(service, mock_db_pool):
    """Test batch processing handles database errors gracefully."""
    # Copy error handling test patterns from EmailDiscoveryService tests
    mock_db_pool.fetch.side_effect = asyncpg.PostgresError("Connection failed")
    
    result = await service.process_intelligence_batch("batch123")
    assert result["total_processed"] == 0
    assert result["failed"] >= 0  # Should handle gracefully
```

```bash
# Run unit tests with mocks (no external API calls)
pytest tests/unit/test_company_intelligence_service.py -v
# Expected: All tests pass. If failing, check mock setup matches existing patterns.
```

### Level 3: Integration Test with MCP
```bash
# Test MCP client integration
python -c "
from components.company_intelligence_service import Crawl4AIMCPClient
import asyncio

async def test_mcp():
    client = Crawl4AIMCPClient()
    result = await client.crawl_website('https://httpbin.org/html')
    print('MCP Success:', result.get('success'))
    print('Content Length:', len(result.get('text', '')))

asyncio.run(test_mcp())
"

# Expected: MCP Success: True, Content Length: >0
# If failing: Check MCP server status with existing tools
```

### Level 4: Service Health Validation  
```bash
# Test service health validation
python -c "
from components.company_intelligence_service import CompanyIntelligenceService
from your_db_setup import get_db_pool  # Use existing DB setup
import asyncio

async def test_health():
    db_pool = await get_db_pool()
    service = CompanyIntelligenceService(db_pool)
    health = await service.validate_service_health()
    print('Service Health:', health)
    for component, status in health.get('components', {}).items():
        print(f'  {component}: {status}')

asyncio.run(test_health())
"

# Expected: All components healthy
# If failing: Check individual component configurations
```

### Level 5: Pipeline Integration Test
```bash  
# Test pipeline orchestrator integration
python -c "
from components.pipeline_orchestrator import PipelineOrchestrator
from your_db_setup import get_db_pool
import asyncio

async def test_pipeline():
    db_pool = await get_db_pool()
    orchestrator = PipelineOrchestrator(db_pool)
    
    # Test intelligence extraction stage
    result = await orchestrator.run_intelligence_extraction_stage('test_batch_id')
    print('Pipeline Result:', result)

asyncio.run(test_pipeline())
"

# Expected: {'step': 'intelligence_extraction', 'status': 'completed/partial', ...}
# If failing: Check database has prospects with proper status for testing
```

## Expanded Task Complexity Analysis

### **All Tasks Now ≤ 4.5 Complexity**

**🟢 VERY LOW COMPLEXITY (1-2 points)** - *Direct copy operations*
- **Task 1**: Core Service Class - Copy EmailDiscoveryService __init__ pattern
- **Task 2**: Database Integration - Copy exact query patterns and retry logic
- **Task 3A**: MCP Class Structure - Create empty class with instance variables
- **Task 7**: Service Health Validation - Copy validate_providers pattern

**🟡 LOW-MEDIUM COMPLEXITY (3-4 points)** - *Copy and modify patterns*
- **Task 3B**: MCP Connection - Copy pseudocode exactly with try/except
- **Task 3C**: Safe Tool Calling - Copy method from pseudocode section
- **Task 3D**: Resource Cleanup - Simple cleanup() method implementation
- **Task 4**: AI Extraction Methods - Straightforward Claude API with prompts
- **Task 5**: Batch Processing - Copy process_batch, modify processing logic
- **Task 6A**: Pipeline Stage Method - Copy run_email_discovery_stage exactly
- **Task 6B**: Health Check Integration - Copy health validation pattern
- **Task 6C**: Full Pipeline Integration - Insert stage call with error handling
- **Task 8**: Unit Tests - Copy test structure, mock dependencies

### **Complexity Reduction Results**

**Before Expansion:**
- 2 High Complexity Tasks (8 points each) = 16 points
- Average complexity: 6.5/10

**After Expansion:**
- 0 High Complexity Tasks (>5 points)
- 4 Very Low Tasks (1.5 avg) = 6 points
- 9 Low-Medium Tasks (3.5 avg) = 31.5 points
- **Total: 37.5 points ÷ 13 tasks = 2.9 average complexity**

### **Risk Mitigation**

**🔴 Original High Risks → 🟡 Medium Risks:**
- **MCP Integration**: Now broken into 4 simple steps (3A-3D)
- **Pipeline Integration**: Now 3 focused tasks (6A-6C) copying existing patterns

**🟢 New Low Risks:**
- Each task now has clear "COPY exactly" or "MODIFY minimally" instructions
- Maximum task complexity reduced from 8 to 4 points
- Clear dependency chain with validation at each step

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/unit/test_company_intelligence_service.py -v`
- [ ] No linting errors: `ruff check components/company_intelligence_service.py`
- [ ] No type errors: `mypy components/company_intelligence_service.py`  
- [ ] MCP client connects successfully to Crawl4AI server
- [ ] Claude API calls work with test content (check API key)
- [ ] Database schema migration applied successfully
- [ ] Pipeline orchestrator integration works with test batch
- [ ] Service health validation passes for all components
- [ ] Batch processing handles errors gracefully (test with invalid URLs)
- [ ] Cost tracking works (monitor total_cost_usd in batch results)
- [ ] Rate limiting prevents API overload (check timing between requests)

## Anti-Patterns to Avoid
- ❌ Don't create new retry logic - copy EmailDiscoveryService patterns exactly
- ❌ Don't skip rate limiting - APIs will throttle/ban without proper limits  
- ❌ Don't use expensive Claude models - Haiku is sufficient for structured extraction
- ❌ Don't extract internal tech stack - focus only on client-facing technology offerings
- ❌ Don't ignore MCP connection failures - implement graceful fallbacks
- ❌ Don't batch Claude API calls - process one extraction at a time for reliability
- ❌ Don't skip content length limits - large content increases costs significantly
- ❌ Don't hardcode URLs or API keys - use environment variables and configuration