# PRP: Crawl4AI Company Intelligence Extraction Service (Simplified)

## Goal
Build a straightforward company intelligence extraction service that scrapes company websites and extracts 4 business intelligence fields, following existing EmailDiscoveryService patterns.

### Success Criteria
- [ ] Extract 4 intelligence fields into enrichments table
- [ ] Process websites at <$0.03 per site using Claude Haiku
- [ ] Integrate with PipelineOrchestrator after email discovery
- [ ] Follow EmailDiscoveryService architecture (300-400 lines)
- [ ] >85% success rate for sites with sufficient content

## Why
- **Business Value**: Enriches prospects with company intelligence for sales
- **Simple Integration**: Extends existing pipeline with minimal complexity
- **Cost Effective**: Claude Haiku extraction at fraction of data service costs

## What
Service that crawls company websites and extracts structured intelligence using Claude API. Inserts data into existing enrichments table and integrates with pipeline orchestrator.

## Context

### Key Files to Reference
```yaml
- file: components/email_discovery_service.py
  why: EXACT pattern to follow for service structure
  
- file: components/pipeline_orchestrator.py
  why: Integration point after email discovery stage
  
- file: tests/unit/test_orchestration_core.py
  why: Testing patterns with mocks
```

### Database Schema (Verified)
```sql
-- enrichments table already has all required fields:
-- industry_specialization_profile (TEXT)
-- company_heritage (TEXT)
-- competitive_positioning_statements (TEXT)
-- technology_adoption_profile (TEXT)
-- prospect_email (VARCHAR) - FK to prospects.email
```

## Implementation Tasks (5 Core Tasks)

### Task 1: Create Service Class
```python
# components/company_intelligence_service.py
class CompanyIntelligenceService:
    """Extract company intelligence following EmailDiscoveryService patterns."""
    
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool
        self.logger = logging.getLogger(__name__)
        self.anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.rate_limiter = SimpleRateLimiter(5)  # 5 requests/second
        self.total_processed = 0
        self.total_cost = 0.0
```

### Task 2: Implement Crawl & Extract (ALL 4 FIELDS IN ONE CALL)
```python
async def _crawl_website(self, url: str) -> Optional[str]:
    """Simple website crawling using crawl4ai or fallback."""
    try:
        # Option 1: If crawl4ai is running as service
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "http://localhost:8000/crawl",
                json={"url": url, "timeout": 30000}
            )
            return response.json().get("content", "")
    except Exception as e:
        self.logger.error(f"Crawl failed for {url}: {e}")
        return None

async def _extract_intelligence(self, content: str) -> dict:
    """Extract ALL 4 FIELDS in ONE Claude API call - much more efficient!"""
    if not content or len(content) < 100:
        return self._empty_intelligence()
    
    # ONE PROMPT requesting ALL 4 fields at once
    prompt = f"""Extract company intelligence from this website content.
    Return a JSON object with exactly these 4 fields (return "Not found" if information is unavailable):
    
    1. industry_specialization_profile: What industries/sectors they serve, their market focus
    2. company_heritage: Company history, founding story, mission, values, culture
    3. competitive_positioning_statements: How they differentiate, unique value props, why choose them
    4. technology_adoption_profile: Technologies/solutions they offer to CLIENTS (not internal tech)
    
    Content: {content[:8000]}  # Limit content size for cost
    
    Return ONLY valid JSON, no other text.
    """
    
    try:
        # ONE API CALL for ALL fields
        response = await self.anthropic_client.messages.create(
            model="claude-3-haiku-20240307",  # Cost optimization
            max_tokens=1000,
            temperature=0.1,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Parse JSON response containing ALL 4 fields
        result = json.loads(response.content[0].text)
        
        # Validate all 4 fields are present
        required_fields = [
            "industry_specialization_profile",
            "company_heritage", 
            "competitive_positioning_statements",
            "technology_adoption_profile"
        ]
        
        for field in required_fields:
            if field not in result:
                result[field] = "Not found"
        
        self.total_cost += 0.025  # Approximate cost per call
        return result
        
    except Exception as e:
        self.logger.error(f"Extraction failed: {e}")
        return self._empty_intelligence()

def _empty_intelligence(self) -> dict:
    """Return empty intelligence structure with ALL 4 fields."""
    return {
        "industry_specialization_profile": "Not found",
        "company_heritage": "Not found",
        "competitive_positioning_statements": "Not found",
        "technology_adoption_profile": "Not found"
    }
```

