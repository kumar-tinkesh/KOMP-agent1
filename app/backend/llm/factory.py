import os
from loguru import logger
# pyrefly: ignore [missing-import]
from backend.llm.baseClient import BaseLLMClient
# pyrefly: ignore [missing-import]
from backend.llm.groqClient import GroqClient
# pyrefly: ignore [missing-import]
from backend.llm.azureClient import AzureOpenAIClient
# pyrefly: ignore [missing-import]
from backend.llm.geminiClient import GeminiClient


def get_llm_client(provider: str | None = None) -> BaseLLMClient:
    """
    Factory function to instantiate the configured LLM provider.
    Supported providers: 'groq' (default), 'azure', 'gemini'
    """
    target_provider = (provider or os.getenv("LLM_PROVIDER", "groq")).strip().lower()

    if target_provider == "groq":
        logger.info("Initializing Groq LLM client (default)...")
        return GroqClient()
    elif target_provider == "azure":
        logger.info("Initializing Azure OpenAI LLM client...")
        return AzureOpenAIClient()
    elif target_provider == "gemini":
        logger.info("Initializing Google Gemini LLM client...")
        return GeminiClient()
    else:
        logger.warning(f"Unknown LLM provider '{target_provider}'. Falling back to GroqClient.")
        return GroqClient()
