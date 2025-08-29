"""
Configuration settings for the Hybrid RAG Business Intelligence Agent.
Uses pydantic-settings with environment variable support.
"""

from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict
from dotenv import load_dotenv
from typing import Literal

class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # LLM Configuration (REQUIRED - Structured output support for Graphiti)
    llm_provider: Literal["openai", "anthropic", "gemini"] = Field(
        default="openai", 
        description="LLM provider with structured output support"
    )
    llm_api_key: str = Field(..., description="API key for the LLM provider")
    llm_model: str = Field(default="gpt-4o", description="Model name to use")
    llm_base_url: str = Field(
        default="https://api.openai.com/v1", 
        description="Base URL for the LLM API"
    )
    
    # PostgreSQL + PGVector (REQUIRED)
    database_url: str = Field(..., description="PostgreSQL database URL with PGVector")
    
    # Neo4j + Graphiti (REQUIRED)
    neo4j_uri: str = Field(..., description="Neo4j connection URI")
    neo4j_user: str = Field(default="neo4j", description="Neo4j username")
    neo4j_password: str = Field(..., description="Neo4j password")
    
    # Supabase Business Intelligence (REQUIRED)
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_key: str = Field(..., description="Supabase service key")
    
    # Application Settings (OPTIONAL)
    app_env: str = Field(default="development", description="Application environment")
    log_level: str = Field(default="INFO", description="Logging level")
    debug: bool = Field(default=False, description="Debug mode")
    max_retries: int = Field(default=3, description="Maximum retry attempts")
    timeout_seconds: int = Field(default=30, description="Request timeout in seconds")

def load_settings() -> Settings:
    """Load settings with proper error handling and environment loading."""
    # Load environment variables from .env file
    load_dotenv()
    
    try:
        return Settings()
    except Exception as e:
        error_msg = f"Failed to load settings: {e}"
        if "llm_api_key" in str(e).lower():
            error_msg += "\nMake sure to set LLM_API_KEY in your .env file"
        elif "database_url" in str(e).lower():
            error_msg += "\nMake sure to set DATABASE_URL for PostgreSQL+PGVector in your .env file"
        elif "neo4j" in str(e).lower():
            error_msg += "\nMake sure to set NEO4J_URI and NEO4J_PASSWORD in your .env file"
        elif "supabase" in str(e).lower():
            error_msg += "\nMake sure to set SUPABASE_URL and SUPABASE_KEY in your .env file"
        raise ValueError(error_msg) from e