### Task 3: Database Integration
```python
async def _fetch_prospects_needing_intelligence(self, batch_id: str, limit: int = 100):
    """Fetch prospects without enrichment records."""
    query = """
        SELECT p.email, p.organization_website_url
        FROM prospects p
        LEFT JOIN enrichments e ON p.email = e.prospect_email
        WHERE p.batch_id = $1 
          AND e.prospect_email IS NULL
          AND p.organization_website_url IS NOT NULL
        LIMIT $2
    """
    
    # Use same 3-retry pattern as EmailDiscoveryService
    for attempt in range(3):
        try:
            return await self.db_pool.fetch(query, batch_id, limit)
        except (asyncpg.PostgresError, asyncpg.InterfaceError) as e:
            if attempt == 2:
                self.logger.error(f"Failed after 3 attempts: {e}")
                return []
            await asyncio.sleep(2 ** attempt)

async def _store_intelligence(self, prospect_email: str, intelligence: dict):
    """Insert ALL 4 intelligence fields into enrichments table in ONE operation."""
    query = """
        INSERT INTO enrichments (
            prospect_email,
            industry_specialization_profile,
            company_heritage,
            competitive_positioning_statements,
            technology_adoption_profile,
            created_at
        ) VALUES ($1, $2, $3, $4, $5, NOW())
        ON CONFLICT (prospect_email) DO UPDATE SET
            industry_specialization_profile = EXCLUDED.industry_specialization_profile,
            company_heritage = EXCLUDED.company_heritage,
            competitive_positioning_statements = EXCLUDED.competitive_positioning_statements,
            technology_adoption_profile = EXCLUDED.technology_adoption_profile,
            updated_at = NOW()
    """
    
    # Same retry logic
    for attempt in range(3):
        try:
            # Store ALL 4 fields from the single extraction result
            await self.db_pool.execute(
                query,
                prospect_email,
                intelligence.get("industry_specialization_profile", "Not found"),
                intelligence.get("company_heritage", "Not found"),
                intelligence.get("competitive_positioning_statements", "Not found"),
                intelligence.get("technology_adoption_profile", "Not found")
            )
            
            # Update prospect status
            await self.db_pool.execute(
                "UPDATE prospects SET intelligence_status = 'completed' WHERE email = $1",
                prospect_email
            )
            return
            
        except (asyncpg.PostgresError, asyncpg.InterfaceError) as e:
            if attempt == 2:
                self.logger.error(f"Failed to store intelligence: {e}")
            await asyncio.sleep(2 ** attempt)

async def process_batch(self, batch_id: str, limit: int = 100) -> dict:
    """Process batch following EmailDiscoveryService pattern."""
    start_time = time.time()
    
    prospects = await self._fetch_prospects_needing_intelligence(batch_id, limit)
    
    results = {
        "batch_id": batch_id,
        "total_processed": len(prospects),
        "extracted": 0,
        "failed": 0,
        "total_cost_usd": 0.0
    }
    
    for prospect in prospects:
        await self.rate_limiter.acquire()
        
        # Step 1: Crawl website
        content = await self._crawl_website(prospect['organization_website_url'])
        if not content:
            results["failed"] += 1
            continue
        
        # Step 2: Extract ALL 4 fields with ONE Claude call
        intelligence = await self._extract_intelligence(content)
        
        # Step 3: Store ALL 4 fields in database
        await self._store_intelligence(prospect['email'], intelligence)
        
        results["extracted"] += 1
        self.total_processed += 1
    
    results["total_cost_usd"] = self.total_cost
    results["processing_time"] = time.time() - start_time
    
    self.logger.info(f"Batch {batch_id}: {results['extracted']}/{results['total_processed']} extracted")
    
    return results
```

### Task 4: Pipeline Integration
```python
# In components/pipeline_orchestrator.py, add after email discovery:

async def run_intelligence_extraction_stage(self, batch_id: str, limit: int = 100):
    """Run intelligence extraction stage."""
    self.logger.info(f"Starting intelligence extraction for batch {batch_id}")
    
    try:
        intelligence_service = CompanyIntelligenceService(self.db_pool)
        
        # Process batch - extracts ALL 4 fields per prospect
        result = await intelligence_service.process_batch(batch_id, limit)
        
        # Update batch status
        await self.db_pool.execute(
            "UPDATE batch_status SET intelligence_extraction_completed_at = NOW() WHERE batch_id = $1",
            batch_id
        )
        
        return {
            "step": "intelligence_extraction",
            "status": "completed",
            **result
        }
        
    except Exception as e:
        self.logger.error(f"Intelligence extraction failed: {e}")
        return {
            "step": "intelligence_extraction",
            "status": "failed",
            "error": str(e)
        }

# In run_full_pipeline method, add after email discovery:
if "error" not in discovery_result:
    intelligence_result = await self.run_intelligence_extraction_stage(batch_id)
    results["intelligence_extraction"] = intelligence_result
```

