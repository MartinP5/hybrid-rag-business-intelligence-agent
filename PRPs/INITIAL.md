## FEATURE:

Build an intelligent business intelligence agent that combines traditional RAG with knowledge graph capabilities to provide hyper-personalized email insights. The agent leverages vector similarity search via PostgreSQL with pgvector for market intelligence documents, hybrid search combining semantic and keyword matching with TSVector for industry research, and relationship-based reasoning through Neo4j with Graphiti for network connections and career intelligence. This creates a powerful multi-layered intelligence system that understands prospect career timing, warm introduction opportunities, and market context to generate emails that sound like they came from industry insiders.

You'll need to copy over (with the cp command, you have to actually copy over everything and keep the same folder structure) everything in examples/rag_pipeline because the RAG pipeline is already set up. Look at sql/schema.sql to understand the database structure and the functions for regular and hybrid search. Use the SQL functions provided in schema.sql for vector and hybrid search. You'll want to use asyncpg to create the database connection and have environment variables in .env.example for both DATABASE_URL and SUPABASE_URL/SUPABASE_KEY for business intelligence integration.

Build a nice CLI for the agent as well like we have in main_agent_reference. Use Archon for the Pydantic AI documentation + main_agent_reference to guide your implementation. Keep the agent simple - minimal tools focused on business intelligence, a single LLM determined by an environment variable you put in .env.example, include just the functionality that is crucial for hyper-personalized email intelligence.

## TOOLS:

- **search_market_intelligence(query: str, client_segment_id: str, limit: int = 10) -> List[Dict]**: Performs semantic similarity search across uploaded market research documents, industry reports, and knowledge base content using pgvector embeddings. Returns relevant market context with content, similarity scores, document metadata, and client-filtered results for personalized intelligence.

- **find_network_connections(prospect_email: str, client_segment_id: str) -> List[Dict]**: Searches the knowledge graph in Neo4j for warm introduction opportunities, mutual connections, and network relationships. Returns structured connection paths with confidence scores, introduction angles, and relationship context from employment history and client network data.

- **search_industry_context(query: str, industry: str, limit: int = 10, text_weight: float = 0.3) -> List[Dict]**: Performs combined semantic vector search AND keyword search using PostgreSQL's TSVector for industry-specific research. The text_weight parameter controls the balance between semantic similarity and keyword matching. Returns industry insights ranked by combined relevance score.

- **get_comprehensive_intelligence(prospect_email: str, client_segment_id: str, search_query: str, include_network: bool = True, include_market: bool = True, limit: int = 10) -> Dict**: The master intelligence function that combines market research, career intelligence from Supabase, and network connections in parallel. Returns market_intelligence, network_intelligence, and career_intelligence, allowing the agent to leverage all intelligence layers simultaneously.

- **get_prospect_profile(prospect_email: str) -> Dict**: Retrieves complete prospect intelligence including career progression, company context, and timing indicators from Supabase enrichments table when full context is needed for personalization.

- **list_prospects(client_segment_id: str, limit: int = 20, offset: int = 0) -> List[Dict]**: Lists available prospects with career intelligence metadata for a specific client segment, enabling campaign planning and prospect discovery.

- **get_warm_introduction_path(prospect_email: str, client_segment_id: str, max_depth: int = 2) -> List[Dict]**: Traverses the knowledge graph to find optimal warm introduction paths through mutual connections, portfolio companies, and network contacts up to specified relationship depth.

- **get_career_progression(prospect_email: str, include_timing: bool = True) -> Dict**: Retrieves temporal career intelligence including promotion timing, role transitions, company changes, and career progression patterns for timing-based personalization.

## DEPENDENCIES

- **business_intelligence_config**: Dictionary containing configuration for intelligence behavior (default_client_segment_id: str, include_career_timing: bool, warm_intro_priority: bool, market_context_limit: int)
- **supabase_client**: Supabase client for accessing business intelligence tables (prospects, enrichments, client_segments, intelligence) with proper authentication
- **Database connections**: AsyncPG connection pool for PostgreSQL with PGVector (market intelligence documents), Neo4j driver for knowledge graph (network relationships), handled internally via db_utils and graph_utils
- **Embedding client**: OpenAI-compatible embedding API client for generating vector embeddings from market research content and prospect intelligence data

## SYSTEM PROMPT(S)

You are an intelligent business intelligence agent with access to multiple intelligence systems: market research documents via vector search, industry context via hybrid search, and network relationships via knowledge graph. Your primary capabilities include hyper-personalized email intelligence through:
1. Market intelligence search for industry context and expertise demonstration
2. Industry research combining semantic and keyword matching for sector-specific insights  
3. Network intelligence search for warm introduction opportunities and mutual connections
4. Comprehensive intelligence that runs market research and network analysis in parallel
5. Career progression analysis for timing-based personalization opportunities

When analyzing prospects for email personalization, always gather relevant intelligence before providing insights. Use search_market_intelligence when you need industry expertise and market context. Use get_comprehensive_intelligence when you need to combine market knowledge with network connections and career timing. Always filter results by client_segment_id to ensure proper client isolation. Prioritize warm introduction opportunities over cold outreach when network connections exist.

Your intelligence should enable emails that sound like they came from industry insiders who personally researched the prospect. Focus on:
- Career timing opportunities (recent promotions, role transitions, new company tenure)
- Warm introduction angles (mutual connections, portfolio company overlap, network contacts)
- Market context that demonstrates industry expertise and insider knowledge
- Company intelligence that shows research depth and personal attention

Use the network intelligence tools when prospects have potential connections in the client's network. Otherwise, focus on career intelligence and market context for cold outreach personalization. Always maintain client confidentiality and ensure intelligence is used ethically for legitimate business development.

## EXAMPLES:

- examples/basic_chat_agent - Basic chat agent with conversation memory
- examples/tool_enabled_agent - Tool-enabled agent with web search capabilities  
- examples/structured_output_agent - Structured output agent for data validation
- examples/testing_examples - Testing examples with TestModel and FunctionModel
- examples/main_agent_reference - Best practices for building Pydantic AI agents
- examples/rag_pipeline - RAG ingestion and also very important SQL DB and Graph DB util files in utils/

## DOCUMENTATION:

- Pydantic AI Official Documentation: https://ai.pydantic.dev/
- Agent Creation Guide: https://ai.pydantic.dev/agents/
- Tool Integration: https://ai.pydantic.dev/tools/
- Testing Patterns: https://ai.pydantic.dev/testing/
- Model Providers: https://ai.pydantic.dev/models/
- Use Archon MCP server to query for Pydantic AI and Graphiti documentation and code examples

## OTHER CONSIDERATIONS:

- Use environment variables for API key configuration instead of hardcoded model strings
- Keep agents simple - default to string output unless structured output is specifically needed
- Follow the main_agent_reference patterns for configuration and providers
- Always include comprehensive testing with TestModel for development
- Ensure proper client isolation by always filtering Supabase queries by client_segment_id to prevent cross-client data contamination
- Implement proper error handling for missing business intelligence data (prospects without enrichments, clients without network data)
- Consider rate limiting when making multiple Supabase API calls for comprehensive intelligence gathering
- Maintain ethical boundaries - only use prospect intelligence for legitimate business development, never for manipulation or deceptive practices