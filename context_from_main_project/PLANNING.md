# Kompass Intelligence - Planning & Architecture

## 🎯 Project Goals

Kompass Intelligence is a B2B lead intelligence and email outreach pipeline that transforms Apollo.io exports into validated, personalized outreach campaigns.

**Core Objective**: Automate the complete lead intelligence workflow from raw data import to validated email outreach.

## 🏗️ Architecture Overview

### Pipeline Flow & Status
```
Apollo Import → Email Discovery → Email Validation → [Future: Company Intelligence → Neo4j Analysis → Email Generation]
✅              ✅                ✅                  ⏳                    ⏳                ⏳
```

| Component | Status | Description | Performance |
|-----------|--------|-------------|-------------|
| **Apollo Importer** | ✅ Complete | 60+ fields, chunked processing, placeholder emails | 100 records in ~45 seconds |
| **Email Discovery** | ✅ Complete | Waterfall: LeadMagic → AnyMailFinder → DropContact | ~85% success, $0.01-0.02/email |
| **Email Validation** | ✅ Complete | Multi-provider with confidence scoring | ~75% valid rate, $0.012-0.017/email |
| **Pipeline Orchestrator** | ✅ Complete | Sequential workflow automation, status tracking | Handles 20,000 prospects/month |
| **Campaign Config Reader** | ⏳ Next | Load client requirements from database | Low complexity |
| **Company Intelligence** | ⏳ Planned | Web scraping, context gathering | Critical for personalization |
| **Neo4j Warm Intro** | ⏳ Planned | Professional network path finding | Differentiator feature |
| **Email Generator** | ⏳ Planned | AI-powered personalized content | Uses all prior context |

### Tech Stack Decisions

**Core Framework**: FastAPI
- **Why**: Async-first, automatic API documentation, excellent performance
- **Pattern**: Lifespan events for resource management, dependency injection

**Database**: PostgreSQL with AsyncPG
- **Why**: Robust JSON support, excellent async performance, mature ecosystem
- **Pattern**: Connection pooling, retry logic, batch processing

**HTTP Client**: aiohttp + httpx
- **Why**: aiohttp for service integrations, httpx for testing
- **Pattern**: Rate limiting, timeout handling, provider redundancy

**Testing**: pytest + pytest-asyncio
- **Why**: Async test support, comprehensive mocking capabilities
- **Pattern**: Fixture-based setup, mock external services

## 📁 Code Structure & Conventions

### File Organization
```
api/                    # FastAPI routes and models
├── main.py            # App entry point with lifespan events
├── dependencies.py    # Dependency injection
├── models/            # Pydantic models
└── routes/            # API route handlers

components/            # Core business logic
├── apollo_importer.py
├── email_discovery_service.py
├── email_validation_service.py
├── campaign_config_reader.py
└── pipeline_orchestrator.py

tests/                 # Mirror structure of main app
├── test_pipeline_orchestrator.py
└── test_pipeline_routes.py

config/               # Configuration and database setup
└── database.py
```

### Code Constraints & Patterns

**File Size**: Maximum 500 lines per file
- **Rationale**: Maintainability, readability, easier testing
- **Solution**: Split large classes into modules, extract helper functions

**Data Flow Design**: Dict-based operations, no Pydantic between steps
- **Pattern**: Dict in → Dict out for all pipeline components
- **Rationale**: Avoid serialization overhead, direct database mapping
- **Database**: Single source of truth, no data serialization between steps

**Standard Component Pattern**:
```python
class ServiceName:
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool
        # Initialize providers, rate limiters, monitoring
    
    async def process_batch(self, batch_id: str, limit: int = 100):
        # Fetch with retry logic
        # Process with error handling  
        # Update database with retry
        # Return metrics dict
```

**Database Retry Pattern** (3 attempts, exponential backoff):
```python
for attempt in range(3):
    try:
        result = await db_pool.fetch(query)
        return result
    except (asyncpg.PostgresError, asyncpg.InterfaceError) as e:
        if attempt == 2:
            logger.error(f"Failed after 3 attempts: {e}")
            return []
        await asyncio.sleep(2 ** attempt)
```

**Testing**: Comprehensive test coverage required
- **Minimum**: Expected use, edge case, failure case per feature
- **Pattern**: Mock external dependencies, async fixtures
- **Location**: `/tests` folder mirroring main structure

### Import Conventions
- **Relative imports** within packages
- **Absolute imports** for external dependencies
- **Environment variables** via python-dotenv and load_env()

## 🔄 Pipeline Orchestration Patterns

### Sequential Processing
- **Apollo Import** → Database population
- **Email Discovery** → Email finding (waterfall providers)
- **Email Validation** → Email verification (multi-provider confidence)

### Error Handling Strategy
- **Database**: 3-attempt retry with exponential backoff
- **Providers**: Graceful degradation, fallback to next provider
- **API**: Proper HTTP status codes, structured error responses

### Rate Limiting
- **Provider-specific limits**: Respect API rate limits
- **Batch processing**: Process in configurable chunks
- **Cost tracking**: Monitor API usage and costs

## 🗄️ Database Design

