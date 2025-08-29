"""
Model provider configuration for the Hybrid RAG Business Intelligence Agent.
Supports OpenAI, Anthropic, and Gemini with structured output capability.
"""

from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.providers.gemini import GeminiProvider
from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.gemini import GeminiModel
from .settings import load_settings

def get_llm_model():
    """Get configured LLM model with structured output support for Graphiti."""
    settings = load_settings()
    
    if settings.llm_provider == "openai":
        provider = OpenAIProvider(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key
        )
        return OpenAIModel(settings.llm_model, provider=provider)
    
    elif settings.llm_provider == "anthropic":
        provider = AnthropicProvider(api_key=settings.llm_api_key)
        return AnthropicModel(settings.llm_model, provider=provider)
    
    elif settings.llm_provider == "gemini":
        provider = GeminiProvider(api_key=settings.llm_api_key)
        return GeminiModel(settings.llm_model, provider=provider)
    
    else:
        raise ValueError(
            f"Unsupported LLM provider: {settings.llm_provider}. "
            "Supported providers with structured output: openai, anthropic, gemini"
        )

def validate_structured_output_support():
    """Validate that the configured LLM provider supports structured output for Graphiti."""
    settings = load_settings()
    
    supported_providers = ["openai", "anthropic", "gemini"]
    
    if settings.llm_provider not in supported_providers:
        raise ValueError(
            f"Graphiti requires structured output support. "
            f"Provider '{settings.llm_provider}' not in supported providers: {supported_providers}"
        )
    
    return True