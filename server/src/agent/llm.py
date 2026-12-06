from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from src.core.settings import get_settings


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    """Return a cached Gemini chat model configured from application settings."""
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        max_output_tokens=settings.LLM_MAX_OUTPUT_TOKENS,
        google_api_key=settings.GOOGLE_API_KEY.get_secret_value(),
    )