### Task 5: Testing
```python
# tests/unit/test_company_intelligence_service.py
import pytest
from unittest.mock import Mock, AsyncMock
from components.company_intelligence_service import CompanyIntelligenceService

@pytest.fixture
def mock_anthropic():
    mock = Mock()
    mock.messages.create = AsyncMock()
    return mock

@pytest.fixture  
def service(mock_db_pool, mock_anthropic):
    service = CompanyIntelligenceService(mock_db_pool)
    service.anthropic_client = mock_anthropic
    return service

async def test_extract_all_four_fields(service, mock_anthropic):
    """Test that ALL 4 fields are extracted in ONE API call."""
    # Mock response with ALL 4 fields
    mock_response = {
        "industry_specialization_profile": "Financial services and banking",
        "company_heritage": "Founded in 1990, pioneering digital banking",
        "competitive_positioning_statements": "First to offer mobile-first banking",
        "technology_adoption_profile": "Cloud-native banking platform, API-first architecture"
    }
    
    mock_anthropic.messages.create.return_value = Mock(
        content=[Mock(text=json.dumps(mock_response))]
    )
    
    result = await service._extract_intelligence("Test content about banking")
    
    # Verify ALL 4 fields were extracted
    assert result["industry_specialization_profile"] == "Financial services and banking"
    assert result["company_heritage"] == "Founded in 1990, pioneering digital banking"
    assert result["competitive_positioning_statements"] == "First to offer mobile-first banking"
    assert result["technology_adoption_profile"] == "Cloud-native banking platform, API-first architecture"
    
    # Verify only ONE API call was made
    assert mock_anthropic.messages.create.call_count == 1
    assert service.total_cost > 0

async def test_process_batch(service, mock_db_pool):
    """Test batch processing extracts all fields."""
    mock_db_pool.fetch.return_value = [
        {"email": "test@example.com", "organization_website_url": "https://example.com"}
    ]
    
    result = await service.process_batch("test_batch")
    
    assert result["batch_id"] == "test_batch"
    assert result["total_processed"] == 1
    assert "total_cost_usd" in result

async def test_empty_intelligence_has_all_fields(service):
    """Test empty intelligence returns all 4 fields."""
    empty = service._empty_intelligence()
    
    assert "industry_specialization_profile" in empty
    assert "company_heritage" in empty
    assert "competitive_positioning_statements" in empty
    assert "technology_adoption_profile" in empty
    assert all(v == "Not found" for v in empty.values())
```

## Validation Steps

1. **Syntax Check**: `ruff check components/company_intelligence_service.py`
2. **Type Check**: `mypy components/company_intelligence_service.py`
3. **Unit Tests**: `pytest tests/unit/test_company_intelligence_service.py -v`
4. **Integration Test**: Test with real batch through pipeline orchestrator
5. **Cost Validation**: Monitor total_cost_usd stays under $0.03 per site

## Key Simplifications from Original PRP

1. **Reduced from 13 tasks to 5 core tasks**
2. **Removed complex MCP client** - Use simple HTTP calls or direct crawl4ai
3. **ONE extraction method for ALL 4 fields** - Single Claude API call returns all fields as JSON
4. **No sub-task breakdown** - Each task is self-contained
5. **Following existing patterns** - Not creating new architecture
6. **~350 lines total** - Appropriate for a service component

## Cost Optimization

**Original approach (4 separate methods):**
- 4 Claude API calls × $0.025 = $0.10 per website

**Simplified approach (1 combined method):**
- 1 Claude API call = $0.025 per website
- **75% cost reduction!**

## Environment Variables Required
```bash
ANTHROPIC_API_KEY=your_claude_api_key
# Optional: CRAWL4AI_URL if running as separate service
```

## Success Metrics
- Processing time: <5 seconds per website
- Success rate: >85% for valid websites
- Cost: <$0.03 per website (achieved with single API call)
- Code size: ~350 lines (matching EmailDiscoveryService)
- ALL 4 fields extracted per prospect

This simplified PRP maintains production quality while removing unnecessary complexity. It extracts ALL 4 required intelligence fields using a single efficient Claude API call.