### Core Tables
- **prospects**: Apollo import data (60+ fields)
- **email_discovery_log**: Discovery attempt tracking
- **email_validation_log**: Validation result tracking

### Status Tracking & Email Placeholder System

**Status Field Progression**:
- **Apollo Import**: `email_status = NULL`
- **Email Discovery**: `email_status = 'discovered'` 
- **Email Validation**: `email_status = 'valid'` or `'invalid'`

**Email Placeholder System** (for missing emails):
- **Format**: `pending.discovery.{apollo_id}@temp.local`
- **Purpose**: Enables pipeline processing despite missing emails
- **Discovery Query**: `WHERE email LIKE '%@temp.local'`
- **Benefits**: Maintains foreign key constraints, tracks processing

**Batch Processing**:
- **batch_id**: Groups related prospects for processing
- **Processing timestamps**: Track pipeline stage completion
- **Chunk size**: 100-record batches for optimal performance

## 🔌 Provider Integration Patterns

### Waterfall Discovery (Email Discovery)
1. **LeadMagic** (primary) - High accuracy
2. **AnyMailFinder** (secondary) - Good coverage  
3. **DropContact** (fallback) - Broad reach

### Multi-Provider Validation (Email Validation)
- **MillionVerifier** + **NeverBounce** + **Emailable**
- **Confidence scoring** based on provider agreement
- **Conservative approach**: Treat risky/catch-all as invalid

### Rate Limiting & Cost Management
- **Per-provider rate limiters**: Respect API constraints
- **Cost tracking**: Monitor spend across providers
- **Dry-run mode**: Test without consuming credits

## 🚀 Development Workflow

### Environment Setup
```bash
python -m venv venv_linux
source venv_linux/bin/activate
pip install -r requirements.txt
```

### Required Environment Variables
```bash
DATABASE_URL=postgresql://...
LEADMAGIC_API_KEY=...
ANYMAILFINDER_API_KEY=...
DROPCONTACT_API_KEY=...
MILLIONVERIFIER_API_KEY=...
NEVERBOUNCE_API_KEY=...
EMAILABLE_API_KEY=...
DD_API_KEY=...  # Optional Datadog monitoring
```

### Testing Strategy
- **Unit tests**: Mock external dependencies
- **Integration tests**: Test API endpoints with dependency overrides
- **Provider tests**: Dry-run validation of provider configurations

### Code Quality
- **Type hints**: Required for all functions
- **Docstrings**: Google style for all public functions
- **Linting**: Black formatting, ruff compliance
- **Error handling**: Comprehensive with proper logging

## 🎭 Design Philosophy

**"Boring is Good"**: Predictable, maintainable, no surprises
- **Explicit over implicit**: Clear parameter passing, no magic
- **Standards over creativity**: Follow FastAPI/Python conventions
- **Reliability over cleverness**: Robust error handling, fallback patterns
- **Fail gracefully**: Log and continue, never crash the pipeline
- **Cost awareness**: Track every API call and spending

### What We DON'T Use
- No Redis/Memcached (except simple in-memory caching)
- No message queues (Celery, RabbitMQ) 
- No containerization complexity (yet)
- No unnecessary abstractions or design patterns
- No Pydantic models between pipeline steps

### Anti-Patterns to Avoid
- **Synchronous database operations** (use asyncio/asyncpg)
- **Blocking API calls** (use async with timeouts)
- **Memory leaks** (proper connection pool cleanup)
- **Error cascade failures** (graceful degradation)

## 📊 Monitoring & Observability

### Health Checks
- **Database connectivity**: Connection pool status
- **Provider availability**: API key validation
- **System resources**: Memory, connection usage

### Metrics Tracking
- **Processing rates**: Records per minute/hour
- **Success rates**: Discovery/validation percentages  
- **Cost tracking**: Provider spend monitoring
- **Error rates**: Failed requests, timeouts

### Logging Strategy
- **Structured logging**: JSON format for parsing
- **Request tracing**: Batch ID correlation
- **Performance metrics**: Processing time tracking

## 🔮 Future Roadmap & Next Steps

### 🎯 **Immediate Priority (This Week)**
**Campaign Config Reader** - Simple database reader for client requirements
- **Why First**: Needed for email generation, low risk, quick win
- **Complexity**: Low - just reading from `client_segments` table
- **File exists**: `11-Campaign-Configuration-Reader.py` ready to implement

### Phase 2: Company Intelligence (Next Sprint)
- **Company Intelligence Scraper** - Critical for personalization quality
- Web scraping for company data enrichment
- Technology stack detection
- Company size and growth indicators

### Phase 3: Neo4j Integration  
- **Neo4j Warm Intro Analyzer** - Differentiation feature
- Professional network mapping
- Warm introduction path finding
- Relationship strength scoring

### Phase 4: AI Email Generation
- **Email Generator** - Brings all context together
- Personalized email content creation using all prior intelligence
- A/B testing framework
- Response tracking and optimization

### Future Optimizations
- Provider health checks and alerts
- Cost monitoring and alerts
- Enhanced orchestration features
- API endpoints for external monitoring

---

*This planning document should be consulted at the start of each development session to ensure consistency with project architecture and constraints.*